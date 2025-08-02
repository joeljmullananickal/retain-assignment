import re
import random
import string
from urllib.parse import urlparse
from typing import Optional

def validate_url(url: str) -> bool:
    """
    Validate if a URL is properly formatted
    
    Args:
        url: The URL to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    if not url or not isinstance(url, str):
        return False
    
    # Normalize URL first to handle URLs without scheme
    normalized_url = normalize_url(url)
    
    # Basic URL pattern validation
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    if not url_pattern.match(normalized_url):
        return False
    
    # Additional validation using urlparse
    try:
        parsed = urlparse(normalized_url)
        return all([parsed.scheme, parsed.netloc])
    except Exception:
        return False

def generate_short_code(length: int = 6) -> str:
    """
    Generate a random alphanumeric short code
    
    Args:
        length: Length of the short code (default: 6)
        
    Returns:
        str: Random alphanumeric string
    """
    characters = string.ascii_letters + string.digits  # a-z, A-Z, 0-9
    return ''.join(random.choice(characters) for _ in range(length))

def generate_unique_short_code(url_shortener, length: int = 6, max_attempts: int = 100) -> Optional[str]:
    """
    Generate a unique short code that doesn't already exist
    
    Args:
        url_shortener: The URLShortener instance
        length: Length of the short code
        max_attempts: Maximum attempts to generate unique code
        
    Returns:
        str: Unique short code if found, None if max attempts reached
    """
    for _ in range(max_attempts):
        short_code = generate_short_code(length)
        if short_code not in url_shortener.url_mappings:
            return short_code
    return None

def normalize_url(url: str) -> str:
    """
    Normalize URL by ensuring it has a scheme
    
    Args:
        url: The URL to normalize
        
    Returns:
        str: Normalized URL with scheme
    """
    if not url.startswith(('http://', 'https://')):
        return f'https://{url}'
    return url