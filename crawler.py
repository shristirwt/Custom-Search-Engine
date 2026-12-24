import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urldefrag, urlparse
from collections import deque 


def fetch_page(url):
    
    try:
        response = requests.get(url, timeout=10)
        
        if response.status_code != 200:
            print(f"Failed to fetch {url} - Status: {response.status_code}")
            return None
        
        content_type = response.headers.get("Content-Type", "")
        
        if "text/html" not in content_type:
            print(f"Skipping non-HTML content: {url}")
            return None
        
        return response.text 
    
    except requests.RequestException as e:
        print(f"Error fetching {url}: {e}")
        return None 


def extract_links(html, base_url, allowed_domain):
    
    soup = BeautifulSoup(html, "html.parser")
    
    links = set()
    
    for link in soup.find_all("a", href=True):
        href = link["href"]
        
        absolute_url = urljoin(base_url, href)
        
        clean_url, _ = urldefrag(absolute_url)
        
        parsed_url = urlparse(clean_url)
        
        if parsed_url.scheme in ("http", "https") and parsed_url.netloc == allowed_domain:
            links.add(clean_url)
        
    return list(links)


def extract_text(html):
    soup = BeautifulSoup(html, "html.parser")
    
    title = soup.title.get_text(strip=True) if soup.title else ""
    
    text = soup.get_text(separator=" ", strip=True)
    
    return title, text 


def crawl(start_url, max_pages=None):
    allowed_domain = urlparse(start_url).netloc
    
    queue = deque([start_url])
    discovered = {start_url}
    
    visited = set()
    documents = {}
    failed_pages = 0
    
    while queue and (max_pages is None or len(visited) < max_pages):
        current_url = queue.popleft()
        
        if current_url in visited:
            continue
        
        print(f"Crawling: {current_url}")
        
        visited.add(current_url)
        
        response = fetch_page(current_url)
        
        if response is None:
            failed_pages += 1
            continue
        
        title, text = extract_text(response)
        
        documents[len(documents)+1] = {
            "url": current_url,
            "title": title,
            "text": text
        }
        
        links = extract_links(response, current_url, allowed_domain)
        
        for link in links:
            if link not in discovered:
                discovered.add(link)
                queue.append(link)
                
    print("\nCrawl Statistics")
    print(f"Pages discovered: {len(discovered)}")
    print(f"Pages successfully crawled: {len(documents)}")
    print(f"Pages failed/skipped: {failed_pages}")
                
    if max_pages is not None and len(visited) >= max_pages:
        print(f"Maximum page limit reached: {max_pages}")            
    
    return documents
    
