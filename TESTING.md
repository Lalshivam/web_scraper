# Quick Test Guide

## Starting the Server

### Option 1: Using run.sh (Linux/Mac/Git Bash)
```bash
chmod +x run.sh
./run.sh
```

### Option 2: Using run.bat (Windows)
```cmd
run.bat
```

### Option 3: Manual (Any platform)
```bash
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
playwright install chromium
python main.py
```

## Testing the API

### 1. Health Check
```bash
curl http://localhost:8000/healthz
```

Expected response:
```json
{"status": "ok"}
```

### 2. Scrape Example.com (Static)
```bash
curl -X POST http://localhost:8000/scrape \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

### 3. Scrape Wikipedia (Static, Rich Content)
```bash
curl -X POST http://localhost:8000/scrape \
  -H "Content-Type: application/json" \
  -d '{"url": "https://en.wikipedia.org/wiki/Artificial_intelligence"}' \
  | python -m json.tool > wikipedia_result.json
```

### 4. Scrape Hacker News (Pagination)
```bash
curl -X POST http://localhost:8000/scrape \
  -H "Content-Type: application/json" \
  -d '{"url": "https://news.ycombinator.com/"}' \
  | python -m json.tool > hackernews_result.json
```

### 5. Scrape Vercel (JS-Heavy)
```bash
curl -X POST http://localhost:8000/scrape \
  -H "Content-Type: application/json" \
  -d '{"url": "https://vercel.com/"}' \
  | python -m json.tool > vercel_result.json
```

## Testing with PowerShell (Windows)

### Health Check
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/healthz" -Method Get
```

### Scrape URL
```powershell
$body = @{
    url = "https://example.com"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/scrape" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

## Testing with Python

```python
import requests
import json

# Health check
response = requests.get("http://localhost:8000/healthz")
print(response.json())

# Scrape
response = requests.post(
    "http://localhost:8000/scrape",
    json={"url": "https://example.com"}
)
result = response.json()

# Pretty print
print(json.dumps(result, indent=2))

# Save to file
with open("result.json", "w") as f:
    json.dump(result, f, indent=2)
```

## Web UI Testing

1. Open browser: http://localhost:8000
2. Enter URL in the input box
3. Click "Scrape"
4. Wait for results
5. Expand sections to view content
6. Click "Download JSON" to save results

## Test URLs

### Static Content
- https://example.com
- https://en.wikipedia.org/wiki/Python_(programming_language)
- https://developer.mozilla.org/en-US/docs/Web/JavaScript

### JS-Rendered Content
- https://vercel.com/
- https://nextjs.org/docs
- https://react.dev/

### Pagination
- https://news.ycombinator.com/
- https://dev.to/t/javascript

### Infinite Scroll (may vary)
- https://unsplash.com/s/photos/nature
- https://infinite-scroll.com/demo/full-page/

## Expected Response Times

- **Static scraping**: 1-5 seconds
- **JS rendering**: 10-30 seconds
- **With interactions**: 15-45 seconds

## Validating Results

### Check Required Fields
```python
result = response.json()["result"]

# Meta
assert "title" in result["meta"]
assert "description" in result["meta"]
assert "language" in result["meta"]
assert "canonical" in result["meta"]

# Sections
assert len(result["sections"]) > 0
for section in result["sections"]:
    assert "id" in section
    assert "type" in section
    assert "label" in section
    assert "content" in section
    assert "rawHtml" in section
    assert "truncated" in section

# Interactions
assert "clicks" in result["interactions"]
assert "scrolls" in result["interactions"]
assert "pages" in result["interactions"]

# Errors
assert "errors" in result
```

## Troubleshooting

### Server won't start
- Check if port 8000 is in use: `netstat -ano | findstr :8000`
- Try different port in main.py

### Playwright errors
- Run: `playwright install chromium`
- Check system dependencies

### Timeout errors
- Increase timeout in scraper files
- Check internet connection
- Try simpler URL first

### Import errors
- Verify virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

## Performance Testing

### Measure Response Time
```bash
time curl -X POST http://localhost:8000/scrape \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}' \
  -o /dev/null -s
```

### Check Memory Usage
```bash
# While server is running
ps aux | grep python
# or on Windows
tasklist | findstr python
```

## Automated Testing

### Run Component Tests
```bash
python test_components.py
```

### Sequential Testing
```bash
# Test multiple URLs
for url in "https://example.com" "https://wikipedia.org" "https://github.com"; do
  echo "Testing: $url"
  curl -X POST http://localhost:8000/scrape \
    -H "Content-Type: application/json" \
    -d "{\"url\": \"$url\"}" \
    -s | python -m json.tool > "result_$(echo $url | md5sum | cut -d' ' -f1).json"
done
```

## Success Criteria

✅ Server starts on port 8000
✅ /healthz returns {"status": "ok"}
✅ /scrape accepts POST with URL
✅ Response contains all required fields
✅ Static scraping works (fast)
✅ JS rendering works (slower, more complete)
✅ Interactions recorded (clicks, scrolls, pages)
✅ Frontend loads and displays results
✅ JSON download works

## Common Test Scenarios

### 1. Static Page (Fast)
URL: https://example.com
Expected: ~2 seconds, static strategy, 1-2 sections

### 2. Rich Content (Static)
URL: https://en.wikipedia.org/wiki/Web_scraping
Expected: ~3 seconds, static strategy, 5-10 sections

### 3. JS-Heavy (Fallback)
URL: https://vercel.com/
Expected: ~15 seconds, js strategy, 3-8 sections, interactions recorded

### 4. Pagination (Depth 3)
URL: https://news.ycombinator.com/
Expected: ~20 seconds, 3 pages visited, pagination clicks recorded

## Monitoring Logs

The server outputs logs to console. Watch for:
- `INFO: Starting scrape for URL: ...`
- `INFO: Static scraping successful` (or JS fallback message)
- `INFO: Found X tabs/buttons`
- `INFO: Scrolled X times`

## Next Steps After Testing

1. Review design_notes.md for implementation details
2. Check capabilities.json for feature checklist
3. Read DEVELOPMENT.md for extending the scraper
4. Review README.md for full documentation
