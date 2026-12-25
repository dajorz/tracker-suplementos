## MODIFIED Requirements

### Requirement: Static single-file landing page
The system SHALL provide a landing page whose entire markup and behaviour live in a single `index.html` file at the repository root, using semantic HTML5. Its styling SHALL come from `index.html` itself and from `tailwind.css`, a stylesheet committed at the repository root and served from this site's own origin, containing the Tailwind CSS classes the page uses. The page SHALL NOT request any resource from a third party before the visitor accepts analytics cookies.

The only pre-deployment processing SHALL be the insertion of the generated price table into its marked region of `index.html`. `tailwind.css` SHALL be generated during development, and an automated check on pull requests SHALL fail when it does not match the classes in `index.html`. The repository MAY contain additional static sibling assets at the root that are served verbatim (such as a social sharing image, `robots.txt` and `sitemap.xml`).

#### Scenario: Source page is usable without generation
- **WHEN** `index.html` is opened from the repository without running the generator
- **THEN** the page renders fully styled, displays all sections, and shows a link to the published sheet in place of the price table

#### Scenario: Sibling assets require no processing
- **WHEN** the repository root is inspected
- **THEN** every file other than `index.html` that the deployed site depends on is a static asset committed in its final served form, and the only build script is the price table generator

#### Scenario: All markup and behaviour stay in one file
- **WHEN** `index.html` is inspected
- **THEN** its only stylesheet reference is `tailwind.css`, and it references no external script file in its markup

#### Scenario: No third-party requests before consent
- **WHEN** a visitor without a stored consent choice loads the page and does not accept analytics cookies
- **THEN** every request made by the page goes to this site's own origin

#### Scenario: Outdated stylesheet is detected
- **WHEN** a pull request adds a Tailwind class to `index.html` without regenerating `tailwind.css`
- **THEN** the pull request check fails
