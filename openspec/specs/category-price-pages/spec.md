# category-price-pages Specification

## Purpose

Give people who search for the price of creatine or protein a page of their own, with only that product type sorted by unit price and generated from the same sheet as the home page.

## Requirements

### Requirement: Category price pages
The site SHALL serve one page for creatine at `/creatina/` and one for protein at `/proteina/`, each listing only the products of that type in the served HTML. Products SHALL be sorted by ascending unit price (€/kg for creatine, €/100 g of protein for protein), followed by products without a unit price and, last, unavailable products.

#### Scenario: Only one type, cheapest first
- **WHEN** `/creatina/` is fetched
- **THEN** its table contains only creatine products, the first being the available one with the lowest €/kg

#### Scenario: Capsules have no unit price
- **WHEN** a creatine has no €/kg in the sheet
- **THEN** it appears after every available product with a €/kg and is never presented as the cheapest

### Requirement: Generated opening sentence
Each page SHALL open, below its `<h1>`, with text generated from the sheet naming the cheapest available product per unit, its shop, its unit price and the update date, together with its rating and recorded minimum when the sheet has them. The protein page SHALL highlight the cheapest whey and SHALL also name the cheapest protein of any type when it is a different product.

#### Scenario: Cheapest product is expensive for its history
- **WHEN** the cheapest product is rated «Caro para su histórico»
- **THEN** the opening text says so and states its recorded minimum

#### Scenario: Nothing available
- **WHEN** no product of the type is available with a unit price
- **THEN** the page is still published, says so, and the run shows a warning

### Requirement: Cheapest product per group
Each page SHALL list the cheapest available product of each group: Creapure® and other monohydrate for creatine; whey, casein and plant-based for protein. Groups SHALL be derived from the product name, and a product matching none SHALL still appear in the table.

#### Scenario: Unrecognised name
- **WHEN** a product name matches no group
- **THEN** the product is in the table and absent from the group list

### Requirement: Category page metadata and links
Each page SHALL declare its own title of at most 60 characters, description of at most 160, canonical URL, social tags and breadcrumb structured data, none with figures that change over time. The home page SHALL link to both pages with regular links, and each page SHALL link to the home page and to the other one.

#### Scenario: Pages are discoverable without JavaScript
- **WHEN** the served HTML of the home page is inspected
- **THEN** it contains an `<a href>` to each category page

### Requirement: Shared blocks have one source
Table styles, Telegram strip, legend, footer and cookie consent SHALL be written only in `index.html` and copied by the generator. The build SHALL fail when a page asks for a block that does not exist.

#### Scenario: Consent applies to every page
- **WHEN** a visitor who has not accepted cookies opens a category page
- **THEN** the consent banner is shown and no third-party request is made
