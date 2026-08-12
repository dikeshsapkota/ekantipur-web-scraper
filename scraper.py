import json
import re
from urllib.parse import urljoin

from playwright.sync_api import (
    sync_playwright,
    TimeoutError as PlaywrightTimeoutError,
)

HOME_URL = "https://ekantipur.com"
ENTERTAINMENT_URL = "https://ekantipur.com/entertainment"
CARTOON_URL = "https://ekantipur.com/cartoon"
OUTPUT_FILE = "output.json"


def clean_text(value):
    """Normalize whitespace and return None for empty text."""
    if not value:
        return None

    cleaned = " ".join(value.split())
    return cleaned if cleaned else None


def get_image_url(image, page_url):
    """
    Return the actual image URL.

    Some eKantipur images are lazy-loaded, so data-src is checked
    before src. Relative URLs are converted to absolute URLs.
    """
    if not image:
        return None

    image_url = (
        image.get_attribute("data-src")
        or image.get_attribute("src")
    )

    if not image_url:
        return None

    return urljoin(page_url, image_url)


def get_entertainment_category(page):
    """
    Read the Entertainment section name from the live page
    instead of hardcoding the category value.
    """
    selectors = [
        'a[href="/entertainment"]',
        'a[href="https://ekantipur.com/entertainment"]',
    ]

    for selector in selectors:
        locator = page.locator(selector)

        try:
            count = locator.count()

            for index in range(count):
                text = clean_text(locator.nth(index).inner_text())

                if text:
                    return text

        except Exception:
            continue

    return None


def scrape_entertainment(page):
    """Extract the top five entertainment articles."""

    print("Opening entertainment page...")

    page.goto(
        ENTERTAINMENT_URL,
        wait_until="domcontentloaded",
        timeout=60000,
    )

    # Wait for the article containers found during DevTools inspection.
    page.wait_for_selector(
        ".category-wrapper > div.category",
        timeout=30000,
    )

    category = get_entertainment_category(page)

    cards = page.locator(".category-wrapper > div.category")

    total_cards = cards.count()

    print(f"Found {total_cards} entertainment article cards")

    articles = []

    # Assessment requires only the top five.
    number_to_extract = min(5, total_cards)

    for index in range(number_to_extract):
        card = cards.nth(index)

        try:
            # TITLE
            title_element = card.locator(
                ".category-description h2 a"
            ).first

            title = (
                clean_text(title_element.inner_text())
                if title_element.count()
                else None
            )

            # AUTHOR
            author_element = card.locator(
                ".author-name a"
            ).first

            author = (
                clean_text(author_element.inner_text())
                if author_element.count()
                else None
            )

            # IMAGE
            image_element = card.locator(
                ".category-image img"
            ).first

            image_url = None

            if image_element.count():
                image_url = get_image_url(
                    image_element,
                    ENTERTAINMENT_URL,
                )

            article = {
                "title": title,
                "image_url": image_url,
                "category": category,
                "author": author,
            }

            articles.append(article)

            print(
                f"[{index + 1}] "
                f"{title or 'No title found'}"
            )

        except Exception as error:
            print(
                f"Error while extracting article "
                f"{index + 1}: {error}"
            )

    return articles

def scrape_cartoon(page):
    """Extract the latest cartoon from the dedicated cartoon page."""

    print("\nOpening cartoon page...")

    page.goto(
        CARTOON_URL,
        wait_until="domcontentloaded",
        timeout=60000,
    )

    page.wait_for_selector(
        ".cartoon-wrapper",
        state="attached",
        timeout=30000,
    )

    cartoon_items = page.locator(".cartoon-wrapper")

    print(f"Cartoon items found: {cartoon_items.count()}")

    if cartoon_items.count() == 0:
        return {
            "title": None,
            "image_url": None,
            "author": None,
        }

    # Latest cartoon appears first on the dedicated cartoon page.
    cartoon = cartoon_items.first

    # -------------------------
    # TITLE + AUTHOR
    # -------------------------

    description = cartoon.locator(
        ".cartoon-description > p"
    ).first

    meta_text = (
        clean_text(description.inner_text())
        if description.count()
        else None
    )

    title = None
    author = None

    if meta_text:
        # Supports:
        # "गजब छ बा! - अविन"
        # "गजब छ बा! -अविन"
        # "गजब छ बा!- अविन"
        parts = re.split(
            r"\s*[-–—]\s*",
            meta_text,
            maxsplit=1,
        )

        title = clean_text(parts[0])

        if len(parts) > 1:
            possible_author = clean_text(parts[1])

            if possible_author:
                author = possible_author

    # -------------------------
    # IMAGE
    # -------------------------

    image_element = cartoon.locator(
        ".cartoon-image img"
    ).first

    image_url = None

    if image_element.count():
        image_url = get_image_url(
            image_element,
            CARTOON_URL,
        )

    # Fallback to image link if img URL is unavailable.
    if not image_url:
        image_link = cartoon.locator(
            ".cartoon-image a"
        ).first

        if image_link.count():
            href = image_link.get_attribute("href")

            if href:
                image_url = urljoin(
                    CARTOON_URL,
                    href,
                )

    print(f"Cartoon title: {title}")
    print(f"Cartoon author: {author}")
    print(f"Cartoon image: {image_url}")

    return {
        "title": title,
        "image_url": image_url,
        "author": author,
    }

   

def save_output(data):
    """Save scraped data as UTF-8 JSON."""

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2,
        )

    print(f"\nSaved results to {OUTPUT_FILE}")


def main():
    with sync_playwright() as playwright:

        browser = playwright.chromium.launch(
            # Keep False while developing so the browser
            # can be visually inspected.
            headless=False
        )

        page = browser.new_page(
            viewport={
                "width": 1440,
                "height": 900,
            }
        )

        try:
            entertainment_news = scrape_entertainment(
                page
            )

            cartoon_of_the_day = scrape_cartoon(
                page
            )

            data = {
                "entertainment_news": entertainment_news,
                "cartoon_of_the_day": cartoon_of_the_day,
            }

            save_output(data)

        except PlaywrightTimeoutError as error:
            print(
                f"Page timed out while scraping: {error}"
            )

        except Exception as error:
            print(
                f"Unexpected scraping error: {error}"
            )

        finally:
            browser.close()


if __name__ == "__main__":
    main()