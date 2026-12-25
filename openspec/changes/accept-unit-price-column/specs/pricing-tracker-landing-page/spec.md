# Spec Delta

## MODIFIED Requirements

### Requirement: Price table in served HTML
The served page SHALL contain the price table as a semantic HTML `<table>`, present in the initial HTML response without executing JavaScript. The page SHALL NOT embed the published sheet in an iframe and SHALL NOT request it from the visitor's browser.

The table SHALL show every product of the published sheet's prices tab, with these nine columns: shop, product, price range, current price, unit price, weekly variation, rating, date of the minimum and availability. Its `<caption>` SHALL show the sheet's last update date and time. The build SHALL accept exactly two sheet formats: ten columns, with "Precio por cantidad" as the fifth heading and a last "Tipo" column that is not shown in the table; or the previous nine, with "€/100 g prot." as the fifth. Any other set of headings SHALL stop the build. The page SHALL show the unit price heading the sheet uses, both as the column heading and as the label of that value on narrow screens. Column headings SHALL be `<th scope="col">` and each product name SHALL be a `<th scope="row">`. A product whose sheet entry has a valid HTTPS link SHALL link directly to that shop URL, without a Google redirect, opening in a new browsing context with `rel="noopener noreferrer"`.

Products SHALL be ordered by rating: "En su mínimo registrado", "Barato para su histórico", "En su precio habitual", "Sin cambios de precio", "Sin histórico suficiente", "Caro para su histórico" and "En su máximo registrado". Unavailable products SHALL come last whatever their rating, and an unknown rating SHALL rank with "Sin histórico suficiente". Products with the same rank SHALL keep the sheet's order. The legend SHALL explain this order.

Each row SHALL take exactly one state, evaluated in this order: grey with struck-through text when the product is not available; dark green (`#93c47d`) when the rating is "En su mínimo registrado"; light green (`#d9ead3`) when the rating is "Barato para su histórico"; white otherwise. The rating text SHALL remain visible, so that meaning does not depend on colour alone.

The table section SHALL use a centred container wider than the reading width of the header text, with content at most 1376 CSS pixels wide. When the table is wider than the available space, it SHALL scroll horizontally inside its own container, which SHALL be keyboard focusable and have an accessible name. The table SHALL NOT scroll vertically inside the page.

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

#### Scenario: Either sheet format is accepted
- **WHEN** the sheet has the ten new columns or the nine previous ones
- **THEN** the site is built with nine visible columns, and the unit price heading and its card label show the sheet's text

#### Scenario: Mixed format is rejected
- **WHEN** the sheet has "Precio por cantidad" but no "Tipo", or the reverse
- **THEN** the build fails and the last valid version stays online

### Requirement: Methodology and provenance section
The page SHALL render a methodology section as the last section of `<main>`, positioned after the price table and after the product suggestion call to action. It SHALL be introduced by an `<h2>` and subdivided by `<h3>` headings, and SHALL explain, in prose aimed at a first-time reader of the table: which shops are tracked, which product categories are covered, what the price per 100 g of protein means and why it allows comparing different pack sizes, that €/kg is the equivalent measure for creatine powder and is not comparable with it, what the "mínimo registrado" figure is and how it differs from a struck-through list price, how often the data is refreshed, and who is behind the project.

The section SHALL disclose the project's commercial relationship with the tracked shops as a statement of **present fact**, covering both this page and the Telegram channel this page links to, and SHALL NOT phrase that disclosure as a perpetual commitment. Where the two surfaces differ, the disclosure SHALL name the difference, since the page funnels visitors into the channel.

Independently of that disclosure, the section SHALL state that the ordering of the table and the recorded minimum derive from observed prices alone and are never influenced by any commercial arrangement. That statement is structural rather than conditional: it SHALL remain true regardless of how either surface is monetised.

It SHALL NOT state any figure that changes over time, such as a product count, a shop count, a specific price or a specific date, because the generator refreshes only the price table. It SHALL NOT be written to accumulate search keywords: every subsection SHALL answer a question a reader of the table would genuinely have, and keyword coverage SHALL be a consequence of that rather than its purpose.

#### Scenario: Section is the last content of main
- **WHEN** the page HTML is inspected
- **THEN** the methodology section is the final `<section>` inside `<main>`, appearing after both the price table section and the suggestion section in document order

#### Scenario: Suggestion CTA is not buried
- **WHEN** the distance between the bottom of the price table section and the top of the suggestion section is inspected
- **THEN** no other section separates them, so the call to action remains the first content a visitor meets after the table

#### Scenario: Tracked shops appear in the page's own HTML
- **WHEN** the served HTML is searched outside the price table
- **THEN** the names of all tracked shops appear in the methodology section's prose

#### Scenario: Product vocabulary appears in the page's own HTML
- **WHEN** the served HTML is searched outside the price table
- **THEN** the covered product categories are named in prose, including creatine monohydrate, Creapure, whey concentrate, whey isolate and casein

#### Scenario: Comparison figures are explained
- **WHEN** the methodology section is read
- **THEN** it explains what the price per 100 g of protein normalises and why, that creatine powder is compared by €/kg instead, and it explains that the recorded minimum is the lowest price observed since tracking began rather than a shop's reference price

#### Scenario: Commercial relationship disclosed as present fact
- **WHEN** the methodology section is read
- **THEN** it states in the present tense whether affiliate links or any compensation from the tracked shops currently exist, and it makes no claim that this will always be so

#### Scenario: Disclosure covers the linked Telegram channel
- **WHEN** the methodology section's commercial disclosure is read
- **THEN** it covers both this page and the Telegram channel the page links to, naming any difference between the two

#### Scenario: Data independence is asserted unconditionally
- **WHEN** the methodology section is read
- **THEN** it states that the table's ordering and the recorded minimum derive only from observed prices and are not influenced by any commercial arrangement, phrased so that it stays true even if either surface is later monetised

#### Scenario: Disclosure is updated in the same change that monetises
- **WHEN** an affiliate link or any compensation from a tracked shop is introduced on either the page or the linked Telegram channel
- **THEN** the methodology section's commercial disclosure is updated within that same change, so the page never claims a commercial status it no longer has

#### Scenario: Authorship is identifiable
- **WHEN** the methodology section is read
- **THEN** it identifies `dajorz` as the maintainer of the tracker, using the same name declared in the page's structured data

#### Scenario: Heading hierarchy describes the subject
- **WHEN** the page's headings are listed in document order
- **THEN** the `<h1>` is the page title and at least one `<h2>` names the subject matter of the tracker, so the outline no longer consists solely of a contact call to action and a legal notice

#### Scenario: No volatile figures in the prose
- **WHEN** the methodology section is inspected
- **THEN** it contains no product count, shop count, specific price or specific date that would require manual updating
