import requests
from bs4 import BeautifulSoup
import trafilatura
import xmltodict
from urllib.parse import urljoin, urlparse
import time
import re

class RecursiveCrawler:
    def __init__(self, base_url, max_pages=50, max_depth=2):
        self.base_url = base_url
        self.domain = urlparse(base_url).netloc
        self.max_pages = max_pages
        self.max_depth = max_depth
        self.visited = set()
        self.to_visit = [(base_url, 0)]
        self.results = []

    def is_valid_url(self, url):
        parsed = urlparse(url)
        return parsed.netloc == self.domain and not any(ext in parsed.path.lower() for ext in ['.pdf', '.jpg', '.png', '.zip', '.exe'])

    def get_links_from_page(self, url):
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code != 200:
                return []
            
            soup = BeautifulSoup(response.content, 'html.parser')
            links = []
            for a in soup.find_all('a', href=True):
                full_url = urljoin(url, a['href']).split('#')[0]
                if self.is_valid_url(full_url):
                    links.append(full_url)
            return list(set(links))
        except Exception as e:
            print(f"Error getting links from {url}: {e}")
            return []

    def get_data_from_sitemap(self, url):
        """Try to find and parse sitemap.xml"""
        sitemap_url = urljoin(self.base_url, "/sitemap.xml")
        try:
            response = requests.get(sitemap_url, timeout=10)
            if response.status_code == 200:
                data = xmltodict.parse(response.content)
                if 'urlset' in data and 'url' in data['urlset']:
                    urls = data['urlset']['url']
                    return [u['loc'] for u in urls if isinstance(u, dict) and 'loc' in u]
        except:
            pass
        return []

    def crawl(self):
        # First check sitemap
        sitemap_urls = self.get_data_from_sitemap(self.base_url)
        for url in sitemap_urls:
            if self.is_valid_url(url) and url not in self.visited:
                self.to_visit.append((url, 1))

        while self.to_visit and len(self.visited) < self.max_pages:
            current_url, depth = self.to_visit.pop(0)
            if current_url in self.visited or depth > self.max_depth:
                continue

            print(f"Crawling: {current_url} (depth {depth})")
            content, metadata = self.extract_page_data(current_url)
            if content:
                self.results.append((content, metadata))
                self.visited.add(current_url)

                if depth < self.max_depth:
                    new_links = self.get_links_from_page(current_url)
                    for link in new_links:
                        if link not in self.visited:
                            self.to_visit.append((link, depth + 1))
            
            time.sleep(0.1) # Small delay to be respectful

        return self.results

    def extract_page_data(self, url):
        """Extract main text and metadata using trafilatura."""
        try:
            downloaded = trafilatura.fetch_url(url)
            if downloaded is None:
                return None, None
            
            # Extract main content
            text = trafilatura.extract(downloaded, include_links=False, include_images=False, include_tables=True)
            if not text:
                return None, None
            
            # Extract metadata
            soup = BeautifulSoup(downloaded, 'html.parser')
            page_title = soup.title.string.strip() if soup.title else url.split("/")[-1]
            description = soup.find("meta", attrs={"name": "description"})
            
            metadata = {
                'title': page_title,
                'url': url,
                'description': description.get("content") if description else page_title
            }
            return text, metadata
        except Exception as e:
            print(f"Error extracting data from {url}: {e}")
            return None, None

def get_data_from_website(url):
    """Refactored legacy function to use RecursiveCrawler."""
    crawler = RecursiveCrawler(url, max_pages=1, max_depth=0)
    res = crawler.crawl()
    if res:
        return res[0]
    return None, None

def crawl_site_recursively(url, max_pages=50, max_depth=2):
    crawler = RecursiveCrawler(url, max_pages=max_pages, max_depth=max_depth)
    return crawler.crawl()
