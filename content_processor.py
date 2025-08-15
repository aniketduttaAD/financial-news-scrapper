from typing import Dict, List, Any
from bs4 import BeautifulSoup
import logging
from datetime import datetime

class PulseContentProcessor:
    """Lightweight content processor specifically for Zerodha Pulse news"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def parse_pulse_news(self, html_content: str) -> List[Dict[str, Any]]:
        """
        Parse Zerodha Pulse news articles from HTML content
        
        Args:
            html_content: Raw HTML content from Pulse website
        
        Returns:
            List of parsed news articles
        """
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            return self._parse_pulse_news(soup)
        except Exception as e:
            self.logger.error(f"Error parsing Pulse content: {str(e)}")
            return []
    
    def _parse_pulse_news(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """
        Extract news articles from Zerodha Pulse HTML
        
        Args:
            soup: BeautifulSoup object of the HTML content
        
        Returns:
            List of dictionaries containing article information
        """
        articles = []
        seen_titles = set()
        
        try:
            # Find all title elements
            title_elements = soup.find_all('h2', class_='title')
            
            for title_elem in title_elements:
                try:
                    title_text = title_elem.get_text(strip=True)
                    
                    # Skip duplicates
                    if title_text in seen_titles:
                        continue
                    seen_titles.add(title_text)
                    
                    # Extract URL from title link
                    title_link = title_elem.find('a')
                    article_url = title_link.get('href', '') if title_link else ''
                    
                    # Find the closest parent container
                    parent = title_elem.find_parent('div')
                    
                    # Find description from the first sibling div after the title
                    description = ""
                    
                    # The description is typically in the first div sibling after the title
                    desc_elem = title_elem.find_next_sibling('div')
                    if desc_elem:
                        description = desc_elem.get_text(strip=True)
                    
                    # If no description found, try other methods
                    if not description:
                        # Look for any sibling with substantial text content
                        next_elem = title_elem.find_next_sibling()
                        attempts = 0
                        while next_elem and attempts < 3 and not description:
                            if hasattr(next_elem, 'get_text'):
                                text = next_elem.get_text(strip=True)
                                # Check if this looks like a description (not a timestamp or source)
                                if (len(text) > 30 and 
                                    not text.startswith('—') and 
                                    not text.endswith('ago') and
                                    not text.startswith('©') and
                                    'minutes ago' not in text and
                                    'hours ago' not in text):
                                    description = text
                                    break
                            next_elem = next_elem.find_next_sibling()
                            attempts += 1
                    
                    # Fallback to URL-based description
                    if not description and article_url:
                        url_parts = article_url.split('/')[-1].replace('-', ' ').replace('.html', '')
                        description = url_parts.replace('_', ' ').title()
                    elif not description:
                        description = "Click to read full article"
                    
                    # Extract timestamp and source from the same parent or nearby elements
                    timestamp = ""
                    source = ""
                    if parent:
                        date_elem = parent.find('span', class_='date')
                        timestamp = date_elem.get_text(strip=True) if date_elem else ""
                        
                        feed_elem = parent.find('span', class_='feed')
                        source = feed_elem.get_text(strip=True) if feed_elem else ""
                    
                    # Only add if we have meaningful content
                    if title_text and (description or timestamp):
                        articles.append({
                            'title': title_text,
                            'description': description,
                            'timestamp': timestamp,
                            'source': source,
                            'url': article_url,
                            'parsed_at': datetime.now().isoformat()
                        })
                
                except Exception as e:
                    self.logger.warning(f"Error parsing individual article: {str(e)}")
                    continue
        
        except Exception as e:
            self.logger.error(f"Error in _parse_pulse_news: {str(e)}")
        
        self.logger.info(f"Successfully parsed {len(articles)} articles")
        return articles