## ADDED Requirements

### Requirement: Agent-readable project summary
The site SHALL serve a static `llms.txt` file at its served root, written in Markdown following the llms.txt convention: an H1 with the project name, a one-paragraph blockquote summary, and link sections. It SHALL state what NutriChollos tracks, which shops it covers, that prices are observed daily by the project's own tracker, that the data is licensed CC BY-NC 4.0, and SHALL link to the landing page and to the official accounts. It SHALL NOT link to or describe any machine-readable export of the price data (CSV, JSON, the published sheet's export URLs), and SHALL NOT contain any figure that changes over time, since no build step can refresh it. `index.html` SHALL declare it in `<head>` with `<link rel="alternate" type="text/markdown" href="llms.txt">`.

#### Scenario: File is served as text
- **WHEN** `llms.txt` is requested over HTTPS at the site's served root path
- **THEN** it returns HTTP 200 with Markdown content, not the site's HTML

#### Scenario: No raw data is exposed
- **WHEN** `llms.txt` is inspected
- **THEN** it contains no URL under `docs.google.com` and no price, count or date that changes over time

#### Scenario: Discoverable from the page
- **WHEN** the page `<head>` is inspected
- **THEN** it contains a `link` element with `rel="alternate"`, `type="text/markdown"` and `href` resolving to `llms.txt`

#### Scenario: Official accounts stay in sync
- **WHEN** the account links in `llms.txt` are compared with the `sameAs` set of the `Organization` structured data node
- **THEN** both sets are identical

### Requirement: Agent access waitlist
The page SHALL display a section, below the product suggestion call to action, inviting visitors who want to connect their AI agent or assistant to the tracker's prices to join a waitlist. The section SHALL contain a single link, styled as a button, to an owner-managed external form. The page itself SHALL NOT contain any input field for this purpose. The copy SHALL be conditional (the visitor is told they will be notified if access is opened) and SHALL NOT state a date, a price or a guarantee that access will exist. The link SHALL open in a new browsing context with `rel="noopener noreferrer"`, SHALL set no cookie, and SHALL remain usable without consent. A click SHALL emit the GA4 event `agent_waitlist_click` only when analytics consent has been accepted, reusing the existing consent gate.

#### Scenario: No data collected on the page
- **WHEN** the section is inspected
- **THEN** it contains no `input`, `form` or `textarea` element and its only control is the link to the external form

#### Scenario: Copy promises nothing
- **WHEN** the section copy is read
- **THEN** it phrases access as conditional and names no date, price or guarantee

#### Scenario: Click measured only with consent
- **WHEN** a visitor who rejected analytics clicks the link
- **THEN** the form opens in a new tab and no analytics request is made
- **WHEN** a visitor who accepted analytics clicks the link
- **THEN** exactly one `agent_waitlist_click` event is sent
