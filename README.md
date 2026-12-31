# tracker-suplementos

Landing page for the NutriChollos price tracker. `index.html` is the home page, `creatina/index.html` and `proteina/index.html` are the category pages, `producto/index.html` is the template of the product pages, `404.html` is the page for addresses that do not exist, and `tailwind.css` holds their generated utility classes. The only build step at deployment inserts the prices, generates the product pages and completes the sitemap.

## Deployment

The [Publish site](.github/workflows/publish.yml) workflow reads the published Google Sheet and the `product-media` branch, builds the site and deploys it to GitHub Pages. The price tracker starts it every morning, after updating the sheet: its push to `product-media` includes a small workflow that starts this one with the date of the sheet to wait for. It also runs three times a day as a backup, because GitHub can delay or skip scheduled runs, on every push to `main`, and on demand from **Actions → Publish site → Run workflow**. It never commits to the repository.

GitHub Pages must be set to **Settings → Pages → Source: GitHub Actions**.

Only `index.html`, `404.html`, the category pages, the product pages with their charts, `sitemap.xml` and the files listed in `STATIC_FILES` in [scripts/build_site.py](scripts/build_site.py) are published. Add new public files to that list.

Analytics uses GA4 measurement ID `G-Y49TC503Y9`, loaded by `index.html` only after the visitor accepts the cookie banner.

## Styles

`tailwind.css` contains only the Tailwind classes that the pages use, and is committed. After adding a class to a page or changing [tailwind.config.js](tailwind.config.js), regenerate it (requires Node.js):

```
npx --yes tailwindcss@3.4.19 --minify --no-autoprefixer --output tailwind.css
```

Never edit `tailwind.css` by hand. The pull request check fails if it is out of date. Deployment does not need Node.js.

## Price table

The sheet is the only source of prices. `scripts/build_site.py` replaces everything between the `price-table:start` and `price-table:end` comments in `index.html`. Adding, removing or repricing products needs no change here.

Rows are sorted by «Valoración», best deals first and unavailable products last; the order is the one of `RATING_CLASSES` in the script. Products with the same rating keep the sheet's order. Below 768 px wide, CSS lays out each row as a card.

The row colour comes from the «Valoración» and «Disponibilidad» columns, not from the sheet's own formatting. Colours are defined in the `<style>` block of `index.html`; keep the legend below the table in sync.

Visitors can filter by type, shop and «Solo chollos» (the green products). Shops and types come from the sheet; its «Tipo» column feeds the filter and is not shown in the table. A product with an unknown type goes to «Otros» and the run shows a warning. The chosen filters are kept in the visitor's browser (`localStorage`, key `price-filters`) and applied on the next visit. Without JavaScript the filters are not shown and the table is complete.

## Category pages

`/creatina/` and `/proteina/` list one product type each, sorted by unit price. Products without a unit price go after the rest, and unavailable ones last. Their text lives in their own `index.html`; the script fills the `category:*` comments with the sheet's data and the `shared:*` ones with the blocks marked in `index.html` (styles, Telegram strip, legend, footer and cookie consent), so edit those only there.

The opening sentence and the «la más barata de cada tipo» list are generated. The groups (whey, casein, plant-based, Creapure®…) come from the product name, with the patterns in `CATEGORIES`. When a new product's name matches none, it is still in the table, but add its pattern so that it can be highlighted.

## Page not found

GitHub Pages serves `404.html` for any address that does not exist, such as the page of a product that is no longer tracked. It can appear at any depth, so its own URLs must start with `/`. It is not in the sitemap.

## Product pages

`/producto/<slug>/` shows a product's figures, taken from its row in the sheet, and a chart of its last 90 days, which is also the image shown when the page is shared. In every table, «Rango de precios» links to it and shows a chart icon.

The charts come from the `product-media` branch, which the price tracker overwrites every day with a single commit: `products.json` (`slug`, `shop` and `product`), one `<slug>.png` per product and the workflow that starts the deployment. The tracker decides which products have a page and their URL; `shop` and `product` must match the texts of the sheet. A product that is in the branch but not in the sheet gets no page, and the run shows a warning.

The opening paragraph (distance to the recorded minimum and maximum, and position by unit price among the available products of its type) and the links to other products are generated from the sheet, so that every page has its own text. The links go to the products next to it by unit price; those of type «Otros» follow the sheet's order.

The page's structured data describes the product and its current offer, with the shop as the seller. The title drops the brand when it would exceed 60 characters.

The daily price series is private. Only its image is published: never add it to the pages, the sheet or this repository.

The text lives in `producto/index.html`, which is only a template; the script fills its `product:*` comments and adds the pages to the sitemap.

### Local preview

Requires Python 3.10 or later, with no packages to install:

```
git fetch origin product-media
mkdir -p product-media && git archive origin/product-media | tar -x -C product-media
python scripts/build_site.py
python -m http.server --directory _site
```

Run the tests, which need no network, with `python -m unittest discover -s tests`.

### When a run fails

Nothing is published and the last valid version stays online with its update date. The run's log names the check that failed:

- **Could not read the published sheet:** usually temporary. Run the workflow again and check that the sheet is still published to the web.
- **The published sheet is still from…:** the tracker did not update the sheet that day, or Google took more than 8 minutes to serve it. Check the sheet and run the workflow again.
- **Unexpected column headings:** a column was renamed, moved, added or removed. Undo it in the sheet, or update `HEADINGS` in the script and the tests.
- **Update date, number of products or missing values:** fix the sheet. If the sheet really has fewer than 10 products, change `MIN_PRODUCTS`.
- **products.json, a slug or a chart:** the `product-media` branch is missing or damaged. Repeat the tracker's push, then run the workflow again.

An unknown «Valoración» does not stop the run: the row is shown in white and the run shows a warning.

### If the table stops updating

GitHub disables scheduled workflows in public repositories after 60 days without repository activity. Open **Actions → Publish site**, choose **Enable workflow**, and run it once.
