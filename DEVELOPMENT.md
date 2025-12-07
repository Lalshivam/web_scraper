# Development Guide

## Project Overview

This is a universal web scraper built for the assignment specifications. It handles both static and JavaScript-rendered websites with intelligent fallback strategies.

## Architecture

### Request Flow

```
User/API Request
    ↓
FastAPI (/scrape endpoint)
    ↓
Static Scraper (httpx + selectolax)
    ↓
Content Analyzer (check if sufficient)
    ↓
[If insufficient] → JS Scraper (Playwright)
    ↓
Return JSON Response
```

### Key Components

#### 1. main.py
- FastAPI application setup
- Route handlers for `/healthz` and `/scrape`
- Frontend template serving
- Error handling and response formatting

#### 2. scraper/static_scraper.py
- HTTP requests with httpx
- HTML parsing with selectolax (faster than BeautifulSoup)
- Metadata extraction (title, description, language, canonical)
- Section identification using semantic HTML
- Content extraction (headings, text, links, images, lists, tables)

#### 3. scraper/js_scraper.py
- Playwright browser automation
- Network idle waiting strategy
- Overlay dismissal (cookie banners, modals)
- Tab interaction handling
- "Load More" button clicking
- Infinite scroll implementation
- Pagination navigation
- Content extraction after JS rendering

#### 4. scraper/content_analyzer.py
- Heuristic-based analysis
- Determines if static content is sufficient
- Triggers JS fallback when needed

#### 5. templates/index.html
- Single-page web UI
- URL input and scraping trigger
- Results display with expandable sections
- JSON download functionality

## Code Organization

### Response Schema

All scrape responses follow this structure:

```json
{
  "result": {
    "url": "string",
    "scrapedAt": "ISO8601 datetime",
    "meta": {
      "title": "string",
      "description": "string",
      "language": "string",
      "canonical": "string | null",
      "strategy": "static | js"
    },
    "sections": [
      {
        "id": "string",
        "type": "hero | section | nav | footer | ...",
        "label": "string",
        "sourceUrl": "string",
        "content": {
          "headings": ["string"],
          "text": "string",
          "links": [{"text": "string", "href": "string"}],
          "images": [{"src": "string", "alt": "string"}],
          "lists": [["string"]],
          "tables": [{"rows": [["string"]]}]
        },
        "rawHtml": "string",
        "truncated": boolean
      }
    ],
    "interactions": {
      "clicks": ["string"],
      "scrolls": number,
      "pages": ["string"]
    },
    "errors": [
      {"message": "string", "phase": "string"}
    ]
  }
}
```

## Development Setup

### Prerequisites

- Python 3.10+
- pip
- Virtual environment support

### Installation

```bash
# Create virtual environment
python -m venv venv

# Activate
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Install Playwright
playwright install chromium
```

### Running Locally

```bash
# Start server
python main.py

# Or use uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Testing

```bash
# Test components
python test_components.py

# Test health endpoint
curl http://localhost:8000/healthz

# Test scrape endpoint
curl -X POST http://localhost:8000/scrape \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

## Key Design Decisions

### 1. Why selectolax over BeautifulSoup?
- **Performance**: 5-10x faster parsing
- **Memory efficiency**: Lower memory footprint
- **CSS selectors**: Native support for modern selectors
- **Trade-off**: Slightly less forgiving with malformed HTML

### 2. Why Playwright over Selenium?
- **Modern API**: Async/await support
- **Better waits**: Network idle detection
- **Cross-browser**: Consistent behavior
- **Developer experience**: Better error messages

### 3. Static-first approach
- **Speed**: Most sites work with static scraping
- **Resources**: Avoid browser overhead when possible
- **Reliability**: Fewer moving parts for simple sites
- **Fallback**: JS rendering when needed

### 4. Section-aware extraction
- **Structure**: Preserves page organization
- **Semantics**: Uses HTML5 landmarks
- **Flexibility**: Falls back to heuristics
- **Utility**: Easier to navigate results

## Extension Points

### Adding New Section Types

Edit `static_scraper.py`, `_determine_section_type()`:

```python
if any(word in combined for word in ["testimonial", "review"]):
    return "testimonial"
```

### Custom Wait Strategies

Edit `js_scraper.py`, modify timeout values:

```python
self.timeout = 45000  # 45 seconds
self.wait_after_load = 3000  # 3 seconds
```

### Additional Interactions

Add new interaction handlers in `js_scraper.py`:

```python
async def _handle_custom_interaction(self, page, interactions):
    # Your custom logic here
    pass
```

## Performance Tuning

### Timeout Configuration
- `static_scraper.py`: `timeout = 30.0` (seconds)
- `js_scraper.py`: `timeout = 30000` (milliseconds)

### Content Limits
- Text per section: 2000 chars
- Links per section: 50
- Images per section: 20
- Lists per section: 10
- Tables per section: 5
- Raw HTML: 5000 chars

### Interaction Limits
- Tab clicks: 3 max
- Load more clicks: 3 max
- Infinite scrolls: 3 max
- Pagination pages: 3 max

## Troubleshooting

### Common Issues

#### 1. Playwright Installation
```bash
# Reinstall Playwright browsers
playwright install --force chromium
```

#### 2. Import Errors
```bash
# Ensure virtual environment is activated
which python  # Should point to venv
pip list  # Verify packages installed
```

#### 3. Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000  # Mac/Linux
netstat -ano | findstr :8000  # Windows

# Kill process or use different port
```

#### 4. Timeout Errors
- Increase timeout values
- Check network connection
- Verify target site is accessible

## Future Enhancements

### Potential Improvements

1. **Caching**: Redis/SQLite for scrape results
2. **Rate Limiting**: Respect robots.txt and implement delays
3. **Parallel Scraping**: Multiple URLs simultaneously
4. **Webhooks**: Async scraping with callbacks
5. **Authentication**: Handle login-protected pages
6. **Proxy Support**: Rotate IPs for large-scale scraping
7. **Export Formats**: CSV, Excel, Markdown
8. **Scheduled Scraping**: Cron-like recurring scrapes
9. **Diff Detection**: Track changes over time
10. **Screenshot Capture**: Visual verification

### Code Quality

- Add type hints throughout
- Implement comprehensive unit tests
- Add integration tests
- Set up CI/CD pipeline
- Add code coverage reporting
- Implement logging levels
- Add performance monitoring

## License

Educational/evaluation purposes.

## Contributing

This is an assignment submission. Not open for contributions.
