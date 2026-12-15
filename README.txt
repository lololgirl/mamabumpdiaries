MAMA BUMP DIARIES - site files
==============================

What this is
  A static site. No database, no server code, no build step needed to publish.
  Every page is a plain .html file that links to styles.css and app.js.

The one file you edit
  products.txt  is the whole product list.
  One product per line, six columns separated by the | character:

     category | ASIN | name | why it is on the list | icon | flags

  category : pregnancy  sleep  feeding  recovery  onthego
  ASIN     : the 10-character Amazon product ID from the product URL
  icon     : pillow body jar speaker swaddle pump bottle cream peri underwear backpack caddy
  flags    : optional, comma separated
               top                  feature it on the home page and the Top picks page
               image:https://...    show the Amazon product photo instead of the drawing
               alt:What it shows    the image alt text (defaults to the product name)

  Order of the lines = order on the page.
  Delete a line to remove a product. Put a # at the start of a line to hide it.
  Blank lines and lines starting with # are ignored, so the notes at the top are safe.

  The pages read products.txt in the browser, so adding or reordering a product
  does NOT require rebuilding anything. Just save the file.

Product photos
  Every product can carry a photo. The address goes after image: on that product's line.
  Get it from SiteStripe in Amazon Associates Central (the "Add an Image" or
  "Text + Image" tab) and paste the image address it gives you.

  Rules that are built into the page, and that you must not break when swapping a photo:
    - the photo is hotlinked from Amazon's server, never downloaded into this folder
    - it is shown unaltered: no crop, no filter, no text over it
    - it sits inside the link to its product page, which the Associates license requires
    - if the photo fails to load, the line drawing underneath shows instead
  Delete the image: part of a line and that product falls back to its drawing.

Rebuilding (only for structural changes)
  python3 build.py
  SITE_URL=https://your-address/ python3 build.py   also fills sitemap.xml and robots.txt

Where the money is made
  app.js, first lines: the Amazon associate tag is set once, in TAG.
  Every product link is https://www.amazon.com/dp/<ASIN>?tag=<TAG> - a direct link,
  never a redirect or a shortener.

Compliance built in
  - "As an Amazon Associate I earn from qualifying purchases" in the footer of every page
    and on disclosure.html
  - no prices, no star ratings, no customer reviews (Amazon only allows those through their API)
  - no Amazon logos
  - product photos hotlinked from Amazon, unaltered, each linked to its product page
  - rel="nofollow sponsored noopener" on every Amazon link
  - no cookies, no analytics, no tracking

Search work built in
  - one h1 per page, descriptive titles and meta descriptions on every page
  - canonical tag, og:url, breadcrumbs visible and in JSON-LD
  - JSON-LD: WebSite, Organization, CollectionPage, AboutPage, WebPage, BreadcrumbList, FAQPage
  - a real FAQ block on every stage page, written as questions people search
  - every page linked from the header, the footer and the Keep reading block
  - sitemap.xml and robots.txt point at the deployed address (SITE_URL at build time)
  - 404 is noindex; product photos carry descriptive alt text

Files
  index.html  pregnancy.html  recovery.html  feeding.html  sleep.html  onthego.html
  top-picks.html  about.html  disclosure.html  404.html
  styles.css  app.js  products.txt  robots.txt  sitemap.xml  build.py
