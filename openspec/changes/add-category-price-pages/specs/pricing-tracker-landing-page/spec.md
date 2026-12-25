## MODIFIED Requirements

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
