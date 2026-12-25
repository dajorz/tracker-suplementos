## MODIFIED Requirements

### Requirement: Compact header bar
The page SHALL display a compact, left-aligned header bar at the top of the page containing the project's circular brand mark to the left of a single `<h1>` with two visual rows: the brand name "NutriChollos" and, below it in a smaller and lighter type, the description "Compara precios de creatina y proteína en España". The `<h1>` text SHALL read as one phrase to assistive technology and crawlers, with a visually hidden colon between both parts. The brand mark SHALL be decorative (empty `alt`), SHALL reuse the existing home screen icon file rather than a new asset, and SHALL be clipped to a circle. On desktop viewports the brand mark SHALL span the height of both text rows; on mobile viewports the description SHALL stay beneath the brand name, beside the brand mark. The header SHALL NOT contain the community credit, which belongs to the footer. The header SHALL be visually separated from the content below by a bottom border, SHALL use reduced vertical padding and reduced type sizes compared to a hero section, and SHALL NOT display a status badge.

#### Scenario: Header renders as a compact bar
- **WHEN** a visitor opens the page
- **THEN** the brand mark, the title and the description line are visible at the top of the page, left-aligned, with a bottom border separating the header from the content below

#### Scenario: Brand mark reuses the home screen icon
- **WHEN** the header's image is inspected
- **THEN** its `src` is the same file referenced by `<link rel="apple-touch-icon">`, its `alt` is empty, and its rendered shape is a circle

#### Scenario: Description occupies one line on desktop
- **WHEN** the page is viewed with a header content width of 864px or wider
- **THEN** the project description renders on a single line without wrapping

#### Scenario: Header is at most two text rows on desktop
- **WHEN** the page is viewed at a desktop viewport
- **THEN** the header contains exactly two text rows, the title and the description line, with the brand mark beside both rather than adding a row

#### Scenario: Header carries no community credit
- **WHEN** the header's HTML is inspected
- **THEN** it contains no reference to the Reddit community, and the description sentence ends without a trailing middot or credit clause

#### Scenario: Description wraps to at most two rows on mobile
- **WHEN** the page is viewed at a 375px-wide viewport
- **THEN** the description occupies no more than two text rows and the page does not overflow horizontally

#### Scenario: No status badge
- **WHEN** the page HTML is inspected
- **THEN** no "Actualizado en tiempo real" badge or equivalent status indicator is present

#### Scenario: Main heading names brand and subject
- **WHEN** the page's `<h1>` elements are inspected
- **THEN** there is exactly one and its text is "NutriChollos: Compara precios de creatina y proteína en España"

### Requirement: Product suggestion call to action
The page SHALL display a call to action positioned below the price table, headed "¿Echas en falta algo?", inviting visitors to suggest missing products or send any other feedback, with a link styled as a button labeled "Proponer producto". The link SHALL open the visitor's mail client at the site owner's address with the prefilled subject "Sugerencia para el tracker". This section SHALL NOT contain an email input field, SHALL NOT submit to any third-party form service, and SHALL NOT offer price-drop alerts.

The site owner's address SHALL NOT appear as a literal string anywhere in the repository, not only in the served HTML. The repository is public and is itself served by GitHub Pages, so its source files are plain-text surfaces indexed by search engines and queryable through code search — the same harvesting vector the runtime assembly exists to defeat. Specification artefacts SHALL therefore refer to the address descriptively rather than reproducing it.

#### Scenario: Call to action follows the price table
- **WHEN** the page HTML is inspected
- **THEN** the suggestion section appears after the price table section in document order

#### Scenario: Visitor suggests a product
- **WHEN** a visitor activates the "Proponer producto" button
- **THEN** the browser opens the visitor's mail client addressed to the site owner with the subject "Sugerencia para el tracker"

#### Scenario: Address hidden from scrapers
- **WHEN** the served HTML source is inspected
- **THEN** the contact address does not appear as a literal string, because the `mailto:` href is assembled by JavaScript at runtime

#### Scenario: Address absent from the whole public repository
- **WHEN** every tracked file in the repository is searched for the address, including `openspec/` proposals, designs, tasks and specifications, both active and archived
- **THEN** it appears nowhere as a literal string, and the only place its parts exist is the runtime assembly in `index.html`

#### Scenario: No form service dependency
- **WHEN** the page HTML is inspected
- **THEN** there is no `<form>` posting to an external endpoint and no `<input type="email">` in the suggestion section

#### Scenario: Suggestion section offers no alerts
- **WHEN** the suggestion section's copy is read
- **THEN** it invites product suggestions and feedback only, and does not offer or link to price-drop alerts

### Requirement: Agent access waitlist
The page SHALL display a line of text inside the product suggestion section, below its button, inviting visitors who want to connect their AI agent or assistant to the tracker's prices to join a waitlist. The line SHALL contain a single underlined text link to an owner-managed external form, visually secondary to the suggestion button. The page itself SHALL NOT contain any input field for this purpose. The copy SHALL be conditional (the visitor is told they will be notified if access is opened) and SHALL NOT state a date, a price or a guarantee that access will exist. The link SHALL open in a new browsing context with `rel="noopener noreferrer"`, SHALL set no cookie, and SHALL remain usable without consent. A click SHALL emit the GA4 event `agent_waitlist_click` only when analytics consent has been accepted, reusing the existing consent gate.

#### Scenario: No data collected on the page
- **WHEN** the line is inspected
- **THEN** it contains no `input`, `form` or `textarea` element and its only control is the link to the external form

#### Scenario: Copy promises nothing
- **WHEN** the line is read
- **THEN** it phrases access as conditional and names no date, price or guarantee

#### Scenario: Click measured only with consent
- **WHEN** a visitor who rejected analytics clicks the link
- **THEN** the form opens in a new tab and no analytics request is made
- **WHEN** a visitor who accepted analytics clicks the link
- **THEN** exactly one `agent_waitlist_click` event is sent
