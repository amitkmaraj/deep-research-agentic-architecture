import requests
from bs4 import BeautifulSoup
def read_url(url: str) -> str:
    """
    Reads the content of a URL and returns the text.
    
    Args:
        url: The URL to read.
        
    Returns:
        The text content of the page, or an error message.
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
            
        text = soup.get_text()
        
        # Break into lines and remove leading/trailing space on each
        lines = (line.strip() for line in text.splitlines())
        # Break multi-headlines into a line each
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        # Drop blank lines
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text[:10000] # Limit to 10k chars to avoid context window issues
    except Exception as e:
        return f"Error reading URL {url}: {str(e)}"
