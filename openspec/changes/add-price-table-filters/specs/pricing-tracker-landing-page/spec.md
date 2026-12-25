# Spec Delta

## ADDED Requirements

### Requirement: Price table filters
The page SHALL show, above the price table, three filters that can be combined: type (all, protein, creatine, other), shop (all, or one of the shops in the sheet) and "Solo chollos". Without saved filters, no filter SHALL be active and every product SHALL be visible.

A product's type SHALL be the one in the sheet's "Tipo" column: "Proteína", "Creatina" or "Otros". Any other value SHALL count as other and SHALL raise a warning in the build. The page SHALL NOT show that column. While the sheet uses its previous format, without "Tipo", a product SHALL be protein when it has a price per 100 g of protein; otherwise creatine when its name contains "creatin", ignoring case; otherwise other. "Solo chollos" SHALL keep only available products rated "En su mínimo registrado" or "Barato para su histórico".

Filters SHALL apply immediately, without reloading, reordering products or making network requests. Each type SHALL show how many products it would leave with the other filters as they are. While any filter is active, a status message SHALL state the number of visible products and SHALL be announced to assistive technology. While any filter is active, a control SHALL remove all of them at once and leave the keyboard focus on a visible control.

Filters SHALL be native form controls with an accessible name, operable by keyboard, with a visible focus indicator and a target at least 44 CSS pixels high. The selected state SHALL be exposed to assistive technology and SHALL NOT depend on colour alone.

The chosen filters SHALL be kept in the browser's local storage and applied on the next visit, without being sent to any server. Removing all filters SHALL delete them from storage. A saved value that no longer exists in the page SHALL be ignored. If storage is unavailable, the filters SHALL still work.

Without JavaScript, the filters SHALL NOT be shown and the table SHALL be complete.

#### Scenario: Combined filters
- **WHEN** a visitor chooses creatine, one shop and "Solo chollos"
- **THEN** only products that meet all three conditions are visible, in the same order as before, and the status message states how many

#### Scenario: Creatine with a price per kilogram
- **WHEN** the sheet has the "Tipo" column and a product of type "Creatina" shows €/kg
- **THEN** the product is filtered as creatine, not as protein

#### Scenario: Returning visitor
- **WHEN** a visitor who left filters active opens the page again in the same browser
- **THEN** the same filters are active, the status message states how many products are visible and the control to remove the filters is visible

#### Scenario: Saved shop no longer exists
- **WHEN** the saved shop is not in the sheet any more
- **THEN** no shop filter is active and the other saved filters are applied

#### Scenario: No results
- **WHEN** no product meets the active filters
- **THEN** the table is hidden, a message says so and the control to remove the filters is visible

#### Scenario: Unavailable product
- **WHEN** "Solo chollos" is active and an unavailable product is rated "En su mínimo registrado"
- **THEN** that product is not visible

#### Scenario: Filters on mobile
- **WHEN** the page is viewed at a 320px-wide viewport
- **THEN** every filter is visible and the document does not overflow horizontally

#### Scenario: JavaScript is disabled
- **WHEN** the page is loaded without JavaScript
- **THEN** every product is visible and no filter is shown

## MODIFIED Requirements

### Requirement: Accessible cookie policy
The page SHALL provide a cookie policy, reachable before consent is given, that states which cookies are set, their purpose and approximate retention, the third-party data controller with links to its privacy policy and opt-out mechanism, and the browser storage used to persist the consent choice and the price table filters. The policy SHALL NOT claim that the page embeds Google Sheets content. The policy SHALL be rendered in a modal dialog so that it occupies no vertical space in the page flow.

#### Scenario: Policy reachable from the consent banner
- **WHEN** the visitor activates the "Más información" control in the consent banner
- **THEN** the cookie policy opens in a modal dialog above the banner, without the visitor having consented

#### Scenario: Policy content is complete
- **WHEN** the cookie policy is open
- **THEN** it names the `_ga` and `_ga_Y49TC503Y9` cookies with their purpose and approximate two-year retention, identifies Google Ireland Limited as controller with links to its privacy policy and opt-out add-on, describes the `cookie-consent` and `price-filters` localStorage keys, and does not mention any embedded Google Sheets document

#### Scenario: Policy adds no vertical space
- **WHEN** the page is loaded and the policy has not been opened
- **THEN** the policy content is not rendered in the page flow and does not affect the position of the price table

#### Scenario: Policy can be dismissed
- **WHEN** the visitor activates the "Cerrar" control in the open policy dialog
- **THEN** the dialog closes and the underlying page state is unchanged
