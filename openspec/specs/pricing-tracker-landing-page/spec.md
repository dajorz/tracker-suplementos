# pricing-tracker-landing-page Specification

## Purpose
TBD - created by archiving change add-pricing-tracker-landing-page. Update Purpose after archive.

## Requirements

### Requirement: Static single-file landing page
The system SHALL provide a landing page whose entire markup and behaviour live in a single `index.html` file at the repository root, using semantic HTML5. Its styling SHALL come from `index.html` itself and from `tailwind.css`, a stylesheet committed at the repository root and served from this site's own origin, containing the Tailwind CSS classes the page uses. The page SHALL NOT request any resource from a third party before the visitor accepts analytics cookies.

The only pre-deployment processing SHALL be the insertion of the generated price table into its marked region of `index.html`, the generation of the category pages from their own source files and the shared blocks of `index.html`, and the insertion of the update date into `sitemap.xml`. `tailwind.css` SHALL be generated during development, and an automated check on pull requests SHALL fail when it does not match the classes in the pages. The repository MAY contain additional static sibling assets at the root that are served verbatim (such as a social sharing image and `robots.txt`).

#### Scenario: Source page is usable without generation
- **WHEN** `index.html` is opened from the repository without running the generator
- **THEN** the page renders fully styled, displays all sections, and shows a link to the published sheet in place of the price table

#### Scenario: Sibling assets require no processing
- **WHEN** the repository root is inspected
- **THEN** every file other than `index.html`, the category pages and `sitemap.xml` that the deployed site depends on is a static asset committed in its final served form, and the only build script is the site generator

#### Scenario: All markup and behaviour stay in one file
- **WHEN** `index.html` is inspected
- **THEN** its only stylesheet reference is `tailwind.css`, and it references no external script file in its markup

#### Scenario: No third-party requests before consent
- **WHEN** a visitor without a stored consent choice loads the page and does not accept analytics cookies
- **THEN** every request made by the page goes to this site's own origin

#### Scenario: Outdated stylesheet is detected
- **WHEN** a pull request adds a Tailwind class to a page without regenerating `tailwind.css`
- **THEN** the pull request check fails

### Requirement: SEO and social sharing metadata
The page SHALL declare `lang="es"` on the `<html>` element and include a `<title>`, a `meta description`, a canonical link, Open Graph tags (`og:title`, `og:description`, `og:type`, `og:url`, `og:locale`, `og:image`, `og:image:width`, `og:image:height`, `og:image:alt`) and Twitter card tags (`twitter:card`, `twitter:title`, `twitter:description`).

The `<title>` SHALL lead with the search intent the page targets rather than the project's own name, SHALL end with the brand suffix " | NutriChollos", and SHALL fit within 60 characters. The `meta description` SHALL be written as search-result copy: it SHALL name the brand "NutriChollos", the tracked shops and the two comparison figures the tracker provides, and SHALL fit within 160 characters. `og:title` and `twitter:title` SHALL carry the same string as the `<title>`; `og:description` and `twitter:description` SHALL carry the same string as the `meta description`.

These metadata strings SHALL NOT be required to match the project description sentence rendered in the header; the header sentence states what the project is, while the metadata strings address a visitor who has not yet arrived.

No metadata value SHALL contain a figure that changes over time, such as a product count, a shop count, a price or an update date, because the generator refreshes only the price table and leaves metadata untouched.

`twitter:card` SHALL be `summary_large_image`. `og:image` SHALL be an absolute URL pointing to a raster image asset served from this site's own origin, at least 1200 pixels wide, with an aspect ratio between 1.85:1 and 2:1, and whose filename carries a version suffix so that a future redesign can be published under a new URL rather than relying on third-party scrapers invalidating a cached one. The declared `og:image:width` and `og:image:height` SHALL match the asset's real dimensions exactly.

The image SHALL use a single uniform background colour edge to edge. It SHALL NOT render its safe margin as a visible frame or border of a different shade, because scrapers crop the image to 2:1 and an inset frame becomes visibly thinner on two sides than on the other two.

#### Scenario: Metadata present for crawlers and social previews
- **WHEN** the page HTML is inspected
- **THEN** the `<html>` element declares `lang="es"` and the `<head>` contains a `<title>`, a description meta tag, a canonical link, all the listed Open Graph tags and all the listed Twitter card tags

