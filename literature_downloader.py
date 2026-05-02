import os
import requests
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from config import Config

class LiteratureDownloader:
    def __init__(self):
        self.save_dir = Config.LITERATURE_SAVE_DIR
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
    
    def download_pdf(self, url, filename=None):
        """下载PDF文件"""
        try:
            response = requests.get(url, headers=self.headers, timeout=60)
            response.raise_for_status()
            
            if not filename:
                filename = url.split('/')[-1]
                if not filename.endswith('.pdf'):
                    filename = f"{filename}.pdf"
            
            filepath = os.path.join(self.save_dir, filename)
            
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            print(f"Downloaded: {filepath}")
            return filepath
        except Exception as e:
            print(f"PDF download error: {e}")
            return None
    
    def search_arxiv(self, query, max_results=5):
        """在arXiv搜索论文"""
        encoded_query = query.replace(' ', '+')
        url = f"https://arxiv.org/search/?query={encoded_query}&searchtype=all&max_results={max_results}"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            for item in soup.find_all('li', class_='arxiv-result')[:max_results]:
                title_tag = item.find('p', class_='title')
                authors_tag = item.find('p', class_='authors')
                abstract_tag = item.find('span', class_='abstract-full')
                pdf_link = item.find('a', href=True, text='pdf')
                
                if title_tag and pdf_link:
                    results.append({
                        'title': title_tag.get_text().strip(),
                        'authors': authors_tag.get_text().strip() if authors_tag else "",
                        'abstract': abstract_tag.get_text().strip() if abstract_tag else "",
                        'pdf_url': urljoin('https://arxiv.org', pdf_link['href']),
                        'source': 'arXiv'
                    })
            
            return results
        except Exception as e:
            print(f"arXiv search error: {e}")
            return []
    
    def search_google_scholar(self, query, max_results=5):
        """搜索Google学术（使用镜像）"""
        # 使用Google学术镜像
        mirrors = [
            "https://scholar.google.com/scholar?q=",
            "https://scholar.google.com.hk/scholar?q="
        ]
        
        encoded_query = query.replace(' ', '+')
        
        for base_url in mirrors:
            url = f"{base_url}{encoded_query}"
            try:
                response = requests.get(url, headers=self.headers, timeout=30)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.text, 'html.parser')
                results = []
                
                for item in soup.find_all('div', class_='gs_r gs_or gs_scl')[:max_results]:
                    title_tag = item.find('h3', class_='gs_rt')
                    link_tag = item.find('a', href=True)
                    snippet_tag = item.find('div', class_='gs_rs')
                    cite_tag = item.find('div', class_='gs_a')
                    
                    if title_tag and link_tag:
                        results.append({
                            'title': title_tag.get_text(),
                            'url': link_tag['href'],
                            'snippet': snippet_tag.get_text() if snippet_tag else "",
                            'citation': cite_tag.get_text() if cite_tag else "",
                            'source': 'Google Scholar'
                        })
                
                if results:
                    return results
            except Exception as e:
                print(f"Google Scholar error: {e}")
        
        return []
    
    def download_literature(self, query, source='arxiv', download_count=3):
        """下载文献"""
        if source == 'arxiv':
            papers = self.search_arxiv(query, max_results=download_count)
        else:
            papers = self.search_google_scholar(query, max_results=download_count)
        
        downloaded = []
        for paper in papers:
            if 'pdf_url' in paper:
                filepath = self.download_pdf(paper['pdf_url'])
                if filepath:
                    downloaded.append({**paper, 'local_path': filepath})
        
        return downloaded