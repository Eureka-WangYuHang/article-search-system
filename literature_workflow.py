import streamlit as st
from config import Config
from web_search import WebSearch
from literature_downloader import LiteratureDownloader
from citation_checker import CitationChecker
import requests
import re
from bs4 import BeautifulSoup
import arxiv
import json
import os
from datetime import datetime

try:
    from llm_api import get_llm
except ImportError:
    pass


class LiteratureSearchWorkflow:
    def __init__(self):
        self.llm = self._init_llm()
        self.web_search = WebSearch()
        self.literature_downloader = LiteratureDownloader()
        self.citation_checker = CitationChecker()
        self.search_results = []
        self.filtered_results = []
        self.analysis_results = {}

    def _init_llm(self):
        try:
            llm = get_llm(
                api_type=Config.API_TYPE,
                api_key=Config.API_KEY,
                model_name=Config.API_MODEL,
                api_base_url=Config.API_BASE_URL,
                temperature=Config.TEMPERATURE,
                max_tokens=Config.MAX_NEW_TOKENS,
                timeout=Config.API_TIMEOUT
            )
            return llm
        except Exception as e:
            raise RuntimeError(f"Failed to initialize LLM: {e}")

    def log(self, message, container=None):
        if container:
            container.info(message)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")

    def step1_analyze_requirements(self, user_input, year_range=(2020, 2026), sort_priority="相关性优先",
                                   sources=None, subjects=None, status_container=None):
        self.log("正在分析研究需求，拆解核心关键词...")

        self.year_range = year_range
        self.sort_priority = sort_priority
        self.sources = sources or {'top': True, 'preprint': True}
        self.subjects = subjects or {'cs.LG': True, 'cs.CV': True, 'cs.AI': True}

        subjects_str = ', '.join([k for k, v in self.subjects.items() if v]) if self.subjects else 'cs.LG, cs.CV, cs.AI'
        sources_str = '/'.join([
            '顶会/期刊' if self.sources.get('top') else '',
            '预印本' if self.sources.get('preprint') else ''
        ]).replace('//', '/')

        prompt = f"""【一、需求分析与关键词拆解】

用户原始输入：{user_input}

请执行以下分析任务：
1. 提取核心概念和研究领域（翻译为英文）
2. 识别潜在的同义词与相关术语（英文）
3. 确定检索限定条件

注意：检索式必须使用英文关键词！

请严格按以下固定格式输出（禁止任何格式变动）：

| 核心概念 | 同义词/缩写/领域表述 |
|---------|---------------------|
| 中文概念 | English term1, English term2, abbreviation |

#### 检索限定条件
- 时间范围：{year_range[0]} - {year_range[1]}
- 来源类型：{sources_str}
- 学科分类：{subjects_str}

#### 英文检索关键词（用于构建检索式）
- 核心词：(英文 OR 英文 OR 缩写)
- 领域词：(English term OR English term)

直接输出分析结果，不需要额外解释："""

        self.analysis_results['step1'] = {
            'original_input': user_input,
            'keywords': '',
            'year_range': year_range,
            'sort_priority': sort_priority,
            'sources': sources,
            'subjects': subjects
        }

        self.log("Step1 完成：需求分析与关键词拆解")

        result = self.llm.get_response_content(prompt)
        self.analysis_results['step1']['keywords'] = result
        yield result

    def step2_build_search_query(self, keywords, status_container=None):
        self.log("正在扩展关键词，构建检索式...")

        year_start = getattr(self, 'year_range', (2020, 2026))[0]
        year_end = getattr(self, 'year_range', (2020, 2026))[1]
        subjects = getattr(self, 'subjects', {'cs.LG': True, 'cs.CV': True, 'cs.AI': True})
        active_subjects = [k for k, v in subjects.items() if v] if subjects else ['cs.LG']

        prompt = f"""【二、标准化检索式构建】

基于以下关键词分析结果，构建专业的布尔检索式：

{keywords}

注意：
1. 必须使用**英文关键词**构建检索式
2. 从上方"英文检索关键词"部分提取英文术语
3. 将中文概念翻译为英文后构建检索式
4. **重要**：title.search 和 abstract.search 必须使用**完全相同**的关键词列表，确保检索语义一致

请严格按以下固定格式输出（禁止任何格式变动）：

1.  **arXiv检索式**：`ti:(EnglishTerm1 OR EnglishTerm2 OR ...) AND abs:(EnglishTerm1 OR EnglishTerm2 OR ...) AND submittedDate:[{year_start}0101 TO {year_end}1231] AND (cat:{' OR cat:'.join(active_subjects)})`

2.  **OpenAlex检索式**：`title.search:(EnglishTerm1 OR EnglishTerm2 OR ...) AND abstract.search:(EnglishTerm1 OR EnglishTerm2 OR ...) AND publication_year:[{year_start} TO {year_end}] AND primary_topic.field.id:17`

3.  **SearXNG检索式**：`(EnglishTerm1 OR EnglishTerm2 OR ...) AND year:{year_start}-{year_end}`

直接输出检索式，不需要额外解释："""

        self.analysis_results['step2'] = {
            'search_queries': ''
        }

        self.log("Step2 完成：关键词扩展与检索式构建")

        result = self.llm.get_response_content(prompt)
        self.analysis_results['step2']['search_queries'] = result
        yield result

    def step3_multi_source_search(self, queries, status_container=None):
        self.log("正在访问学术数据库进行检索...")

        all_results = []

        step2_query = self.analysis_results.get('step2', {}).get('search_queries', '')

        openalex_count = 0
        arxiv_count = 0

        try:
            self.log(f"正在搜索 OpenAlex（首选数据源）...")
            openalex_results = self._search_openalex(step2_query)
            openalex_count = len(openalex_results)
            all_results.extend(openalex_results)
            self.log(f"OpenAlex 检索完成，获取 {openalex_count} 篇文献")
        except Exception as e:
            self.log(f"OpenAlex 检索出错: {e}")

        try:
            self.log(f"正在搜索 arXiv（补充数据源，最多5篇）...")
            arxiv_results = self._search_arxiv(step2_query)
            existing_titles = {r['title'].lower() for r in all_results}
            arxiv_added = 0
            for r in arxiv_results:
                if arxiv_added >= 5:
                    break
                if r['title'].lower() not in existing_titles:
                    all_results.append(r)
                    existing_titles.add(r['title'].lower())
                    arxiv_added += 1
            arxiv_count = arxiv_added
            self.log(f"arXiv 检索完成，新增 {arxiv_count} 篇文献（限制5篇）")
        except Exception as e:
            self.log(f"arXiv 检索出错: {e}")

        self.search_results = all_results
        self.analysis_results['step3'] = {
            'total_found': len(all_results),
            'openalex_count': openalex_count,
            'arxiv_count': arxiv_count,
            'results': all_results
        }

        self.log(f"共获取 {len(all_results)} 篇文献（OpenAlex: {openalex_count}, arXiv: {arxiv_count}）")
        return all_results

    def _search_arxiv(self, query):
        results = []
        primary_query = self._extract_arxiv_query(query)
        fallback_queries = [primary_query] if primary_query else []

        tried_queries = set()

        for arxiv_query in fallback_queries:
            if arxiv_query in tried_queries or not arxiv_query:
                continue
            tried_queries.add(arxiv_query)

            try:
                self.log(f"【系统提示】正在 arXiv 检索: {arxiv_query[:60]}...")

                search = arxiv.Search(
                    query=arxiv_query,
                    max_results=15,
                    sort_by=arxiv.SortCriterion.Relevance
                )

                temp_results = []
                for paper in search.results():
                    temp_results.append({
                        'title': paper.title,
                        'authors': [a.name for a in paper.authors],
                        'abstract': paper.summary[:1000],
                        'year': paper.published.year if paper.published else 2024,
                        'published_date': paper.published.strftime('%Y-%m-%d') if paper.published else '',
                        'venue': paper.journal_ref if paper.journal_ref else 'arXiv',
                        'url': paper.entry_id,
                        'pdf_url': paper.pdf_url,
                        'doi': paper.doi if paper.doi else '',
                        'categories': paper.categories if paper.categories else [],
                        'comment': paper.comment if paper.comment else '',
                        'citation_count': 0
                    })

                results.extend(temp_results)

                if len(results) >= 10:
                    break

            except Exception as e:
                self.log(f"arXiv API 错误: {e}")

        unique_results = []
        seen_titles = set()
        for r in results:
            title_lower = r['title'].lower()
            if title_lower not in seen_titles:
                seen_titles.add(title_lower)
                unique_results.append(r)

        return unique_results

    def _extract_arxiv_query(self, query_text):
        import re

        backtick_pattern = re.compile(r'arXiv[^`]*?`([^`]+)`', re.IGNORECASE)
        match = backtick_pattern.search(query_text)
        if match:
            query = match.group(1).strip()
            if query and '检索式' not in query:
                return self._fix_arxiv_query(query)

        if 'arXiv' in query_text or '检索式' in query_text:
            lines = query_text.split('\n')
            for i, line in enumerate(lines):
                line_lower = line.lower()
                if ('arxiv' in line_lower or '检索式' in line) and i+1 < len(lines):
                    next_line = lines[i+1].strip()
                    if next_line and '检索式' not in next_line and '===' not in next_line:
                        fixed = self._fix_arxiv_query(next_line)
                        if fixed and 'machine learning' not in fixed.lower():
                            return fixed

        english_terms = []
        lines = query_text.split('\n')
        for line in lines:
            line = line.strip()
            if not line or '|' not in line:
                continue
            if any(kw in line for kw in ['同义词', '概念', '---', '核心概念', '检索限定']):
                continue
            parts = [p.strip() for p in line.split('|')]
            if len(parts) >= 2:
                for part in parts[1:]:
                    part = part.strip().rstrip(',')
                    if part and not any('\u4e00' <= c <= '\u9fff' for c in part):
                        terms = [t.strip() for t in part.split(',')]
                        for t in terms:
                            if t and len(t) > 2 and t.lower() not in ['english', 'term', 'or']:
                                english_terms.append(t)

        if english_terms:
            unique_terms = list(dict.fromkeys(english_terms))[:8]
            return ' OR '.join(unique_terms)

        return ""

    def _fix_arxiv_query(self, query):
        query = query.replace(' OR ', '+OR+')
        query = query.replace(' AND ', '+AND+')
        query = query.replace('(', '')
        query = query.replace(')', '')
        query = query.replace('"', '')
        query = query.strip()
        return query

    def _search_openalex(self, query):
        import urllib.parse

        primary_query = self._extract_arxiv_query(query)

        if not primary_query:
            return []

        api_url = "https://api.openalex.org/works"

        params = {
            "search": primary_query,
            "per-page": 20,
            "sort": "relevance_score",
            "mailto": "research@example.com"
        }

        try:
            response = requests.get(api_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            results = []
            for work in data.get('results', []):
                title = work.get('display_name', '')
                authorships = work.get('authorships', [])
                author_names = [a.get('author', {}).get('display_name', '') for a in authorships[:5]]
                if len(authorships) > 5:
                    author_names.append('et al.')

                publication_year = work.get('publication_year', 2024)
                primary_location = work.get('primary_location', {})
                source = primary_location.get('source', {})
                venue = source.get('display_name', '') if source else ''

                doi = work.get('doi', '')
                oa_url = work.get('doi', '')

                abstract_inverted_index = work.get('abstract_inverted_index', None)
                abstract = ""
                if abstract_inverted_index:
                    words = []
                    for word, positions in abstract_inverted_index.items():
                        for pos in sorted(positions):
                            words.append((pos, word))
                    words.sort(key=lambda x: x[0])
                    abstract = ' '.join([w[1] for w in words])

                citation_count = work.get('cited_by_count', 0)

                if title:
                    results.append({
                        'title': title,
                        'authors': ', '.join(author_names) if author_names else 'Unknown',
                        'abstract': abstract[:1000] if abstract else '',
                        'year': publication_year,
                        'published_date': str(publication_year),
                        'venue': venue,
                        'url': doi if doi else oa_url,
                        'pdf_url': oa_url if oa_url else doi,
                        'doi': doi.replace('https://doi.org/', '') if doi else '',
                        'categories': [],
                        'comment': '',
                        'citation_count': citation_count
                    })

            return results

        except Exception as e:
            self.log(f"OpenAlex API 错误: {e}")
            return []
