# 1. Selectors I found

## Entertainment section

Page:
https://ekantipur.com/entertainment

Article container:
`div.category`

Title:
`.category-description h2 a`

Article link:
`.category-description h2 a`

Author:
`.author-name a`

Image:
`.category-image img`

Observations:
- The same article structure was present across the first five entertainment articles.
- Authors are stored inside `.author-name a`.
- Some images were already loaded and had the image URL in the `src` attribute.
- Other images were still lazy-loaded and stored the real image URL in `data-src`.
- The scraper therefore needs to prefer `data-src` when available and fall back to `src`.
- Author extraction should handle a missing `.author-name` safely and return `None`.

# 2. What I asked the AI

I showed the inspected HTML structure and asked for a Playwright extraction approach for the first five entertainment article cards using the selectors I found.

I asked it to:
- extract the first five `div.category` cards
- extract title, image URL, category and author
- handle missing authors safely
- handle both loaded and lazy-loaded images
- avoid hardcoded article data

# 3. One thing it got wrong

The initial extraction approach used only the image element's `src` attribute because the first article I inspected had already loaded its image.

After inspecting more article cards manually in DevTools, I found that some images were still lazy-loaded and stored the actual image URL in `data-src` instead.

I corrected the extraction logic so it checks `data-src` first and falls back to `src`.

This prevents the scraper from returning a missing or placeholder image URL when an image has not yet been loaded.


## Cartoon of the Day

Page:
https://ekantipur.com/cartoon

Final Playwright selectors:

Cartoon container:
`.cartoon-wrapper`

Image:
`.cartoon-image img`

Title + author:
`.cartoon-description > p`

Date:
`.cartoon-description .date p`

### Observations

- My initial manual inspection suggested a `.cartoon-item` structure.
- When I tested that selector with Playwright, it returned 0 elements even though the expected cartoon text was present on the page.
- I inspected the DOM rendered by Playwright and found that the actual structure available to the automated browser used `.cartoon-wrapper`.
- The latest cartoon is the first `.cartoon-wrapper`.
- The title and author are combined in `.cartoon-description > p`, for example `गजब छ बा! - अविन`.
- The image is available under `.cartoon-image img`.
- I updated the scraper based on the actual Playwright-rendered DOM instead of hardcoding the expected result.
# 3. One thing it got wrong

The AI initially suggested using `.cartoon-item` for the cartoon container based on my first manual inspection.

When I tested it with Playwright, the selector returned 0 elements, even though I confirmed the expected cartoon title was present in the page text.

I inspected the matching element and its parent structure in the Playwright-rendered DOM and discovered that the actual container was `.cartoon-wrapper`, with `.cartoon-image img` for the image and `.cartoon-description > p` for the title and author.

I changed the implementation based on the rendered DOM instead of hardcoding the known cartoon values.

I also caught a separate issue with entertainment images: some used `data-src` while others used `src`, so I changed the image extraction logic to prefer `data-src` and fall back to `src`.