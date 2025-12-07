# System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER / CLIENT                            │
└────────────┬─────────────────────────────────────┬──────────────┘
             │                                     │
             │ HTTP Request                        │ Browser
             │                                     │
┌────────────▼─────────────────────────────────────▼──────────────┐
│                      FastAPI Server (main.py)                    │
│                    http://localhost:8000                         │
├──────────────────────────────────────────────────────────────────┤
│  GET  /          → Serve Frontend (index.html)                   │
│  GET  /healthz   → Health Check {"status": "ok"}                 │
│  POST /scrape    → Orchestrate Scraping Pipeline                 │
└────────────┬─────────────────────────────────────────────────────┘
             │
             │ Route to Scraping Pipeline
             │
┌────────────▼─────────────────────────────────────────────────────┐
│                     SCRAPING PIPELINE                             │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  Step 1: STATIC SCRAPER (static_scraper.py)                      │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  • httpx HTTP request                                    │    │
│  │  • selectolax HTML parsing                               │    │
│  │  • Extract metadata (title, description, etc.)           │    │
│  │  • Extract sections (semantic HTML)                      │    │
│  │  • Extract content (headings, text, links, images)       │    │
│  │  • ~2 seconds for most sites                             │    │
│  └─────────────────────────────────────────────────────────┘    │
│                         │                                         │
│                         ▼                                         │
│  Step 2: CONTENT ANALYZER (content_analyzer.py)                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  • Check section count                                   │    │
│  │  • Check text content length                             │    │
│  │  • Check for page title                                  │    │
│  │  • Decision: Is JS rendering needed?                     │    │
│  └─────────────────────────────────────────────────────────┘    │
│                         │                                         │
│           ┌─────────────┴─────────────┐                          │
│           │                           │                          │
│      SUFFICIENT                  INSUFFICIENT                    │
│           │                           │                          │
│           │                           ▼                          │
│           │        Step 3: JS SCRAPER (js_scraper.py)            │
│           │        ┌───────────────────────────────────────┐    │
│           │        │  • Playwright browser automation      │    │
│           │        │  • Navigate with network idle wait    │    │
│           │        │  • Dismiss overlays (cookies/modals)  │    │
│           │        │  • Click tabs (up to 3)               │    │
│           │        │  • Click "Load More" (up to 3)        │    │
│           │        │  • Infinite scroll (up to 3)          │    │
│           │        │  • Pagination (up to 3 pages)         │    │
│           │        │  • Extract HTML → reuse static parser │    │
│           │        │  • ~15-30 seconds                     │    │
│           │        └───────────────────────────────────────┘    │
│           │                           │                          │
│           └─────────────┬─────────────┘                          │
│                         │                                         │
│                         ▼                                         │
│  Step 4: BUILD RESPONSE                                          │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  • result.url                                            │    │
│  │  • result.scrapedAt                                      │    │
│  │  • result.meta (+ strategy: static/js)                   │    │
│  │  • result.sections[]                                     │    │
│  │  • result.interactions (clicks, scrolls, pages)          │    │
│  │  • result.errors[]                                       │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                   │
└────────────┬──────────────────────────────────────────────────────┘
             │
             │ JSON Response
             │
┌────────────▼─────────────────────────────────────────────────────┐
│                       FRONTEND (index.html)                       │
├──────────────────────────────────────────────────────────────────┤
│  • Beautiful gradient UI                                          │
│  • URL input and scrape button                                   │
│  • Loading spinner with status                                   │
│  • Stats cards (sections, clicks, scrolls, pages)                │
│  • Metadata display                                              │
│  • Expandable section accordion                                  │
│  • JSON viewer for each section                                  │
│  • Download JSON button                                          │
└──────────────────────────────────────────────────────────────────┘
```

## Data Flow

```
┌──────┐    HTTP GET     ┌──────────┐    Parse HTML    ┌──────────┐
│ URL  │ ──────────────> │  httpx   │ ───────────────> │selectolax│
└──────┘                 └──────────┘                  └──────────┘
                                                              │
                                                              ▼
