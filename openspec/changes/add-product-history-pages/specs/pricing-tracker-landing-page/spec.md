## ADDED Requirements

### Requirement: Links from the price table to product pages
In every price table, the «Rango de precios» cell of a product with its own page SHALL link to that page with a regular link whose accessible name includes the product. The product name SHALL keep linking to the shop.

#### Scenario: Product with a page
- **WHEN** a visitor follows the link in the «Rango de precios» cell
- **THEN** the product's price history page opens in the same tab

#### Scenario: Product without a page
- **WHEN** a product has no page
- **THEN** its «Rango de precios» cell is plain text