#### Scenario: Title targets a search query
- **WHEN** the `<title>` is read
- **THEN** it leads with the product category and the market the page covers, ends with " | NutriChollos", is at most 60 characters long, and does not begin with the project's own name

#### Scenario: Description reads as search-result copy
- **WHEN** the `meta description` is read
- **THEN** it is at most 160 characters long, names the brand "NutriChollos" and the tracked shops, and mentions both the recorded historical minimum and the price per 100 g of protein

#### Scenario: External-facing strings stay consistent with each other
- **WHEN** `<title>`, `og:title` and `twitter:title` are compared, and separately `meta description`, `og:description` and `twitter:description` are compared
- **THEN** each group carries one identical string across all of its tags

#### Scenario: Metadata is decoupled from the header sentence
- **WHEN** the metadata strings are compared with the header's project description sentence
- **THEN** they are permitted to differ, and the header sentence is unchanged by any metadata edit

#### Scenario: No volatile figures in metadata
- **WHEN** every metadata value is inspected
- **THEN** none of them states a product count, a shop count, a price or a date

#### Scenario: Social preview renders a large image card
- **WHEN** the page URL is submitted to a social link scraper
- **THEN** `twitter:card` is `summary_large_image`, `og:image` resolves over HTTPS to a raster image under 200 kB served from this site's origin, at least 1200 pixels wide and with an aspect ratio between 1.85:1 and 2:1, and the declared `og:image:width` and `og:image:height` match the asset's real dimensions

#### Scenario: Background is uniform edge to edge
- **WHEN** the pixels along each of the image's four edges are compared with the pixels at its centre
- **THEN** they share the same background colour, with no inset frame or border of a different shade

#### Scenario: Social image filename is versioned
- **WHEN** the `og:image` URL is inspected
- **THEN** its filename carries a version suffix, so replacing the artwork means publishing a new URL rather than overwriting a URL already cached by scrapers

#### Scenario: Social image survives cropping and downscaling
- **WHEN** the image is cropped to a 2:1 aspect ratio and then reduced to a quarter of its size, as link scrapers do on mobile
- **THEN** no text or logo element is clipped, and the page title remains legible

#### Scenario: Social image states nothing that expires
- **WHEN** the image content is inspected
- **THEN** it shows no price, no product count, no shop count and no date, so it cannot contradict the site while cached by a scraper

### Requirement: Product suggestion call to action
The page SHALL display a call to action positioned below the price table, headed "¿Echas en falta algún producto?", inviting visitors to suggest missing products or send any other feedback, with a link styled as a button labeled "Proponer producto". The link SHALL open the visitor's mail client at the site owner's address with the prefilled subject "Sugerencia para el tracker". This section SHALL NOT contain an email input field, SHALL NOT submit to any third-party form service, and SHALL NOT offer price-drop alerts.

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

### Requirement: Consent-gated Google Analytics 4 integration
The page SHALL display a cookie-consent banner on first visit offering accept and reject actions, persist the visitor's choice, and load the GA4 `gtag.js` snippet with measurement ID `G-Y49TC503Y9` only after consent is accepted.

#### Scenario: No analytics before consent
- **WHEN** a visitor loads the page and has not yet accepted the consent banner
- **THEN** no `gtag.js` request is made and no analytics cookie is set

#### Scenario: Analytics loads after acceptance
- **WHEN** the visitor accepts the consent banner
- **THEN** the `gtag.js` script is injected and initialized with measurement ID `G-Y49TC503Y9`

#### Scenario: Choice is remembered
- **WHEN** the visitor returns to the page after having accepted or rejected
- **THEN** the banner is not shown again and the previous choice is honoured

#### Scenario: Analytics is not loaded twice
- **WHEN** the visitor accepts consent more than once in the same session
- **THEN** only one `gtag.js` script element is injected

### Requirement: Compact header bar
The page SHALL display a compact, left-aligned header bar at the top of the page containing the project's circular brand mark to the left of the title "NutriChollos" as the `<h1>` and, below the title, the project description "Tracker independiente de precios reales de proteína y creatina en España" rendered in a lighter tone. The brand mark SHALL be decorative (empty `alt`), SHALL reuse the existing home screen icon file rather than a new asset, and SHALL be clipped to a circle. On desktop viewports the brand mark SHALL span the height of both text rows; on mobile viewports the description SHALL span the full header width beneath the brand mark and title. The header SHALL NOT contain the community credit, which belongs to the footer. The header SHALL be visually separated from the content below by a bottom border, SHALL use reduced vertical padding and reduced type sizes compared to a hero section, and SHALL NOT display a status badge.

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
- **THEN** the description paragraph spans the header's full content width and occupies no more than two text rows

