from typing import Dict, Any


class ContentAnalyzer:
    """Analyzes scraped content to determine if JS rendering is needed"""
    
    def needs_js_rendering(self, result: Dict[str, Any]) -> bool:
        """
        Determine if JS rendering is needed based on static scrape results
        
        Heuristics:
        - Very few sections found
        - Minimal text content
        - Missing title
        - High proportion of empty sections
        """
        
        sections = result.get("sections", [])
        meta = result.get("meta", {})
        
        # No sections found
        if not sections:
            return True
        
        # Very few sections (< 2)
        if len(sections) < 2:
            # Check if the single section has meaningful content
            if sections:
                text = sections[0]["content"].get("text", "")
                if len(text) < 100:
                    return True
        
        # Calculate total text content
        total_text_length = sum(
            len(section["content"].get("text", ""))
            for section in sections
        )
        
        # Very little text content (< 200 chars total)
        if total_text_length < 200:
            return True
        
        # Missing title could indicate JS-rendered page
        if not meta.get("title"):
            return True
        
        # Check for common JS framework indicators
        # (This is a simple heuristic - in practice, we might check for specific patterns)
        
        return False
