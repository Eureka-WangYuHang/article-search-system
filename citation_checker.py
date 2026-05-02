import requests
import time
from typing import Optional, Dict, List, Any


class CitationChecker:
    def __init__(self, email: str = "research@example.com", timeout: int = 10):
        self.base_url = "https://api.openalex.org"
        self.email = email
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": f"Mozilla/5.0 (compatible; CitationChecker/1.0; mailto:{email})",
            "Accept": "application/json"
        })

    def search_papers(self, query: str, per_page: int = 10) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/works"
        params = {
            "search": query,
            "per-page": per_page,
            "mailto": self.email
        }
        try:
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            return data.get("results", [])
        except requests.exceptions.RequestException as e:
            print(f"OpenAlex search error: {e}")
            return []

    def get_citation_count(self, title: str) -> Optional[Dict[str, Any]]:
        papers = self.search_papers(title, per_page=1)
        if papers:
            paper = papers[0]
            primary_location = paper.get("primary_location") or {}
            source = primary_location.get("source") or {}

            return {
                "title": paper.get("display_name", ""),
                "citation_count": paper.get("cited_by_count", 0),
                "year": paper.get("publication_year"),
                "doi": paper.get("doi", ""),
                "authors": self._format_authors(paper.get("authorships", [])),
                "journal": source.get("display_name", ""),
                "openalex_id": paper.get("id", "").replace("https://openalex.org/", "")
            }
        return None

    def get_citations_batch(self, titles: List[str], delay: float = 0.5) -> Dict[str, Dict[str, Any]]:
        results = {}
        for title in titles:
            result = self.get_citation_count(title)
            if result:
                results[title] = result
            time.sleep(delay)
        return results

    def _format_authors(self, authorships: List[Dict]) -> str:
        authors = []
        for a in authorships[:5]:
            author_name = a.get("author", {}).get("display_name", "")
            if author_name:
                authors.append(author_name)
        if len(authorships) > 5:
            authors.append(f"et al.")
        return ", ".join(authors) if authors else "Unknown"

    def enrich_search_results(self, papers: List[Dict]) -> List[Dict]:
        titles = [p.get("title", p.get("title", "")) for p in papers]
        citations = self.get_citations_batch(titles, delay=0.3)

        enriched = []
        for paper in papers:
            title = paper.get("title", "")
            if title in citations:
                paper["citation_count"] = citations[title]["citation_count"]
                paper["openalex_id"] = citations[title]["openalex_id"]
            else:
                paper["citation_count"] = paper.get("citation_count", 0)
                paper["openalex_id"] = ""
            enriched.append(paper)
        return enriched


if __name__ == "__main__":
    checker = CitationChecker()

    test_queries = [
        "Attention is all you need",
        "BERT: Pre-training of Deep Bidirectional Transformers",
        "Generative Adversarial Networks"
    ]

    for query in test_queries:
        result = checker.get_citation_count(query)
        if result:
            print(f"\n{result['title']}")
            print(f"  Citations: {result['citation_count']}")
            print(f"  Year: {result['year']}")
            print(f"  DOI: {result['doi']}")
        print("-" * 50)
