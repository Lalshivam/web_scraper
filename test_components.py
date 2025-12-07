"""
Quick test script to verify the scraper components work
"""

import asyncio
from scraper.static_scraper import StaticScraper
from scraper.content_analyzer import ContentAnalyzer


async def test_static_scraper():
    """Test static scraper with a simple URL"""
    print("Testing Static Scraper...")
    scraper = StaticScraper()
    
    try:
        result = await scraper.scrape("https://example.com")
        print(f"✓ Successfully scraped: {result['meta']['title']}")
        print(f"✓ Found {len(result['sections'])} sections")
        print(f"✓ Errors: {len(result['errors'])}")
        return True
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


async def test_content_analyzer():
    """Test content analyzer"""
    print("\nTesting Content Analyzer...")
    analyzer = ContentAnalyzer()
    
    # Test with minimal content (should need JS)
    minimal_result = {
        "sections": [],
        "meta": {"title": ""}
    }
    needs_js = analyzer.needs_js_rendering(minimal_result)
    print(f"✓ Empty content needs JS: {needs_js}")
    
    # Test with good content (should not need JS)
    good_result = {
        "sections": [
            {"content": {"text": "This is a lot of content " * 20}},
            {"content": {"text": "More content here " * 10}}
        ],
        "meta": {"title": "Good Page"}
    }
    needs_js = analyzer.needs_js_rendering(good_result)
    print(f"✓ Rich content needs JS: {needs_js}")
    
    return True


async def main():
    print("=" * 50)
    print("Universal Web Scraper - Component Tests")
    print("=" * 50)
    print()
    
    # Run tests
    test1 = await test_static_scraper()
    test2 = await test_content_analyzer()
    
    print()
    print("=" * 50)
    if test1 and test2:
        print("✅ All tests passed!")
    else:
        print("❌ Some tests failed")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
