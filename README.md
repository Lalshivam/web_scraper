# Universal Web Scraper

A powerful web scraper that handles both static and JavaScript-rendered content with support for interactions, pagination, and infinite scroll.

## Features

- ✅ Static HTML scraping with httpx and selectolax
- ✅ JavaScript rendering with Playwright
- ✅ Automatic fallback from static to JS rendering
- ✅ Tab clicking and "Load More" button handling
- ✅ Infinite scroll support
- ✅ Pagination navigation (depth ≥ 3)
- ✅ Section-aware content extraction
- ✅ Noise filtering (cookie banners, modals)
- ✅ Clean JSON output with metadata
- ✅ Modern web UI with JSON viewer

## Setup and Installation

### Prerequisites

- Python 3.10 or higher
- Bash shell (Git Bash on Windows, or WSL)

### Quick Start

1. Clone or download this repository
2. Make the run script executable and run it:

```bash
chmod +x run.sh
./run.sh
```

This will:
- Create a virtual environment
- Install all dependencies
- Install Playwright browsers
- Start the server on http://localhost:8000

### Manual Setup (Alternative)

If you prefer to set up manually:

```bash
# Create virtual environment
python -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate

# Activate (Windows - Git Bash)
source venv/Scripts/activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Run the server
python main.py
```

The server will start on http://localhost:8000

## Usage

### Web Interface

1. Open http://localhost:8000 in your browser
2. Enter a URL in the input field
3. Click "Scrape" to start the scraping process
4. View the results organized by sections
5. Download the full JSON output

### API Endpoints

#### Health Check

```bash
curl http://localhost:8000/healthz
```

Response:
```json
{
  "status": "ok"
}
```

#### Scrape a URL

```bash
curl -X POST http://localhost:8000/scrape \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

## Testing URLs

The following URLs were used for testing and validation:

### 1. Wikipedia (Static Content)
**URL:** https://en.wikipedia.org/wiki/Artificial_intelligence

**Purpose:** Tests static HTML parsing with rich content including headings, sections, links, images, and tables. Good baseline for semantic HTML structure.

### 2. Vercel (JS-Heavy Marketing)
**URL:** https://vercel.com/

**Purpose:** Tests JavaScript rendering fallback, dynamic content loading, and modern SPA architecture. Includes tabs and interactive elements.

### 3. Hacker News (Pagination)
**URL:** https://news.ycombinator.com/

**Purpose:** Tests pagination navigation with "More" links. Validates depth ≥ 3 page traversal and content extraction from multiple pages.

### Additional Test URLs

- **Dev.to:** https://dev.to/t/javascript - Tests infinite scroll
- **MDN Docs:** https://developer.mozilla.org/en-US/docs/Web/JavaScript - Static technical documentation
- **Next.js Docs:** https://nextjs.org/docs - JS-rendered documentation with navigation

## Architecture

### Components

1. **FastAPI Backend** (`main.py`)
   - Handles HTTP requests
   - Coordinates scraping pipeline
   - Serves frontend

2. **Static Scraper** (`scraper/static_scraper.py`)
   - Uses httpx for HTTP requests
   - Parses HTML with selectolax
   - Extracts metadata and sections

3. **JS Scraper** (`scraper/js_scraper.py`)
   - Uses Playwright for browser automation
   - Handles clicks, scrolls, and pagination
   - Dismisses overlays and modals

4. **Content Analyzer** (`scraper/content_analyzer.py`)
   - Determines if JS rendering is needed
   - Applies heuristics to static results

5. **Frontend** (`templates/index.html`)
   - Clean, modern UI
   - Section accordion view
   - JSON download functionality

## Known Limitations

1. **Rate Limiting:** Some websites may block or rate-limit automated requests
2. **Anti-Bot Protection:** Sites with sophisticated bot detection (Cloudflare, etc.) may not work
3. **Complex SPAs:** Some heavily dynamic sites may require additional wait strategies
4. **Performance:** JS rendering takes 5-30 seconds depending on site complexity
5. **Same-Origin:** Currently designed for single-domain scraping

## Project Structure

```
universal_webScraper/
├── main.py                 # FastAPI application
├── requirements.txt        # Python dependencies
├── run.sh                 # Setup and run script
├── README.md              # This file
├── design_notes.md        # Technical design decisions
├── capabilities.json      # Feature checklist
├── scraper/
│   ├── __init__.py
│   ├── static_scraper.py  # Static HTML scraping
│   ├── js_scraper.py      # JavaScript rendering
│   └── content_analyzer.py # Content analysis
└── templates/
    └── index.html         # Web UI
```

## Environment Variables

No environment variables required for basic operation.

## Troubleshooting

### Playwright Installation Issues

If Playwright browsers fail to install:
```bash
playwright install chromium
```

### Port 8000 Already in Use

Change the port in `main.py`:
```python
uvicorn.run(app, host="0.0.0.0", port=8001)
```

### Virtual Environment Issues

On Windows with PowerShell:
```powershell
venv\Scripts\Activate.ps1
```

## License

This project is provided as-is for educational and evaluation purposes.

## Support

For issues or questions, please refer to the design_notes.md for technical details about implementation decisions.