#### Scenario: No status badge
- **WHEN** the page HTML is inspected
- **THEN** no "Actualizado en tiempo real" badge or equivalent status indicator is present

### Requirement: Price accuracy disclaimer
The page SHALL display a persistent notice inside the `<footer>`, stating that the price record is unofficial and unaffiliated with the shops, that the figures may be out of date, and that the price shown on the shop's own page always prevails. The notice SHALL be the first content of the footer, SHALL be rendered at a smaller type size than body copy, and SHALL NOT be dismissible, collapsible, abbreviated, or hidden behind an interaction. No notice strip SHALL remain between the header and the price table.

#### Scenario: Disclaimer lives in the footer
- **WHEN** the page HTML is inspected
- **THEN** the disclaimer text is the first content inside the `<footer>` element, and no `<aside>` carrying it exists between the header and the price table

#### Scenario: Disclaimer cannot be hidden
- **WHEN** the page HTML is inspected
- **THEN** the notice has no dismiss control, is not inside a `<details>` element, and no script removes or hides it

#### Scenario: Disclaimer states all three caveats
- **WHEN** the disclaimer text is read
- **THEN** it communicates that the record is unofficial and unaffiliated with the shops, that figures may be outdated, and that the shop page's price prevails

#### Scenario: Disclaimer text is preserved in full
- **WHEN** the footer disclaimer is compared with the wording previously rendered above the price table
- **THEN** the sentence is unchanged, neither shortened nor summarised

#### Scenario: Disclaimer remains legible
- **WHEN** the computed colour of the disclaimer text is compared with the footer background
- **THEN** the contrast ratio is at least 4.5:1

### Requirement: Spreadsheet leads the main content
The price table SHALL be the first element of the main content, immediately below the header and the Telegram call-to-action strip, with no call-to-action card, notice strip or section preceding it. A single full-width slim strip, no taller than two text lines on desktop viewports, linking to the project's Telegram channel is the only block permitted between the header and the price table.

#### Scenario: Table precedes all other main content
- **WHEN** the page HTML is inspected
- **THEN** the price table section is the first child section of `<main>`, and the suggestion section appears after it in document order

#### Scenario: Table visible on a laptop viewport
- **WHEN** the page is viewed at a viewport 900px tall
- **THEN** the top of the price table is visible without scrolling

#### Scenario: Telegram strip is the only block above the price table
- **WHEN** the region between the header and the price table is inspected
- **THEN** it contains the Telegram call-to-action strip and nothing else, with no notice strip and no CTA card carrying a heading, body copy and a centred button

#### Scenario: Preamble stays within budget
- **WHEN** the distance between the top of the viewport and the top edge of the price table is measured at a 375px-wide viewport
- **THEN** it is no greater than 220 CSS pixels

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

### Requirement: Consent can be changed or withdrawn
The page SHALL display a persistent control that reopens the consent banner so the visitor can change or withdraw a previously stored choice. On rejection, the page SHALL delete any `_ga`-prefixed cookies, and SHALL reload if `gtag.js` was already injected during the session.

#### Scenario: Stored choice can be revisited
- **WHEN** a visitor who has already accepted or rejected activates the "Cookies" control in the footer
- **THEN** the consent banner is shown again with both accept and reject actions available

#### Scenario: Withdrawal removes analytics cookies
- **WHEN** a visitor who previously accepted reopens the banner and rejects
- **THEN** the stored choice becomes `rejected`, all `_ga`-prefixed cookies are deleted, and the page reloads so the injected `gtag.js` no longer runs

#### Scenario: Revocation control is unobtrusive but legible
- **WHEN** the page is rendered
- **THEN** the control sits in the footer below `<main>` in small, muted text, meets 4.5:1 contrast, offers a hit area of at least 24×24 CSS pixels, and does not push the price table below the fold

#### Scenario: Control remains distinguishable among footer text
- **WHEN** the footer is rendered alongside the disclaimer and the community credit
- **THEN** the "Cookies" control is still identifiable as an interactive control by its underline and its accessible role

