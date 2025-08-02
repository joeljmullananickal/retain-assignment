import time
from typing import Dict, Optional
from threading import Lock

class URLShortener:
    """In-memory URL shortener service with thread-safe operations"""
    
    def __init__(self):
        # Store URL mappings: short_code -> (original_url, created_at, clicks)
        self.url_mappings: Dict[str, tuple] = {}
        # Store reverse mappings: original_url -> short_code (for deduplication)
        self.reverse_mappings: Dict[str, str] = {}
        # Thread lock for concurrent access
        self.lock = Lock()
    
    def create_short_url(self, original_url: str, short_code: str) -> bool:
        """
        Create a new URL mapping
        
        Args:
            original_url: The original long URL
            short_code: The generated short code
            
        Returns:
            bool: True if created successfully, False if already exists
        """
        with self.lock:
            # Check if URL already exists
            if original_url in self.reverse_mappings:
                return False
            
            # Check if short code already exists
            if short_code in self.url_mappings:
                return False
            
            # Create new mapping
            created_at = time.time()
            self.url_mappings[short_code] = (original_url, created_at, 0)
            self.reverse_mappings[original_url] = short_code
            return True
    
    def get_original_url(self, short_code: str) -> Optional[str]:
        """
        Get the original URL for a short code and increment click count
        
        Args:
            short_code: The short code to look up
            
        Returns:
            str: The original URL if found, None otherwise
        """
        with self.lock:
            if short_code not in self.url_mappings:
                return None
            
            # Get current data and increment clicks
            original_url, created_at, clicks = self.url_mappings[short_code]
            self.url_mappings[short_code] = (original_url, created_at, clicks + 1)
            return original_url
    
    def get_stats(self, short_code: str) -> Optional[Dict]:
        """
        Get statistics for a short code
        
        Args:
            short_code: The short code to get stats for
            
        Returns:
            dict: Stats dictionary with url, clicks, created_at if found, None otherwise
        """
        with self.lock:
            if short_code not in self.url_mappings:
                return None
            
            original_url, created_at, clicks = self.url_mappings[short_code]
            return {
                'url': original_url,
                'clicks': clicks,
                'created_at': time.strftime('%Y-%m-%dT%H:%M:%S', time.localtime(created_at))
            }
    
    def url_exists(self, original_url: str) -> Optional[str]:
        """
        Check if a URL already exists and return its short code
        
        Args:
            original_url: The URL to check
            
        Returns:
            str: The existing short code if found, None otherwise
        """
        with self.lock:
            return self.reverse_mappings.get(original_url)
    
    def get_all_mappings(self) -> Dict[str, Dict]:
        """
        Get all URL mappings (for testing/debugging)
        
        Returns:
            dict: All mappings with their stats
        """
        with self.lock:
            result = {}
            for short_code, (original_url, created_at, clicks) in self.url_mappings.items():
                result[short_code] = {
                    'url': original_url,
                    'clicks': clicks,
                    'created_at': time.strftime('%Y-%m-%dT%H:%M:%S', time.localtime(created_at))
                }
            return result