┌──────────────────────────────────────────────────────────────────┐
│                         HTML Parser                               │
├──────────────────────────────────────────────────────────────────┤
│  Metadata         │  Sections              │  Content            │
│  ─────────        │  ─────────             │  ────────           │
│  • title          │  • header → hero       │  • headings[]       │
│  • description    │  • nav → nav           │  • text             │
│  • language       │  • section → section   │  • links[]          │
│  • canonical      │  • footer → footer     │  • images[]         │
│                   │  • patterns → type     │  • lists[]          │
│                   │                        │  • tables[]         │
└───────────────────┴────────────────────────┴─────────────────────┘
                                │
                                ▼
                       ┌────────────────┐
                       │Content Analyzer│
                       └────────┬───────┘
                                │
                    ┌───────────┴───────────┐
                    │                       │
              GOOD CONTENT            POOR CONTENT
                    │                       │
                    ▼                       ▼
            Return Static          Launch Playwright
                                          │
                                          ▼
                    ┌─────────────────────────────────┐
                    │    Browser Automation           │
                    ├─────────────────────────────────┤
                    │  1. Navigate to URL             │
                    │  2. Wait for network idle       │
                    │  3. Dismiss overlays            │
                    │  4. Click interactions          │
                    │  5. Scroll/paginate             │
                    │  6. Extract final HTML          │
                    │  7. Re-parse with static parser │
                    └─────────────────────────────────┘
                                          │
                    ┌─────────────────────┘
                    │
                    ▼
            ┌───────────────┐
            │ JSON Response │
            └───────────────┘
```

## Component Responsibilities

```
┌─────────────────────┐
│   main.py           │  → Entry point, routing, orchestration
└─────────────────────┘

┌─────────────────────┐
│ static_scraper.py   │  → HTTP fetch, HTML parsing, section extraction
└─────────────────────┘

┌─────────────────────┐
│ content_analyzer.py │  → Heuristic analysis, JS fallback decision
└─────────────────────┘

┌─────────────────────┐
│ js_scraper.py       │  → Browser automation, interactions, pagination
└─────────────────────┘

┌─────────────────────┐
│ index.html          │  → User interface, display, download
└─────────────────────┘
```

## Interaction Flow (JS Rendering)

```
Page Load
    │
    ▼
Wait for Network Idle
    │
    ▼
Fixed 2s Delay
    │
    ▼
Dismiss Overlays
    │
    ├─> Click "Accept Cookies"
    └─> Close Modals
    │
    ▼
Handle Tabs
    │
    ├─> Find [role="tab"]
    ├─> Click up to 3 tabs
    └─> Wait 1s between clicks
    │
    ▼
Handle Load More
    │
    ├─> Find "Load More" buttons
    ├─> Click up to 3 times
    └─> Wait 2s after each click
    │
    ▼
┌───┴────┐
│ Scroll?│
└───┬────┘
    │
    ├─> Yes: Infinite Scroll
    │   ├─> Scroll to bottom
    │   ├─> Wait for content
    │   ├─> Compare heights
    │   └─> Repeat up to 3 times
    │
    └─> No: Pagination
        ├─> Find "Next" link
        ├─> Click and navigate
        ├─> Wait for network idle
        └─> Repeat up to 3 pages
    │
    ▼
Extract Final HTML
    │
    ▼
Parse with Static Parser
    │
    ▼
Return Results
```

## Error Handling Flow

```
┌─────────────┐
│ Try Scrape  │
└──────┬──────┘
       │
       ├─> Success → Return Result
       │
       └─> Error
           │
           ├─> HTTP Error (fetch phase)
           │   └─> Add to errors[], raise
           │
           ├─> Timeout (render phase)
           │   └─> Add to errors[], raise
           │
           └─> Parse Error (parse phase)
               └─> Add to errors[], raise
       │
       ▼
┌──────────────────┐
│ Catch in main.py │
└──────┬───────────┘
       │
       └─> Return Partial Data + Errors
```

## Performance Characteristics

```
Static Scraping:     ████░░░░░░░░░░░░░░░░   ~2 seconds
                     Fast but may miss JS content

JS Rendering:        ████████████████████   ~20 seconds
                     Slow but complete content

With Interactions:   ██████████████████████ ~30 seconds
                     Full depth exploration
```

## Security & Rate Limiting

```
┌─────────────┐
│ Input URL   │
└──────┬──────┘
       │
       ├─> Validate http(s):// only
       ├─> Reject file://, ftp://, etc.
       └─> Set 30s timeout
       │
       ▼
┌──────────────┐
│ Fetch/Render │
└──────┬───────┘
       │
       ├─> User-Agent: Browser-like
       ├─> Follow redirects: Yes
       └─> Max interactions: Limited
       │
       ▼
┌────────────────┐
│ Return Results │
└────────────────┘
```

---

**This architecture ensures:**
- ⚡ Speed when possible (static first)
- 🎯 Completeness when needed (JS fallback)
- 🛡️ Robustness (error handling, timeouts)
- 📊 Transparency (interactions tracked, strategy reported)
- 🎨 Usability (beautiful frontend, clear API)
