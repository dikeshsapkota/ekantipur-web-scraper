# eKantipur Web Scraper

A Python web scraper built with **Playwright** to extract structured content from the eKantipur website.

The scraper collects the latest entertainment news articles and the Cartoon of the Day, then stores the extracted information in a structured JSON file.

## Features

- Scrapes the top 5 entertainment news articles
- Extracts article title
- Extracts article image URL
- Extracts category
- Extracts author
- Extracts Cartoon of the Day
- Extracts cartoon title, author, and image URL
- Supports dynamically rendered content using Playwright
- Handles lazy-loaded images
- Saves extracted data as structured JSON
- Includes basic error and timeout handling

## Tech Stack

- Python
- Playwright
- Chromium
- uv
- JSON

## Project Structure

```text
ekantipur-web-scraper/
├── scraper.py
├── output.json
├── notes.md
├── pyproject.toml
├── uv.lock
├── .python-version
├── .gitignore
└── README.md
```

## Extracted Data

The generated `output.json` follows this structure:

```json
{
  "entertainment_news": [
    {
      "title": "Article title",
      "image_url": "Article image URL",
      "category": "मनोरञ्जन",
      "author": "Article author"
    }
  ],
  "cartoon_of_the_day": {
    "title": "गजब छ बा!",
    "image_url": "Cartoon image URL",
    "author": "अविन"
  }
}
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/dikeshsapkota/ekantipur-web-scraper.git
cd ekantipur-web-scraper
```

### 2. Install dependencies

Using `uv`:

```bash
uv sync
```

### 3. Install the Playwright browser

```bash
uv run playwright install chromium
```

> Playwright browser support may vary depending on the macOS version. Use a Playwright-supported browser/runtime configuration for your operating system.

## Usage

Run the scraper with:

```bash
uv run python scraper.py
```

The scraper will:

1. Open the eKantipur Entertainment section.
2. Extract the top 5 entertainment articles.
3. Open the Editorial Cartoon section.
4. Extract the latest cartoon information.
5. Save the results to `output.json`.

Example terminal output:

```text
Opening entertainment page...
Found 30 entertainment article cards
[1] ...
[2] ...
[3] ...
[4] ...
[5] ...

Opening cartoon page...
Cartoon items found: 30
Cartoon title: गजब छ बा!
Cartoon author: अविन
Cartoon image: ...

Saved results to output.json
```

## Output

All extracted data is written to:

```text
output.json
```

The JSON is stored using UTF-8 so Nepali/Devanagari content can be preserved correctly.

To inspect the output:

```bash
uv run python -m json.tool output.json
```

## Implementation Notes

The scraper uses Playwright rather than relying only on static HTTP requests because parts of the target website are dynamically rendered.

It also checks both standard and lazy-loaded image attributes when extracting image URLs.

Additional implementation details and observations are available in `notes.md`.

## Disclaimer

This project was created as a technical web-scraping exercise. The scraper accesses publicly available webpage content and may require updates if the target website changes its HTML structure or CSS selectors.

## Author

**Dikesh Sapkota**

GitHub: `dikeshsapkota`