### Requirement: Favicon
The page SHALL declare a favicon in `<head>` via a `<link rel="icon" type="image/png" sizes="32x32">` element pointing to a 32×32 PNG file served as a static sibling asset at the repository root, so browser tabs show a distinct icon instead of the browser's default document icon. The page SHALL also declare a `<link rel="apple-touch-icon">` element pointing to a 180×180 PNG sibling asset, so saving the page to an iOS home screen shows the same brand mark. Both files SHALL be derived from the project's own circular brand mark, and their file names SHALL carry a version suffix so a future redesign is published under a new URL instead of overwriting a cached one. The tab favicon SHALL be transparent outside the circular mark; the home screen icon SHALL be fully opaque. The source artwork the icons are derived from SHALL NOT be committed to the repository. The favicon SHALL NOT use any third-party trademarked logo or icon (e.g. Google's Sheets/Drive iconography).

#### Scenario: Tab favicon declared as a versioned sibling file
- **WHEN** the page HTML `<head>` is inspected
- **THEN** it contains exactly one `<link rel="icon">` element, its `href` is not a `data:` URI, it declares `type="image/png"` and `sizes="32x32"`, and its `href` resolves to a file at the repository root whose name contains a version suffix

#### Scenario: Tab favicon file matches its declaration
- **WHEN** the file referenced by `<link rel="icon">` is inspected
- **THEN** it is a PNG of exactly 32×32 pixels whose four corner pixels are fully transparent

#### Scenario: Home screen icon declared and opaque
- **WHEN** the page HTML `<head>` and the file referenced by `<link rel="apple-touch-icon">` are inspected
- **THEN** the element exists, its `href` resolves to a PNG at the repository root of exactly 180×180 pixels whose name contains a version suffix, and none of its pixels is transparent

#### Scenario: Icons are reachable when served
- **WHEN** both icon files are requested over HTTPS at the site's served root path
- **THEN** each responds with status 200 and an image content type

#### Scenario: Source artwork not published
- **WHEN** the repository's tracked files are listed
- **THEN** no square image file larger than 180×180 pixels is tracked anywhere in the repository

#### Scenario: No third-party trademarked icon used
- **WHEN** the favicon's content is inspected
- **THEN** it is the project's own brand mark, not a copy of Google's (or any other company's) logo or product icon

### Requirement: Accessible text and controls
All page text SHALL meet a contrast ratio of at least 4.5:1 against its background. Every interactive control SHALL present a hit area of at least 24×24 CSS pixels. All page content SHALL sit inside a landmark region. Links that open a new browsing context SHALL announce it to assistive technology.

#### Scenario: Text meets AA contrast
- **WHEN** the computed colour of any text node is compared with its rendered background
- **THEN** the contrast ratio is at least 4.5:1, including the community credit in the footer, the price accuracy disclaimer and the consent revocation control

#### Scenario: Controls are large enough to hit
- **WHEN** the bounding box of every link and button is measured
- **THEN** each is at least 24 CSS pixels tall and 24 wide

#### Scenario: No orphan content
- **WHEN** the direct children of `<body>` carrying text are inspected
- **THEN** each one is a landmark element or carries an explicit landmark role with an accessible name

#### Scenario: New tab is announced
- **WHEN** a link opens in a new browsing context
- **THEN** its accessible name states that a new window will open

### Requirement: Telegram channel call to action
The page SHALL display a full-width slim strip, no taller than two text lines on desktop viewports, positioned immediately below the header and above the price table, linking to the project's Telegram channel at `https://t.me/NutriChollos`. The entire strip SHALL be a single link, and it SHALL display a pill-shaped, non-interactive action indicator to the right of the copy at every viewport, never stacked beneath it. The strip SHALL be separated from the price table by a lime bottom line. The strip SHALL identify the channel as belonging to this tracker, SHALL describe the alerts as triggered when a product reaches its recorded minimum rather than an all-time historical minimum, SHALL word the detection conditionally, and SHALL NOT promise any message frequency. The strip link SHALL be the only actionable control in the region above the price table and SHALL present a hit area of at least 44 CSS pixels tall; on viewports narrower than 640 CSS pixels the action indicator SHALL itself render at least 44 CSS pixels tall. The link SHALL open in a new browsing context with `rel="noopener noreferrer"`, SHALL set no cookie, and SHALL remain fully usable without consent. Any click measurement SHALL reuse the existing consent gate.

#### Scenario: Channel is discoverable without scrolling
- **WHEN** a visitor opens the page at a viewport 900px tall
- **THEN** the Telegram strip is visible without scrolling, and the top edge of the price table remains visible

#### Scenario: Strip follows the header directly
- **WHEN** the page HTML is inspected
- **THEN** the Telegram strip is the first element after `<header>` in document order

#### Scenario: Whole strip is one link
- **WHEN** the strip's HTML is inspected
- **THEN** it contains exactly one `<a>` element, that element spans the strip's full width, and the action indicator inside it is not a link or button

#### Scenario: Link meets the primary target size
- **WHEN** the bounding box of the strip link is measured at any viewport
- **THEN** it is at least 44 CSS pixels tall

#### Scenario: Indicator sits beside the copy
- **WHEN** the strip is rendered at 375px and at 1280px wide
- **THEN** the action indicator's left edge is to the right of the copy's right edge, and the two boxes overlap vertically

#### Scenario: Indicator reads as a button on mobile
- **WHEN** the action indicator is measured at a 375px-wide viewport
- **THEN** it is at least 44 CSS pixels tall

#### Scenario: Channel is attributed to this tracker
- **WHEN** the strip's copy is read
- **THEN** it presents the channel as the Telegram channel of this tracker, so a visitor who has never heard of "NutriChollos" can tell it belongs to the same project

#### Scenario: Alert promise is bounded
- **WHEN** the strip's copy is read
- **THEN** it refers to a recorded minimum rather than an unqualified "mínimo histórico", attributes the detection to the bot in a conditional clause so no exhaustiveness is promised, and names no message frequency or cadence

#### Scenario: Only the Telegram strip is actionable above the price table
- **WHEN** the page region above the price table is inspected
- **THEN** the Telegram strip link is the only link or button in that region

#### Scenario: Link opens safely in a new tab
- **WHEN** a visitor activates the strip
- **THEN** `https://t.me/NutriChollos` opens in a new browsing context and the originating page retains `window.opener === null`

#### Scenario: No consent impact
- **WHEN** a visitor who has rejected or not yet answered the consent banner loads the page
- **THEN** the strip renders, no cookie is set by it, no analytics request is made, and the cookie policy content is unchanged

#### Scenario: Click measurement is consent-gated
- **WHEN** a visitor who has rejected or not yet answered the consent banner activates the strip
- **THEN** the channel still opens and no analytics request is made

#### Scenario: Click measurement records accepted visits
- **WHEN** a visitor who has accepted the consent banner activates the strip
- **THEN** a `join_telegram` event is sent to the existing GA4 property

#### Scenario: Mobile layout preserves the price table
- **WHEN** the page is viewed at a 375×667 viewport
- **THEN** the header and Telegram strip stack without overlapping and the top edge of the price table is still on screen

### Requirement: Footer carries the project's secondary information
The `<footer>` SHALL carry, in this order, the full price accuracy disclaimer, the official accounts line, the community credit "Con feedback de la comunidad de Reddit", and the "Cookies" consent revocation control. The footer SHALL remain a landmark element and SHALL NOT contain any control that competes with the Telegram call to action.

#### Scenario: Footer content and order
- **WHEN** the footer's HTML is inspected
- **THEN** the price accuracy disclaimer appears first, followed by the official accounts line, the community credit and the "Cookies" control

#### Scenario: Community credit relocated
- **WHEN** the page is searched for the text "Con feedback de la comunidad de Reddit"
- **THEN** it appears exactly once, inside the `<footer>`, and nowhere in the header

#### Scenario: Footer stays out of the way
- **WHEN** the page is viewed at a 375×667 viewport
- **THEN** the footer renders below the suggestion section and does not overlap the price table or the consent banner

#### Scenario: Footer introduces no competing call to action
- **WHEN** the footer's interactive elements are inspected
- **THEN** the only controls present are the three official account links and the "Cookies" button, all styled as inline text rather than as button-like calls to action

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

### Requirement: Structured data
The page SHALL embed structured data as a single inline `application/ld+json` script declaring a `Dataset` describing the price record, a `Person` identifying its maintainer, an `Organization` named "NutriChollos" representing the brand, and a `WebSite` for this site. The `Organization` SHALL declare the canonical URL, an absolute `logo` URL served from this origin, `founder` referencing the `Person`, and `sameAs` listing exactly the official accounts defined by the official accounts requirement. The `WebSite` and the `Dataset` SHALL each declare the `Organization` as `publisher`. The `Dataset` SHALL declare an open-ended `temporalCoverage` and SHALL NOT declare `dateModified`, since the generator refreshes only the price table and a frozen date is a worse signal than none.

The page SHALL NOT declare `Product` or `Offer` markup for the tracked items, because the page is a comparison of many items rather than a page about one product, and because `Offer` would assert that this site sells them, which is false. The page SHALL NOT declare `FAQPage` or a `SearchAction`, whose corresponding result types are no longer available to a site of this kind.

#### Scenario: Structured data is present and valid
- **WHEN** the page HTML is inspected
- **THEN** `<head>` or `<body>` contains exactly one `application/ld+json` script, it parses as valid JSON, and it validates without errors against the declared schema.org types

#### Scenario: Dataset describes the price record
- **WHEN** the `Dataset` node is inspected
- **THEN** it declares a name, a description, `inLanguage` of `es-ES`, `isAccessibleForFree` of true, the canonical URL, a `creator` referencing the `Person` node and a `publisher` referencing the `Organization` node

#### Scenario: No frozen modification date
- **WHEN** the `Dataset` node is inspected
- **THEN** it declares `temporalCoverage` as an open-ended interval and declares no `dateModified`

#### Scenario: No product or offer markup
- **WHEN** the structured data is inspected
- **THEN** it contains no `Product`, `Offer`, `AggregateOffer` or `ItemList` node describing the tracked items

#### Scenario: No markup for unavailable result types
- **WHEN** the structured data is inspected
- **THEN** it contains no `FAQPage` node and no `SearchAction`

#### Scenario: Markup adds no third-party requests
- **WHEN** the page loads with analytics consent rejected
- **THEN** the structured data script issues no network request and sets no storage, leaving the consent flow unaffected

#### Scenario: Brand is tied to this site and its official profiles
- **WHEN** the `Organization` node is inspected
- **THEN** its `name` is "NutriChollos", its `url` is the canonical URL, its `logo` is an absolute URL on this origin at least 112×112 pixels, and its `sameAs` contains exactly the X, Telegram and TikTok URLs of the official accounts

#### Scenario: Website is published by the brand
- **WHEN** the `WebSite` node is inspected
- **THEN** its `name` is "NutriChollos", its `url` is the canonical URL, its `publisher` references the `Organization`, and it declares no `potentialAction`

### Requirement: Crawler directives and sitemap
The site SHALL serve a `robots.txt` and a `sitemap.xml` from its served root. The `robots.txt` SHALL permit all user agents and SHALL declare the absolute URL of the sitemap. The `sitemap.xml` SHALL list the canonical URLs of the landing page and of each category page and SHALL declare for each a `lastmod` with the date of the price sheet's last update, inserted by the generator on every build.

#### Scenario: Robots file permits crawling and points to the sitemap
- **WHEN** `robots.txt` is fetched from the served root
- **THEN** it allows all user agents and contains a `Sitemap:` line with the sitemap's absolute HTTPS URL

#### Scenario: Sitemap lists the canonical URL
- **WHEN** `sitemap.xml` is fetched
- **THEN** it is valid sitemap XML listing the URL declared in each page's canonical link, each with a `lastmod` equal to the update date shown in the price table

#### Scenario: Files are reachable at the served root
- **WHEN** both files are requested over HTTPS at the site's served root path
- **THEN** each returns HTTP 200 with its content, not the site's HTML

### Requirement: Search performance instrumentation
The page SHALL carry a Google Search Console verification meta tag in `<head>`, so that indexing coverage and search performance for this site can be observed. The tag SHALL be accompanied by a comment stating what breaks if it is removed. The verification tag SHALL NOT load any resource, set any storage or observe the visitor, and SHALL therefore sit outside the analytics consent gate.

#### Scenario: Verification tag present and annotated
- **WHEN** the page `<head>` is inspected
- **THEN** it contains a `google-site-verification` meta tag preceded by a comment explaining that removing it unverifies the Search Console property

#### Scenario: Verification is inert
- **WHEN** the page loads with analytics consent rejected
- **THEN** the verification tag issues no network request, sets no cookie and writes no storage

#### Scenario: Property reports the project subfolder
- **WHEN** the Search Console property is inspected
- **THEN** it is a URL-prefix property scoped to the project's subfolder, since the site has no DNS control and therefore cannot use a domain property

### Requirement: Brand palette
The page SHALL use the project's brand colours, navy `#051322` and lime `#98F13E`, as its only accent colours, with neutral greys reserved for body copy, borders and backgrounds. Navy SHALL be the colour of the `<h1>`, of the section headings, of the fill of every brand button and action indicator, and of the footer's consent revocation control. Lime SHALL appear only as text or icon colour on a navy fill, or as a non-text decorative line; it SHALL NOT be used as a text colour on a light background. The page background and the area behind the price table SHALL remain light, so that the table's row colours stay legible. Colours from the default Tailwind `sky` palette SHALL NOT appear on the page.

#### Scenario: Lime never sits as text on a light background
- **WHEN** every text node and icon whose computed colour is `#98F13E` is inspected
- **THEN** its rendered background is the navy `#051322` or its hover variant, never white or a light grey

#### Scenario: Brand buttons share one treatment
- **WHEN** the "Proponer producto" button, the cookie policy's "Cerrar" button and the Telegram action indicator are inspected
- **THEN** each has a navy fill, lime text and fully rounded ends

#### Scenario: Headings use the brand ink
- **WHEN** the computed colour of the `<h1>` and of each section `<h2>` is inspected
- **THEN** it is the navy `#051322`

#### Scenario: Table area stays light
- **WHEN** the computed background behind the price table is inspected
- **THEN** it is the light page background

#### Scenario: No off-brand blue remains
- **WHEN** the page HTML is inspected
- **THEN** no class from the Tailwind `sky` palette is present

### Requirement: Official accounts
The page SHALL list, in the footer, the project's official accounts as inline text links, stating that they are the only official accounts of NutriChollos: X at `https://x.com/nutrichollos`, Telegram at `https://t.me/NutriChollos` and TikTok at `https://www.tiktok.com/@nutrichollos_tracker`. Each link SHALL open in a new browsing context with `rel` including `me`, `noopener` and `noreferrer`, and its accessible name SHALL include the platform, the handle and that it opens in a new window. The page SHALL NOT link to, name or mention any third-party account using a similar name, in particular the TikTok profile `@nutrichollos`. The set of URLs in this list SHALL be identical to the `sameAs` set of the `Organization` structured data node.

#### Scenario: Official accounts are listed in the footer
- **WHEN** the footer is read
- **THEN** it names X, Telegram and TikTok with their handles, links each to its official URL, and states that there are no other official accounts

#### Scenario: Third-party profile is never linked
- **WHEN** every `href` and every structured data value in the page is inspected
- **THEN** none points to `https://www.tiktok.com/@nutrichollos` or any other TikTok profile than `@nutrichollos_tracker`

#### Scenario: Visible list matches structured data
- **WHEN** the footer links are compared with the `Organization` node's `sameAs`
- **THEN** both contain the same three URLs

#### Scenario: Links leave the consent flow untouched
- **WHEN** a visitor who has rejected or not answered the consent banner activates an official account link
- **THEN** the profile opens in a new browsing context, `window.opener` is null, and no cookie or analytics request is made

### Requirement: Price table legend
The page SHALL display a legend directly after the price table and before the suggestion section, explaining the row states and the price range indicator of the price table. The legend SHALL NOT be placed between the header and the price table.

The legend SHALL describe four row states, each with a colour swatch matching the price table and a text label, so that meaning does not depend on colour alone:
- dark green (`#93c47d`): the product is at its recorded minimum;
- light green (`#d9ead3`): cheap compared with its own history;
- white: usual price, not enough history, or no price changes;
- grey with struck-through text: not available at the shop, showing the last known data.

The legend SHALL explain that the range column reads `minimum [·●········] maximum` of the prices recorded for that product, that the dot marks where the current price falls within that range, and that a dot on the left means the current price is close to its recorded minimum. It SHALL note that the indicator is relative to that product's own history, so with little history or a narrow range it carries little information.

When the generator's row colours or the range format change, the legend SHALL be updated in the same change.

#### Scenario: Legend follows the price table
- **WHEN** the page HTML is inspected
- **THEN** the legend appears after the price table and before the suggestion section, and nothing new appears between `</header>` and the price table

#### Scenario: Row states are explained without relying on colour
- **WHEN** the legend is read with colours disabled
- **THEN** each of the four row states is still identifiable by its text label, and the not-available state is shown with struck-through sample text

#### Scenario: Swatches match the table
- **WHEN** the swatch colours are compared with the row background colours used by the price table
- **THEN** they match for dark green, light green and the not-available grey

#### Scenario: Range indicator is explained
- **WHEN** the legend's range explanation is read
- **THEN** it states that the bounds are the recorded minimum and maximum, that the dot is the current price, that left means close to the recorded minimum, and that the reading is relative to the product's own history

#### Scenario: Legend text is legible
- **WHEN** the contrast of the legend text against its background is measured
- **THEN** it is at least 4.5:1

### Requirement: Price table in served HTML
The served page SHALL contain the price table as a semantic HTML `<table>`, present in the initial HTML response without executing JavaScript. The page SHALL NOT embed the published sheet in an iframe and SHALL NOT request it from the visitor's browser.

The table SHALL show every product of the published sheet's prices tab, with these nine columns: shop, product, price range, current price, unit price, weekly variation, rating, date of the minimum and availability. Its `<caption>` SHALL show the sheet's last update date and time. The sheet SHALL have a tenth and last column, "Tipo", which is not shown in the table. Any other set of headings SHALL stop the build. The unit price column SHALL be headed "Precio por cantidad", which is also the label of that value on narrow screens. Column headings SHALL be `<th scope="col">` and each product name SHALL be a `<th scope="row">`. A product whose sheet entry has a valid HTTPS link SHALL link directly to that shop URL, without a Google redirect, opening in a new browsing context with `rel="noopener noreferrer"`.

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

#### Scenario: Unexpected format is rejected
- **WHEN** the sheet lacks "Tipo" or its fifth heading is not "Precio por cantidad"
- **THEN** the build fails and the last valid version stays online

### Requirement: Price table generation and publication
An automated workflow SHALL read the published sheet, generate the page and publish it to GitHub Pages at least once a day, on every push to `main` and on manual request. The published sheet SHALL be the only source of the table's data. The workflow SHALL NOT commit to the repository.

Before publishing, the generator SHALL verify that the sheet was retrieved, that its nine column headings match the expected names and order, that its update date is readable, that it contains at least 10 products, and that every product has all its columns and a shop, a name and a current price. If any check fails, the run SHALL end in error without publishing, leaving the last valid version online.

The generator SHALL treat sheet content as untrusted text: it SHALL escape every value and SHALL NOT copy markup, styles or scripts from the published document. A missing or non-HTTPS link SHALL result in an unlinked product name. An unknown rating SHALL result in a white row and a warning in the run log.

The published site SHALL contain only the generated `index.html`, category pages and `sitemap.xml` and an explicit list of public static assets.

#### Scenario: Sheet changes reach the page
- **WHEN** a product is added, removed or repriced in the sheet and the workflow then succeeds
- **THEN** the live page shows the change without any edit to the repository

#### Scenario: Sheet cannot be read
- **WHEN** Google does not return the published sheet after the allowed retries
- **THEN** the run fails, nothing is published, and the live page keeps the last valid table

#### Scenario: Sheet structure is unexpected
- **WHEN** a column is renamed, moved or removed, or fewer than 10 products are found
- **THEN** the run fails with a message naming the failed check, and nothing is published

#### Scenario: Markup in a cell is inert
- **WHEN** a cell contains text such as `<script>alert(1)</script>`
- **THEN** the page shows it as literal text and executes nothing

#### Scenario: Pull requests do not publish
- **WHEN** a pull request is opened or updated
- **THEN** the generator's tests run against a fixed copy of the sheet and nothing is published

#### Scenario: Internal files are not served
- **WHEN** the contents of the published site are listed
- **THEN** they include no `openspec/` files, generator code or tests

### Requirement: Price table filters
The page SHALL show, above the price table, three filters that can be combined: type (all, protein, creatine, other), shop (all, or one of the shops in the sheet) and "Solo chollos". Without saved filters, no filter SHALL be active and every product SHALL be visible.

A product's type SHALL be the one in the sheet's "Tipo" column: "Proteína", "Creatina" or "Otros". Any other value SHALL count as other and SHALL raise a warning in the build. The page SHALL NOT show that column. "Solo chollos" SHALL keep only available products rated "En su mínimo registrado" or "Barato para su histórico".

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
