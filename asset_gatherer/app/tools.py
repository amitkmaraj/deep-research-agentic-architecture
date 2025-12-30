```python
import requests
from bs4 import BeautifulSoup
import urllib.parse
from google.adk.tools import toolgger

logger = toolgger(__name__)

def find_best_image_url(url: str) -> str:
    """
    Analyzes a URL to find the best direct image link.
    - Follows redirects.
    - If the final URL is an image, returns it.
    - If the final URL is a webpage, attempts to extract the main image (e.g., og:image).
    
    Args:
        url: The URL to analyze.
        
    Returns:
        A direct image URL (starting with http/https) or an error message.
    """
    try:
        logger.info(f"Analyzing URL: {url}")
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        
        # Helper function to validate image URL
        def validate_image(img_url):
            try:
                # Use GET with stream=True
                response = requests.get(img_url, allow_redirects=True, timeout=5, headers=headers, stream=True)
                if response.status_code == 200:
                    content_type = response.headers.get('Content-Type', '').lower()
                    if content_type.startswith('image/'):
                        # Check magic bytes (first 12 bytes covers most common formats)
                        try:
                            chunk = next(response.iter_content(chunk_size=12), b'')
                            # PNG: 89 50 4E 47 0D 0A 1A 0A
                            # JPEG: FF D8 FF
                            # GIF: 47 49 46 38
                            # WEBP: RIFF ... WEBP
                            if chunk.startswith(b'\x89PNG\r\n\x1a\n') or \
                               chunk.startswith(b'\xff\xd8\xff') or \
                               chunk.startswith(b'GIF8') or \
                               (chunk.startswith(b'RIFF') and chunk[8:12] == b'WEBP'):
                                return True, response.url
                            else:
                                logger.warning(f"Magic bytes check failed for {img_url}: {chunk.hex()}")
                        except Exception as e:
                            logger.warning(f"Failed to read magic bytes for {img_url}: {e}")
                            # If we can't read bytes but headers are good, maybe let it pass? 
                            # But user wants strict check. Let's be strict.
                            return False, None
                return False, None
            except Exception:
                return False, None

        # 1. Check if the input URL is already a direct image
        is_valid, final_img_url = validate_image(url)
        if is_valid:
            logger.info(f"Direct image found: {final_img_url}")
            return final_img_url

        # 2. If not, fetch the page to scrape
        try:
            response = requests.get(url, allow_redirects=True, timeout=10, headers=headers)
            if response.status_code != 200:
                return f"Error: URL returned status {response.status_code}"
            final_page_url = response.url
        except Exception as e:
            return f"Error: Failed to fetch page: {e}"

        soup = BeautifulSoup(response.content, 'html.parser')
        
        # 3. Try og:image
        og_image = soup.find("meta", property="og:image")
        if og_image and og_image.get("content"):
            img_url = og_image["content"]
            if img_url.startswith('/'):
                from urllib.parse import urljoin
                img_url = urljoin(final_page_url, img_url)
            
            is_valid, validated_url = validate_image(img_url)
            if is_valid:
                logger.info(f"Extracted and validated og:image: {validated_url}")
                return validated_url

        # 4. Try twitter:image
        twitter_image = soup.find("meta", name="twitter:image")
        if twitter_image and twitter_image.get("content"):
            img_url = twitter_image["content"]
            if img_url.startswith('/'):
                from urllib.parse import urljoin
                img_url = urljoin(final_page_url, img_url)
            
            is_valid, validated_url = validate_image(img_url)
            if is_valid:
                logger.info(f"Extracted and validated twitter:image: {validated_url}")
                return validated_url
                
        # 5. Fallback: Find the largest image on the page
        images = soup.find_all('img')
        best_img = None
        max_area = 0
        
        for img in images:
            src = img.get('src')
            if not src:
                continue
                
            # Skip small icons/tracking pixels
            width = img.get('width')
            height = img.get('height')
            
            try:
                w = int(width) if width else 0
                h = int(height) if height else 0
                area = w * h
            except ValueError:
                area = 0
                
            # Prefer images with relevant keywords in alt text
            alt = img.get('alt', '').lower()
            score = area
            if any(k in alt for k in ['diagram', 'chart', 'architecture', 'model', 'overview']):
                score += 100000 # Boost relevance
            
            if score > max_area:
                max_area = score
                best_img = src

        if best_img:
            if best_img.startswith('/'):
                from urllib.parse import urljoin
                best_img = urljoin(final_page_url, best_img)
            
            is_valid, validated_url = validate_image(best_img)
            if is_valid:
                logger.info(f"Extracted and validated best <img> tag: {validated_url}")
                return validated_url
            else:
                logger.warning(f"Extracted image {best_img} failed validation")

        return f"Error: No suitable, accessible image found on page {final_page_url}"

    except Exception as e:
        logger.error(f"Error analyzing URL {url}: {e}")
        return f"Error: {str(e)}"
