# Design Notes

## Static vs JS Fallback

### Strategy
The system uses a two-tier approach with intelligent fallback:

1. **Primary: Static Scraping**
   - First attempt uses `httpx` to fetch raw HTML
   - Parses with `selectolax` (faster than BeautifulSoup)
   - Extracts metadata and sections from static HTML

2. **Fallback: JS Rendering**
   - Triggered when static scraping returns insufficient content
   - Uses Playwright to render JavaScript

### Heuristics for JS Fallback

The `ContentAnalyzer` determines if JS rendering is needed based on:

- **No sections found** → JS needed
- **Fewer than 2 sections AND minimal text** → JS needed
- **Total text content < 200 characters** → JS needed
- **Missing page title** → JS needed

This approach optimizes for speed (static first) while ensuring JS-heavy sites are handled correctly.

## Wait Strategy for JS

When using Playwright for JavaScript rendering, the following strategies are employed:

- [x] Network idle
- [x] Fixed sleep
- [x] Wait for selectors

### Details

1. **Network Idle**: Primary wait strategy using Playwright's `wait_until="networkidle"` to ensure all initial network requests complete
2. **Fixed Sleep**: 2-second wait after page load to allow for deferred JavaScript execution
3. **Conditional Selector Waits**: 1-2 second timeouts when looking for specific interactive elements (tabs, load more buttons)

This layered approach balances reliability with performance, ensuring content is fully loaded without excessive waiting.

## Click & Scroll Strategy

### Click Flows Implemented

1. **Tab Clicks**
   - Searches for elements with `[role='tab']`, `.tab`, `[data-tab]`, `button[aria-selected]`
   - Clicks up to 3 tabs to reveal hidden content
   - Waits 1 second between clicks for content to render

2. **Load More Buttons**
   - Detects "Load More", "Show More", "See More" buttons
   - Clicks up to 3 times per scrape session
   - Waits 2 seconds after each click for content loading

3. **Overlay Dismissal**
   - Automatically dismisses cookie banners and modals
   - Looks for common patterns: "Accept", "Close", "Dismiss"
   - Executes before main interactions

### Scroll / Pagination Approach

1. **Infinite Scroll**
   - Scrolls to bottom of page using `window.scrollTo(0, document.body.scrollHeight)`
   - Checks if new content loaded by comparing scroll heights
   - Performs up to 3 scroll operations
   - 2-second wait between scrolls for content to load
   - Stops if no new content appears

2. **Pagination Links**
   - Searches for "Next", "next page", `[rel='next']` links
   - Clicks and navigates up to 3 pages
   - Waits for `networkidle` after each navigation
   - Tracks visited URLs to avoid duplicates

### Stop Conditions

- **Max depth**: 3 pages/scrolls (configurable via `max_scrolls` and `max_pages`)
- **Timeout**: 30-second timeout for page loads
- **No new content**: Stops if scroll doesn't load new content
- **No pagination links**: Stops if next link not found

## Section Grouping & Labels

### How Sections are Grouped

The scraper uses a semantic HTML-first approach:

1. **Semantic Elements**: Primary grouping by `<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<aside>`, `<footer>`
2. **Fallback to Divs**: If no semantic sections found, falls back to body content
3. **Heading-Based**: Future enhancement could group by h1-h3 boundaries

Each section is independently parsed for:
- Headings (h1-h6)
- Text content (with script/style removed)
- Links (converted to absolute URLs)
- Images (with alt text)
- Lists (ul/ol → array of arrays)
- Tables (converted to row arrays)

### Section Type Derivation

Section types are determined by:

1. **Tag Name Priority**:
   - `<header>` → "hero"
   - `<nav>` → "nav"
   - `<footer>` → "footer"

2. **Class/ID Pattern Matching**:
   - "hero", "banner", "jumbotron" → "hero"
   - "pricing", "price", "plan" → "pricing"
   - "faq", "question" → "faq"
   - "grid", "gallery" → "grid"
   - "list", "items" → "list"

3. **Fallback**: "section" for `<section>`/`<article>`, "unknown" otherwise

### Label Generation

Labels are derived using this priority:

1. **First Heading**: Use the first h1-h6 text if available
2. **Text Snippet**: Use first 5-7 words of section text
3. **Type Fallback**: Capitalize the section type (e.g., "Hero", "Section")

This ensures every section has a human-readable identifier.

## Noise Filtering & Truncation

### Noise Filtering

The scraper filters common noise elements:

1. **Script and Style Tags**: Removed during text extraction to avoid code in content
2. **Cookie Banners**: Auto-dismissed via common selectors:
   - "Accept All", "I Agree", "OK", "Close"
   - `.cookie-accept`, `#accept-cookies`
3. **Modals and Overlays**: Dismissed using `[aria-label='Close']` and similar
4. **Navigation Fragments**: Filtered from links (`#`, `javascript:`, `mailto:`, `tel:`)

### Truncation Strategy

#### Text Content
- Limited to 2000 characters per section
- Prevents token overflow for very long content
- Full content available in `rawHtml` if needed

#### Links and Images
- Links: Max 50 per section
- Images: Max 20 per section
- Lists: Max 10 per section
- Tables: Max 5 per section

#### Raw HTML
- Truncated at 5000 characters
- `truncated` boolean set to `true` when truncation occurs
- Ensures JSON responses remain manageable
- Preserves enough HTML for debugging/analysis

### Rationale

These limits balance completeness with practicality:
- Prevents enormous JSON responses
- Focuses on representative content samples
- Maintains fast response times
- Allows for reasonable token usage in downstream processing

## Performance Considerations

- **Static scraping**: ~1-3 seconds
- **JS rendering**: ~5-30 seconds depending on site complexity
- **Timeout protection**: All operations have timeouts to prevent hanging
- **Parallel potential**: Could parallelize section parsing in future versions

## Error Handling

Errors are captured at multiple phases:
- **fetch**: HTTP/network errors
- **render**: Playwright/JS errors
- **parse**: HTML parsing errors

Partial results are returned when possible, with errors logged in the `errors` array.
