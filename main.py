from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from pydantic import BaseModel, HttpUrl
from datetime import datetime, timezone
import logging

from scraper.static_scraper import StaticScraper
from scraper.js_scraper import JSScraper
from scraper.content_analyzer import ContentAnalyzer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Universal Web Scraper")

# Templates
templates = Jinja2Templates(directory="templates")


class ScrapeRequest(BaseModel):
    url: HttpUrl


class HealthResponse(BaseModel):
    status: str


@app.get("/healthz", response_model=HealthResponse)
async def healthz():
    """Health check endpoint"""
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Serve the frontend"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/scrape")
async def scrape(request: ScrapeRequest):
    """
    Scrape a URL and return structured JSON data
    """
    url = str(request.url)
    
    # Validate URL scheme
    if not url.startswith(("http://", "https://")):
        raise HTTPException(
            status_code=400,
            detail="Only http(s) URLs are supported"
        )
    
    logger.info(f"Starting scrape for URL: {url}")
    
    errors = []
    result = None
    
    try:
        # Try static scraping first
        static_scraper = StaticScraper()
        static_result = await static_scraper.scrape(url)
        
        # Analyze if content is sufficient
        analyzer = ContentAnalyzer()
        needs_js = analyzer.needs_js_rendering(static_result)
        
        if needs_js:
            logger.info("Static content insufficient, falling back to JS rendering")
            # Fall back to JS rendering
            js_scraper = JSScraper()
            result = await js_scraper.scrape(url)
            result["meta"]["strategy"] = "js"
        else:
            logger.info("Static scraping successful")
            result = static_result
            result["meta"]["strategy"] = "static"
            
    except Exception as e:
        logger.error(f"Error during scraping: {str(e)}")
        errors.append({
            "message": str(e),
            "phase": "scrape"
        })
        
        # Return partial data if available
        if result is None:
            result = {
                "url": url,
                "scrapedAt": datetime.now(timezone.utc).isoformat(),
                "meta": {
                    "title": "",
                    "description": "",
                    "language": "en",
                    "canonical": None
                },
                "sections": [],
                "interactions": {
                    "clicks": [],
                    "scrolls": 0,
                    "pages": [url]
                }
            }
    
    # Add errors to result
    if errors:
        result["errors"] = errors
    elif "errors" not in result:
        result["errors"] = []
    
    return {"result": result}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
