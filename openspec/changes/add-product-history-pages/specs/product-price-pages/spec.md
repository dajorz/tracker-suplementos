## ADDED Requirements

### Requirement: Product price pages
The site SHALL serve one page at `/producto/<slug>/` for every product listed in `products.json` of the `product-media` branch that is also in the price sheet. Each page SHALL show in the served HTML the shop, the current price, the unit price when there is one, the rating, the recorded minimum with its date, the recorded maximum, the date of the data and a link to the product in the shop. These figures SHALL come from the price sheet.

#### Scenario: Product with a chart
- **WHEN** a product is in both `products.json` and the sheet
- **THEN** its page is published and its figures match the product's row in the home page table

#### Scenario: Product without enough history
- **WHEN** a product is in the sheet but not in `products.json`
- **THEN** it has no page and nothing links to one

#### Scenario: Product no longer in the sheet
- **WHEN** a product is in `products.json` but not in the sheet
- **THEN** no page is published for it and the run shows a warning

### Requirement: Price chart image
Each page SHALL show a PNG chart of the product's prices over at most the last 90 days, served from this site's own origin, with declared dimensions and alternative text naming the product and the period. Labels inside the chart SHALL refer to the charted period, so that they are not mistaken for the recorded minimum and maximum.

#### Scenario: Recorded minimum older than the chart
- **WHEN** the recorded minimum is more than 90 days old
- **THEN** the page states it with its date, and the chart labels its own lowest price as the minimum of the charted period

### Requirement: Price series stays private
The site, the price sheet and the public repository SHALL NOT contain the series of recorded prices or a list of price changes in any machine-readable form, including page markup, structured data, image metadata and `products.json`.

#### Scenario: Published files are inspected
- **WHEN** the built site and the `product-media` branch are inspected
- **THEN** the only prices in text are those of the price sheet

#### Scenario: Branch history
- **WHEN** the `product-media` branch is updated
- **THEN** it holds a single commit, without the previous days' charts

### Requirement: Product page metadata and links
Each page SHALL declare its own title, description, canonical URL, social tags and breadcrumb structured data, none with figures that change over time. The social image SHALL be the page's own chart, with its real dimensions and alternative text, at an absolute URL that carries the date of the sheet's last update so that apps do not reuse an older cached chart. The page SHALL link to the home page, and to its category page when it has one. Every product page SHALL be listed in `sitemap.xml`.

#### Scenario: Page is shared
- **WHEN** a link scraper reads the page
- **THEN** `og:image` is the product's chart and its URL changes when the sheet's update date does

#### Scenario: Pages are discoverable
- **WHEN** the sitemap is inspected
- **THEN** it lists exactly the home page, the category pages and the published product pages

### Requirement: Invalid product media stops the build
The build SHALL fail before writing anything when `products.json` is missing or unreadable, repeats a slug, has a slug with characters other than `a-z`, `0-9` and `-`, or names a product whose PNG is missing.

#### Scenario: Missing chart
- **WHEN** `products.json` lists a product without its PNG
- **THEN** nothing is published, the last valid version stays online and the log names the product
