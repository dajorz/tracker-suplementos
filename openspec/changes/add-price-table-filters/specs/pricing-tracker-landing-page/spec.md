# Spec Delta

## ADDED Requirements

### Requirement: Price table filters
The page SHALL show, above the price table, three filters that can be combined: type (all, protein, creatine, other), shop (all, or one of the shops in the sheet) and "Solo chollos". By default no filter SHALL be active and every product SHALL be visible.

A product's type SHALL be the one in the sheet's "Tipo" column: "Proteína", "Creatina" or "Otros". Any other value SHALL count as other and SHALL raise a warning in the build. The page SHALL NOT show that column. While the sheet uses its previous format, without "Tipo", a product SHALL be protein when it has a price per 100 g of protein; otherwise creatine when its name contains "creatin", ignoring case; otherwise other. "Solo chollos" SHALL keep only available products rated "En su mínimo registrado" or "Barato para su histórico".

Filters SHALL apply immediately, without reloading, reordering products or making network requests. Each type SHALL show how many products it would leave with the other filters as they are. While any filter is active, a status message SHALL state the number of visible products and SHALL be announced to assistive technology. While any filter is active, a control SHALL remove all of them at once and leave the keyboard focus on a visible control.

Filters SHALL be native form controls with an accessible name, operable by keyboard, with a visible focus indicator and a target at least 44 CSS pixels high. The selected state SHALL be exposed to assistive technology and SHALL NOT depend on colour alone.

Without JavaScript, the filters SHALL NOT be shown and the table SHALL be complete.

#### Scenario: Combined filters
- **WHEN** a visitor chooses creatine, one shop and "Solo chollos"
- **THEN** only products that meet all three conditions are visible, in the same order as before, and the status message states how many

#### Scenario: Creatine with a price per kilogram
- **WHEN** the sheet has the "Tipo" column and a product of type "Creatina" shows €/kg
- **THEN** the product is filtered as creatine, not as protein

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
