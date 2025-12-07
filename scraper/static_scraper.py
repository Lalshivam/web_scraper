import httpx
from selectolax.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from datetime import datetime, timezone
import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)


class StaticScraper:
    """Scrapes static HTML content using httpx and selectolax"""
    
    def __init__(self):
        self.timeout = 30.0
        
    async def scrape(self, url: str) -> Dict[str, Any]:
        """Scrape a URL and return structured data"""
        errors = []
        
        try:
            # Fetch the HTML
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
                response = await client.get(url)
                response.raise_for_status()
                html = response.text
                final_url = str(response.url)
                
        except httpx.TimeoutException:
            errors.append({
                "message": f"Timeout fetching {url}",
                "phase": "fetch"
            })
            raise
        except httpx.HTTPError as e:
            errors.append({
                "message": f"HTTP error: {str(e)}",
                "phase": "fetch"
            })
            raise
        except Exception as e:
            errors.append({
                "message": f"Failed to fetch URL: {str(e)}",
                "phase": "fetch"
            })
            raise
            
        # Parse HTML
        try:
            tree = HTMLParser(html)
            
            # Extract metadata
            meta = self._extract_metadata(tree, final_url)
            
            # Extract sections
            sections = self._extract_sections(tree, final_url)
            
            result = {
                "url": url,
                "scrapedAt": datetime.now(timezone.utc).isoformat(),
                "meta": meta,
                "sections": sections,
                "interactions": {
                    "clicks": [],
                    "scrolls": 0,
                    "pages": [final_url]
                },
                "errors": errors
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error parsing HTML: {str(e)}")
            errors.append({
                "message": f"Failed to parse HTML: {str(e)}",
                "phase": "parse"
            })
            raise
    
    def _extract_metadata(self, tree: HTMLParser, base_url: str) -> Dict[str, Any]:
        """Extract page metadata"""
        
        # Title
        title = ""
        title_node = tree.css_first("title")
        if title_node:
            title = title_node.text(strip=True)
        
        # Try og:title if no title
        if not title:
            og_title = tree.css_first("meta[property='og:title']")
            if og_title:
                title = og_title.attributes.get("content", "")
        
        # Description
        description = ""
        desc_node = tree.css_first("meta[name='description']")
        if desc_node:
            description = desc_node.attributes.get("content", "")
        
        # Try og:description if no description
        if not description:
            og_desc = tree.css_first("meta[property='og:description']")
            if og_desc:
                description = og_desc.attributes.get("content", "")
        
        # Language
        language = "en"
        html_node = tree.css_first("html")
        if html_node:
            lang = html_node.attributes.get("lang", "en")
            language = lang.split("-")[0] if lang else "en"
        
        # Canonical
        canonical = None
        canon_node = tree.css_first("link[rel='canonical']")
        if canon_node:
            canonical = canon_node.attributes.get("href", "")
            if canonical:
                canonical = urljoin(base_url, canonical)
        
        return {
            "title": title,
            "description": description,
            "language": language,
            "canonical": canonical
        }
    
    def _extract_sections(self, tree: HTMLParser, base_url: str) -> List[Dict[str, Any]]:
        """Extract page sections"""
        sections = []
        section_id = 0
        
        # Try to find semantic sections
        semantic_sections = tree.css("header, nav, main, section, article, aside, footer")
        
        if semantic_sections:
            for element in semantic_sections:
                section_data = self._parse_section(element, base_url, section_id)
                if section_data and section_data["content"]["text"]:
                    sections.append(section_data)
                    section_id += 1
        else:
            # Fall back to divs with meaningful content
            main_content = tree.css_first("body")
            if main_content:
                section_data = self._parse_section(main_content, base_url, section_id)
                if section_data:
                    sections.append(section_data)
        
        # If still no sections, create a default one
        if not sections:
            body = tree.css_first("body")
            if body:
                sections.append(self._parse_section(body, base_url, 0))
        
        return sections
    
    def _parse_section(self, element, base_url: str, section_id: int) -> Optional[Dict[str, Any]]:
        """Parse a single section element"""
        
        # Determine section type
        tag_name = element.tag.lower() if hasattr(element, 'tag') else 'unknown'
        section_type = self._determine_section_type(element, tag_name)
        
        # Extract content
        headings = self._extract_headings(element)
        text = self._extract_text(element)
        links = self._extract_links(element, base_url)
        images = self._extract_images(element, base_url)
        lists = self._extract_lists(element)
        tables = self._extract_tables(element)
        
        # Generate label
        label = self._generate_label(headings, text, section_type)
        
        # Get raw HTML (truncated)
        raw_html = element.html
        truncated = False
        if len(raw_html) > 5000:
            raw_html = raw_html[:5000] + "..."
            truncated = True
        
        return {
            "id": f"{section_type}-{section_id}",
            "type": section_type,
            "label": label,
            "sourceUrl": base_url,
            "content": {
                "headings": headings,
                "text": text,
                "links": links,
                "images": images,
                "lists": lists,
                "tables": tables
            },
            "rawHtml": raw_html,
            "truncated": truncated
        }
    
    def _determine_section_type(self, element, tag_name: str) -> str:
        """Determine the type of section"""
        
        # Check tag name
        if tag_name == "header":
            return "hero"
        elif tag_name == "nav":
            return "nav"
        elif tag_name == "footer":
            return "footer"
        
        # Check class names for common patterns
        class_attr = element.attributes.get("class", "").lower()
        id_attr = element.attributes.get("id", "").lower()
        
        combined = f"{class_attr} {id_attr}"
        
        if any(word in combined for word in ["hero", "banner", "jumbotron"]):
            return "hero"
        elif any(word in combined for word in ["pricing", "price", "plan"]):
            return "pricing"
        elif any(word in combined for word in ["faq", "question"]):
            return "faq"
        elif any(word in combined for word in ["grid", "gallery"]):
            return "grid"
        elif any(word in combined for word in ["list", "items"]):
            return "list"
        elif tag_name in ["section", "article"]:
            return "section"
        
        return "unknown"
    
    def _extract_headings(self, element) -> List[str]:
        """Extract headings from element"""
        headings = []
        for h in element.css("h1, h2, h3, h4, h5, h6"):
            text = h.text(strip=True)
            if text:
                headings.append(text)
        return headings
    
    def _extract_text(self, element) -> str:
        """Extract text content from element"""
        # Remove script and style elements
        for script in element.css("script, style, noscript"):
            script.decompose()
        
        text = element.text(strip=True, separator=" ")
        return text[:2000] if len(text) > 2000 else text
    
    def _extract_links(self, element, base_url: str) -> List[Dict[str, str]]:
        """Extract links from element"""
        links = []
        for a in element.css("a[href]"):
            href = a.attributes.get("href", "")
            text = a.text(strip=True)
            
            if href and not href.startswith(("#", "javascript:", "mailto:", "tel:")):
                absolute_url = urljoin(base_url, href)
                links.append({
                    "text": text or href,
                    "href": absolute_url
                })
        
        return links[:50]  # Limit to 50 links per section
    
    def _extract_images(self, element, base_url: str) -> List[Dict[str, str]]:
        """Extract images from element"""
        images = []
        for img in element.css("img"):
            src = img.attributes.get("src", "") or img.attributes.get("data-src", "")
            alt = img.attributes.get("alt", "")
            
            if src:
                absolute_url = urljoin(base_url, src)
                images.append({
                    "src": absolute_url,
                    "alt": alt
                })
        
        return images[:20]  # Limit to 20 images per section
    
    def _extract_lists(self, element) -> List[List[str]]:
        """Extract lists from element"""
        lists = []
        for ul in element.css("ul, ol"):
            items = []
            for li in ul.css("li"):
                text = li.text(strip=True)
                if text:
                    items.append(text)
            if items:
                lists.append(items)
        
        return lists[:10]  # Limit to 10 lists per section
    
    def _extract_tables(self, element) -> List[Dict[str, Any]]:
        """Extract tables from element"""
        tables = []
        for table in element.css("table"):
            rows = []
            for tr in table.css("tr"):
                cells = []
                for td in tr.css("td, th"):
                    cells.append(td.text(strip=True))
                if cells:
                    rows.append(cells)
            
            if rows:
                tables.append({"rows": rows})
        
        return tables[:5]  # Limit to 5 tables per section
    
    def _generate_label(self, headings: List[str], text: str, section_type: str) -> str:
        """Generate a label for the section"""
        
        if headings:
            return headings[0]
        
        # Use first 5-7 words of text
        if text:
            words = text.split()[:7]
            label = " ".join(words)
            if len(words) == 7:
                label += "..."
            return label
        
        # Fallback to type
        return section_type.capitalize()
