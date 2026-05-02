import requests
from bs4 import BeautifulSoup
import urllib.parse
from config import Config

class WebSearch:
    def __init__(self):
        self.search_engine = "academic"
        self.results_count = Config.SEARCH_RESULTS_COUNT
        self.academic_domains = [
            "cnki.net",
            "wanfangdata.com.cn",
            "cqvip.com",
            "xueshu.baidu.com",
            "arxiv.53yu.com",
            "cn.arxiv.org",
            "pubmed.8080.net",
            "cbm.cnki.net",
            "nstl.gov.cn",
            "chaoxing.com",
            "scholar.google.com",
            "semanticscholar.org",
            "arxiv.org",
            "ieeexplore.ieee.org",
            "web of science",
            "pubmed.ncbi.nlm.nih.gov",
            "sciencedirect.com",
            "springer.com",
            "dblp.org"
        ]
        self.excluded_domains = [
            "baidu.com",
            "sina.com.cn",
            "sohu.com",
            "163.com",
            "qq.com",
            "weibo.com",
            "zhihu.com",
            "bilibili.com",
            "douban.com",
            "weixin.qq.com",
            "mp.weixin.qq.com",
            "blog",
            "forum",
            "news",
            "360.cn",
            "taobao.com",
            "jd.com",
            "amazon.cn"
        ]
        self.domestic_sources = {
            "cnki": {"name": "中国知网CNKI", "url": "https://www.cnki.net/", "type": "chinese"},
            "wanfang": {"name": "万方数据", "url": "https://www.wanfangdata.com.cn/", "type": "chinese"},
            "cqvip": {"name": "维普网", "url": "https://www.cqvip.com/", "type": "chinese"},
            "baidu_scholar": {"name": "百度学术", "url": "https://xueshu.baidu.com/", "type": "english"},
            "arxiv_china": {"name": "arXiv中国镜像", "url": "https://arxiv.53yu.com/", "type": "preprint"},
            "arxiv_cas": {"name": "中科院arXiv", "url": "http://cn.arxiv.org/", "type": "preprint"},
            "pubmed_china": {"name": "PubMed中国镜像", "url": "https://pubmed.8080.net/", "type": "medical"},
            "nstl": {"name": "国家科技图书文献中心", "url": "https://www.nstl.gov.cn/", "type": "comprehensive"}
        }
    
    def _is_academic_url(self, url):
        """检查URL是否为学术来源"""
        url_lower = url.lower()
        for excluded in self.excluded_domains:
            if excluded in url_lower:
                return False
        for academic in self.academic_domains:
            if academic in url_lower:
                return True
        return False
    
    def get_search_sources_info(self, literature_type="all"):
        """获取检索源信息，用于显示当前步骤的检索边界"""
        sources_info = []
        if literature_type in ["chinese", "all"]:
            sources_info.append(f"中文核心：CNKI → 万方 → 维普")
        if literature_type in ["english", "all"]:
            sources_info.append(f"英文SCI/顶会：百度学术 → arXiv镜像 → 谷歌学术镜像")
        if literature_type in ["preprint", "all"]:
            sources_info.append(f"英文预印本：arXiv中国镜像 → 中科院arXiv")
        if literature_type in ["medical", "all"]:
            sources_info.append(f"医学文献：PubMed中国镜像 → CBM")
        if literature_type == "comprehensive":
            sources_info.append(f"综合溯源：NSTL → 超星读书")
        return " | ".join(sources_info) if sources_info else "全类型学术数据库"
    
    def search_arxiv(self, query):
        """搜索arXiv学术数据库"""
        encoded_query = urllib.parse.quote(query)
        url = f"http://export.arxiv.org/api/query?search_query=all:{encoded_query}&start=0&max_results={self.results_count}&sortBy=relevance&sortOrder=descending"
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'xml')
            results = []
            
            for entry in soup.find_all('entry')[:self.results_count]:
                title = entry.find('title')
                summary = entry.find('summary')
                authors = entry.find_all('author')
                published = entry.find('published')
                link = entry.find('id')
                
                results.append({
                    'title': title.get_text().replace('\n', ' ').strip() if title else "",
                    'url': link.get_text() if link else "",
                    'description': summary.get_text()[:500] if summary else "",
                    'authors': ', '.join([a.find('name').get_text() for a in authors if a.find('name')]),
                    'published': published.get_text()[:10] if published else "",
                    'source': 'arXiv'
                })
            
            return results
        except Exception as e:
            print(f"arXiv search error: {e}")
            return []
    
    def search_semantic_scholar(self, query):
        """搜索Semantic Scholar学术数据库"""
        encoded_query = urllib.parse.quote(query)
        url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={encoded_query}&limit={self.results_count}&fields=title,authors,year,abstract,venue,journal,externalId"
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json"
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            results = []
            for paper in data.get('data', [])[:self.results_count]:
                authors = paper.get('authors', [])
                results.append({
                    'title': paper.get('title', ''),
                    'url': f"https://www.semanticscholar.org/paper/{paper.get('paperId', '')}",
                    'description': paper.get('abstract', '')[:500] if paper.get('abstract') else "",
                    'authors': ', '.join([a.get('name', '') for a in authors[:5]]),
                    'published': str(paper.get('year', '')),
                    'venue': paper.get('venue', ''),
                    'source': 'Semantic Scholar'
                })
            
            return results
        except Exception as e:
            print(f"Semantic Scholar search error: {e}")
            return []
    
    def search_google_scholar(self, query):
        """搜索Google Scholar（通过模拟）"""
        encoded_query = urllib.parse.quote(query)
        url = f"https://scholar.google.com/scholar?q={encoded_query}&hl=zh-CN&as_sdt=0,5&as_ylo=2021&as_yhi=2026"
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            for item in soup.find_all('div', class_='gs_r')[:self.results_count]:
                title_tag = item.find('h3', class_='gs_rt')
                if title_tag:
                    link_tag = title_tag.find('a')
                    if link_tag:
                        title = link_tag.get_text()
                        url_link = link_tag.get('href', '')
                        
                        author_tag = item.find('div', class_='gs_a')
                        desc_tag = item.find('div', class_='gs_rs')
                        
                        results.append({
                            'title': title,
                            'url': url_link,
                            'description': desc_tag.get_text() if desc_tag else "",
                            'authors': author_tag.get_text() if author_tag else "",
                            'source': 'Google Scholar'
                        })
            
            return results
        except Exception as e:
            print(f"Google Scholar search error: {e}")
            return []
    
    def search_cnki(self, query):
        """搜索CNKI中国知网"""
        encoded_query = urllib.parse.quote(query)
        url = f"https://kns.cnki.net/kns8s/defaultresult/index?classid=YSTT4HG0&kw={encoded_query}&kf=1&pagercur=1"
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            for item in soup.find_all('div', class_='result')[:self.results_count]:
                title_tag = item.find('a', class_='title')
                if title_tag:
                    results.append({
                        'title': title_tag.get_text().strip(),
                        'url': title_tag.get('href', ''),
                        'description': item.find('span', class_='abstract').get_text() if item.find('span', class_='abstract') else "",
                        'source': 'CNKI'
                    })
            
            return results
        except Exception as e:
            print(f"CNKI search error: {e}")
            return []
    
    def search_academic(self, query):
        """执行纯学术数据库检索（核心方法）"""
        all_results = []
        
        semantic_results = self.search_semantic_scholar(query)
        all_results.extend(semantic_results)
        
        arxiv_results = self.search_arxiv(query)
        all_results.extend(arxiv_results)
        
        scholar_results = self.search_google_scholar(query)
        all_results.extend(scholar_results)
        
        cnki_results = self.search_cnki(query)
        all_results.extend(cnki_results)
        
        seen_titles = set()
        unique_results = []
        for r in all_results:
            title_key = r['title'][:50].lower()
            if title_key not in seen_titles:
                seen_titles.add(title_key)
                unique_results.append(r)
        
        return unique_results[:self.results_count]
    
    def search(self, query):
        """执行学术检索（禁用通用搜索）"""
        return self.search_academic(query)
    
    def fetch_page_content(self, url):
        """获取网页内容"""
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 提取主要内容
            content = ""
            for tag in soup.find_all(['p', 'h1', 'h2', 'h3', 'h4']):
                content += tag.get_text() + "\n\n"
            
            return content.strip()[:5000]  # 限制长度
        except Exception as e:
            print(f"Fetch page error: {e}")
            return ""