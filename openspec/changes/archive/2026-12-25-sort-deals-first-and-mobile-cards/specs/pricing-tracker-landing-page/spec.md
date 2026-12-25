# Spec Delta

## MODIFIED Requirements

### Requirement: Price table in served HTML
The served page SHALL contain the price table as a semantic HTML `<table>`, present in the initial HTML response without executing JavaScript. The page SHALL NOT embed the published sheet in an iframe and SHALL NOT request it from the visitor's browser.

The table SHALL show every product of the published sheet's prices tab, with its nine columns: shop, product, price range, current price, price per 100 g of protein, weekly variation, rating, date of the minimum and availability. Its `<caption>` SHALL show the sheet's last update date and time. Column headings SHALL be `<th scope="col">` and each product name SHALL be a `<th scope="row">`. A product whose sheet entry has a valid HTTPS link SHALL link directly to that shop URL, without a Google redirect, opening in a new browsing context with `rel="noopener noreferrer"`.

Products SHALL be ordered by rating: "En su mínimo registrado", "Barato para su histórico", "En su precio habitual", "Sin cambios de precio", "Sin histórico suficiente", "Caro para su histórico" and "En su máximo registrado". Unavailable products SHALL come last whatever their rating, and an unknown rating SHALL rank with "Sin histórico suficiente". Products with the same rank SHALL keep the sheet's order. The legend SHALL explain this order.

Each row SHALL take exactly one state, evaluated in this order: grey with struck-through text when the product is not available; dark green (`#93c47d`) when the rating is "En su mínimo registrado"; light green (`#d9ead3`) when the rating is "Barato para su histórico"; white otherwise. The rating text SHALL remain visible, so that meaning does not depend on colour alone.

The table section SHALL use a centred container wider than the reading width of the header text, with content at most 1296 CSS pixels wide. When the table is wider than the available space, it SHALL scroll horizontally inside its own container, which SHALL be keyboard focusable and have an accessible name. The table SHALL NOT scroll vertically inside the page.

Below 768 CSS pixels wide, each product SHALL be laid out as a card using CSS only, with its name, current price and rating visible without horizontal scrolling. Cards SHALL keep every value of the product, except cells without data, and SHALL keep the table semantics for assistive technology.

#### Scenario: Products are in the initial HTML
- **WHEN** the live page is requested with a client that does not execute JavaScript
- **THEN** the response contains the name, current price and price range of every product in the last generated table

#### Scenario: Table matches the sheet
- **WHEN** the generated table is compared with the published sheet it was generated from
- **THEN** both have the same products and the same text in all nine columns

#### Scenario: Best deals come first
- **WHEN** the sheet contains a product at its recorded minimum, one at its usual price and one that is unavailable
- **THEN** the page shows them in that order, wherever they are in the sheet

#### Scenario: No request to Google Sheets
- **WHEN** a visitor loads the page
- **THEN** there is no iframe showing the sheet and the browser makes no request to `docs.google.com`

#### Scenario: Update time is visible
- **WHEN** the table is read
- **THEN** its caption shows the last update date and time stated by the sheet, not the time of generation

#### Scenario: Product links go directly to the shop
- **WHEN** a product link is inspected
- **THEN** its `href` is the shop's HTTPS URL and not a `google.com/url` redirect

#### Scenario: Unavailable product
- **WHEN** a product is not available and its rating is also "En su mínimo registrado"
- **THEN** its row is grey with struck-through text, not dark green

#### Scenario: Whole table visible on a wide desktop
- **WHEN** the page is viewed at a 1920px-wide viewport
- **THEN** all nine columns are visible without horizontal scrolling

#### Scenario: Table is usable on mobile
- **WHEN** the page is viewed at a 375px-wide viewport
- **THEN** each product is a card whose name, price, rating and remaining values are visible without horizontal scrolling, and the document itself does not overflow horizontally

#### Scenario: Table text is legible
- **WHEN** the contrast of text and links is measured in each of the four row states
- **THEN** it is at least 4.5:1
