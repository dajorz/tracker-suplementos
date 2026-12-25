"""Build the published site: insert the prices into index.html and the category pages as real HTML.

Usage:
    python scripts/build_site.py [--output _site] [--source saved-pubhtml.html]

The published Google Sheet is the only source of data. If anything about it looks
wrong, the build fails before writing, so the last valid version stays online.
Standard library only.
"""

import argparse
import re
import shutil
import sys
import time
import urllib.request
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent.parent

SHEET_URL = (
    "https://docs.google.com/spreadsheets/d/e/"
    "2PACX-1vS4kFZXNEAWRMb34W3yZiF3HItRKxUTmHtrLlq0wyfGXUSEwm7NrtQgKoQPmC2zhyKAbnz5Li6JGSY3"
    "/pubhtml?gid=0&single=true&widget=false&headers=false&chrome=false"
)

# Everything the site serves besides sitemap.xml and the HTML pages, which are generated. Files not listed here are not published.
STATIC_FILES = (
    "tailwind.css",
    "llms.txt",
    "robots.txt",
    "favicon-v1.png",
    "apple-touch-icon-v1.png",
    "og-image-v1.png",
)

START_MARKER = "<!-- price-table:start -->"
END_MARKER = "<!-- price-table:end -->"

HEADINGS = (
    "Tienda",
    "Producto",
    "Rango de precios",
    "Precio actual",
    "Precio por cantidad",
    "Variación semanal",
    "Valoración",
    "Fecha del mínimo",
    "Disponibilidad (fecha del dato)",
    "Tipo",
)
SHOP, PRODUCT, RANGE, PRICE, UNIT_PRICE, _, RATING, MINIMUM_DATE, AVAILABILITY, TYPE = range(len(HEADINGS))

# CSS class per rating, listed in the order the page shows them: best deals first.
# The colours live in index.html, next to the legend that explains them and this order.
RATING_CLASSES = {
    "En su mínimo registrado": "is-minimum",
    "Barato para su histórico": "is-cheap",
    "En su precio habitual": "",
    "Sin cambios de precio": "",
    "Sin histórico suficiente": "",
    "Caro para su histórico": "",
    "En su máximo registrado": "",
}
RATING_ORDER = tuple(RATING_CLASSES)
UNKNOWN_RATING_RANK = RATING_ORDER.index("Sin histórico suficiente")

NO_VALUE = "—"  # What the sheet shows in a cell without data.

# Filter options: the row's data-type value and the text of its tab, which is also the sheet's
# «Tipo» value, in the order shown.
PRODUCT_TYPES = {"protein": "Proteína", "creatine": "Creatina", "other": "Otros"}



@dataclass(frozen=True)
class Category:
    """A page with the products of one type, sorted by unit price. Its source is <slug>/index.html."""

    slug: str
    product_type: str  # Key of PRODUCT_TYPES.
    unit: str  # As the sheet writes it.
    unit_label: str
    # Name and pattern of the groups compared in the page. The sheet has no such column, so they come
    # from the product name: the first match wins, and a product without one is only in the table.
    groups: tuple[tuple[str, str], ...]
    summary: str  # Start of the page's first sentence.
    summary_group: str | None = None  # Group the first sentence is about; None means every product.


CATEGORIES = (
    Category(
        slug="creatina",
        product_type="creatine",
        unit="€/kg",
        unit_label="€/kg",
        groups=(("Creapure®", "creapure"), ("Monohidrato sin sello Creapure®", "monohidrato|micron")),
        summary="La creatina más barata hoy por kilo es",
    ),
    Category(
        slug="proteina",
        product_type="protein",
        unit="€/100 g prot.",
        unit_label="€/100 g de proteína",
        groups=(("Vegetal", "soja|guisante|vegan|vegetal"), ("Caseína", "case[ií]n"), ("Whey", "whey|suero|evolate")),
        summary="La proteína whey más barata hoy es",
        summary_group="Whey",
    ),
)

MIN_PRODUCTS = 10  # Detects a truncated sheet without blocking normal additions and removals.
FETCH_ATTEMPTS = 3
FETCH_TIMEOUT_SECONDS = 30
RETRY_DELAY_SECONDS = 10


class BuildError(Exception):
    """The site cannot be built safely, so nothing must be published."""


@dataclass(frozen=True)
class Cell:
    text: str
    link: str | None = None


@dataclass(frozen=True)
class PriceSheet:
    updated: str
    updated_on: date
    products: list[list[Cell]]


class _SheetParser(HTMLParser):
    """Collects the text and first link of every <td> in the published table."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: list[list[Cell]] = []
        self._in_table = False
        self._text: list[str] | None = None
        self._link: str | None = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "table" and "waffle" in (attributes.get("class") or "").split():
            self._in_table = True
        elif not self._in_table:
            return
        elif tag == "tr":
            self.rows.append([])
        elif tag == "td":
            self._text, self._link = [], None
        elif tag == "br" and self._text is not None:
            self._text.append(" ")
        elif tag == "a" and self._text is not None and self._link is None:
            self._link = attributes.get("href")

    def handle_endtag(self, tag):
        if tag == "table":
            self._in_table = False
        elif tag == "td" and self._text is not None:
            text = " ".join("".join(self._text).split())
            if self.rows:
                self.rows[-1].append(Cell(text, shop_url(self._link)))
            self._text = None

    def handle_data(self, data):
        if self._text is not None:
            self._text.append(data)


def shop_url(href: str | None) -> str | None:
    """Unwrap Google's redirect and return the target only if it is an HTTPS URL."""
    try:
        parts = urlsplit(href or "")
        if parts.hostname in ("google.com", "www.google.com") and parts.path == "/url":
            href = parse_qs(parts.query).get("q", [""])[0]
            parts = urlsplit(href)
        return href if parts.scheme == "https" and parts.hostname else None
    except ValueError:
        return None


def fetch_sheet(url: str = SHEET_URL) -> str:
    error: Exception | None = None
    for attempt in range(FETCH_ATTEMPTS):
        if attempt:
            time.sleep(RETRY_DELAY_SECONDS)
        try:
            with urllib.request.urlopen(url, timeout=FETCH_TIMEOUT_SECONDS) as response:
                if response.status != 200:
                    raise BuildError(f"HTTP {response.status}")
                if response.headers.get_content_type() != "text/html":
                    raise BuildError(f"unexpected type {response.headers.get_content_type()}")
                return response.read().decode("utf-8")
        except (OSError, ValueError, BuildError) as caught:
            error = caught
    raise BuildError(f"Could not read the published sheet after {FETCH_ATTEMPTS} attempts: {error}")


def parse_sheet(html: str) -> PriceSheet:
    parser = _SheetParser()
    parser.feed(html)
    parser.close()
    rows = [row for row in parser.rows if any(cell.text for cell in row)]
    if len(rows) < 2:
        raise BuildError("The published sheet does not contain the price table.")

    title, headings, *products = rows

    updated = title[0].text
    match = re.search(r"Última actualización: (\d{2}/\d{2}/\d{4} \d{1,2}:\d{2})", updated)
    try:
        updated_on = datetime.strptime(match[1] if match else "", "%d/%m/%Y %H:%M").date()
    except ValueError:
        raise BuildError(f"The update date is missing or unreadable: {updated!r}") from None

    found = tuple(cell.text for cell in headings)
    if found != HEADINGS:
        raise BuildError(f"Unexpected column headings: {found}")

    if len(products) < MIN_PRODUCTS:
        raise BuildError(f"Only {len(products)} products found; expected at least {MIN_PRODUCTS}.")

    for number, row in enumerate(products, start=1):
        if len(row) != len(HEADINGS):
            raise BuildError(f"Product {number} has {len(row)} columns instead of {len(HEADINGS)}.")
        for column in (SHOP, PRODUCT, PRICE):
            if not row[column].text:
                raise BuildError(f"Product {number} has no value for {HEADINGS[column]!r}.")

    return PriceSheet(updated, updated_on, products)


def is_unavailable(row: list[Cell]) -> bool:
    return row[AVAILABILITY].text.startswith("No disponible")


def deal_rank(row: list[Cell]) -> int:
    """Sort key: best deals first, unavailable products last."""
    if is_unavailable(row):
        return len(RATING_ORDER)
    rating = row[RATING].text
    return RATING_ORDER.index(rating) if rating in RATING_CLASSES else UNKNOWN_RATING_RANK


def row_class(row: list[Cell]) -> str:
    if is_unavailable(row):
        return "is-unavailable"
    rating = row[RATING].text
    if rating not in RATING_CLASSES:
        # "::warning::" makes GitHub Actions show the message on the run's summary page.
        print(f"::warning::Unknown rating {rating!r} for {row[PRODUCT].text!r}; shown as a white row.")
    return RATING_CLASSES.get(rating, "")


def product_type(row: list[Cell]) -> str:
    """Key of PRODUCT_TYPES. An unknown type counts as other."""
    return next((key for key, label in PRODUCT_TYPES.items() if label == row[TYPE].text), "other")


# The explicit ARIA roles keep the table semantics on narrow screens, where CSS lays rows out as cards.
def render_product(row: list[Cell]) -> str:
    if row[TYPE].text not in PRODUCT_TYPES.values():
        print(f"::warning::Unknown type {row[TYPE].text!r} for {row[PRODUCT].text!r}; filtered as «Otros».")
    cells = []
    for column, cell in enumerate(row[:TYPE]):  # The type only feeds the filter.
        text = escape(cell.text)
        if column != PRODUCT:
            empty = ' class="is-empty"' if cell.text in ("", NO_VALUE) else ""
            cells.append(f'<td role="cell"{empty}>{text}</td>')
            continue
        if cell.link:
            text = f'<a href="{escape(cell.link)}" target="_blank" rel="noopener noreferrer">{text}</a>'
        cells.append(f'<th scope="row" role="rowheader">{text}</th>')
    css_class = row_class(row)
    class_attribute = f' class="{css_class}"' if css_class else ""
    data = f'data-type="{product_type(row)}" data-shop="{escape(row[SHOP].text)}"'
    return f'            <tr role="row"{class_attribute} {data}>{"".join(cells)}</tr>'


def render_filters(products: list[list[Cell]]) -> str:
    """Render the filter bar. The script in index.html applies it and updates the counts."""
    counts = Counter(product_type(row) for row in products)
    types = [("", "Todos", len(products))]
    types += [(key, label, counts[key]) for key, label in PRODUCT_TYPES.items()]
    tabs = "".join(
        f'<label class="price-tab"><input type="radio" name="filter-type" value="{value}"'
        f'{"" if value else " checked"}><span>{label} <b>{count}</b></span></label>'
        for value, label, count in types
    )
    shops = "".join(
        f'<option value="{escape(shop)}">{escape(shop)}</option>'
        for shop in dict.fromkeys(row[SHOP].text for row in products)
    )
    return "\n".join(
        [
            '<form id="price-filters" class="price-filters" aria-label="Filtrar la tabla de precios">',
            '        <div class="price-filters-bar">',
            f'          <div class="price-tabs" role="radiogroup" aria-label="Tipo de producto">{tabs}</div>',
            '          <div class="price-filters-extra">',
            '            <select name="filter-shop" aria-label="Tienda">'
            f'<option value="">Todas las tiendas</option>{shops}</select>',
            '            <label class="price-toggle"><input type="checkbox" name="filter-deals">Solo chollos</label>',
            "          </div>",
            "        </div>",
            '        <div class="price-filters-result">',
            '          <p id="price-filters-status" role="status"></p>',
            '          <button type="reset" id="price-filters-clear" hidden>Quitar filtros</button>',
            "        </div>",
            "      </form>",
        ]
    )


def render_table(sheet: PriceSheet, products: list[list[Cell]] | None = None) -> str:
    """Render `products` in the given order, or the whole sheet with the best deals first."""
    if products is None:
        # sorted() is stable, so products with the same rating keep the sheet's order.
        products = sorted(sheet.products, key=deal_rank)
    headings = "".join(f'<th scope="col" role="columnheader">{escape(heading)}</th>' for heading in HEADINGS[:TYPE])
    return "\n".join(
        [
            '<div class="price-table-scroll" role="region" aria-label="Tabla de precios" tabindex="0">',
            '        <table class="price-table" role="table">',
            f"          <caption><span>{escape(sheet.updated)}</span></caption>",
            f'          <thead role="rowgroup"><tr role="row">{headings}</tr></thead>',
            '          <tbody role="rowgroup">',
            *(render_product(row) for row in products),
            "          </tbody>",
            "        </table>",
            "      </div>",
        ]
    )


def insert_table(page: str, table: str) -> str:
    if page.count(START_MARKER) != 1 or page.count(END_MARKER) != 1:
        raise BuildError("index.html must contain exactly one pair of price-table markers.")
    before, rest = page.split(START_MARKER)
    if END_MARKER not in rest:
        raise BuildError("The price-table markers in index.html are in the wrong order.")
    after = rest.split(END_MARKER)[1]
    return f"{before}{START_MARKER}\n      {table}\n      {END_MARKER}{after}"


def unit_price(row: list[Cell], unit: str) -> float | None:
    """Price per `unit`, or None if the sheet has none (capsules, for example)."""
    match = re.match(rf"([\d.]+,\d+) {re.escape(unit)}(?!\S)", row[UNIT_PRICE].text)
    return float(match[1].replace(".", "").replace(",", ".")) if match else None


def category_products(sheet: PriceSheet, category: Category) -> list[list[Cell]]:
    """The category's products: cheapest per unit first, then those without unit price, then unavailable."""

    def key(row):
        price = unit_price(row, category.unit)
        return is_unavailable(row), price is None, price or 0

    return sorted((row for row in sheet.products if product_type(row) == category.product_type), key=key)


def product_group(row: list[Cell], category: Category) -> str | None:
    return next((name for name, pattern in category.groups if re.search(pattern, row[PRODUCT].text, re.I)), None)


def describe_offer(row: list[Cell], category: Category) -> str:
    name = escape(row[PRODUCT].text)
    if row[PRODUCT].link:
        name = f'<a href="{escape(row[PRODUCT].link)}" target="_blank" rel="noopener noreferrer" class="underline underline-offset-2">{name}</a>'
    price = row[UNIT_PRICE].text.split(" ")[0]
    return f"{name} de {escape(row[SHOP].text)}, a <strong>{price} {category.unit_label}</strong>"


def describe_price(row: list[Cell]) -> str:
    """Put the price in context: the cheapest product may still be expensive for its own history."""
    price, rating = escape(row[PRICE].text), row[RATING].text
    if rating == "En su mínimo registrado":
        return f"Cuesta {price}, su mínimo registrado."
    text = f"Cuesta {price}"
    if rating not in ("", NO_VALUE):
        text += f" (valoración: «{escape(rating[0].lower() + rating[1:])}»)"
    minimum = re.match(r"([\d.,]+ €) \[", row[RANGE].text)
    if minimum:
        text += f"; su mínimo registrado es {minimum[1]}"
        if row[MINIMUM_DATE].text not in ("", NO_VALUE):
            text += f", del {escape(row[MINIMUM_DATE].text)}"
    return f"{text}."


def render_category(template: str, home: str, sheet: PriceSheet, category: Category) -> str:
    """Fill the comments of a category page with the blocks of index.html and the sheet's data."""
    products = category_products(sheet, category)
    # Already sorted, so the first product of any selection is its cheapest one.
    offers = [row for row in products if not is_unavailable(row) and unit_price(row, category.unit) is not None]
    cheapest = {}
    for row in offers:
        cheapest.setdefault(product_group(row, category), row)
    cheapest.pop(None, None)

    updated = f"Actualizado el {sheet.updated_on:%d/%m/%Y}."
    lead = cheapest.get(category.summary_group) if category.summary_group else next(iter(offers), None)
    if lead:
        summary = f"{category.summary} {describe_offer(lead, category)}. {updated} {describe_price(lead)}"
        if offers[0] is not lead:
            summary += f" Contando todos los tipos, la más barata es {describe_offer(offers[0], category)}."
    else:
        print(f"::warning::No available product to open the page {category.slug}/.")
        summary = f"Ahora mismo no hay ningún producto disponible que destacar. {updated}"
    # dict order: cheapest group first.
    groups = "".join(f"<li><strong>{name}:</strong> {describe_offer(row, category)}</li>" for name, row in cheapest.items())

    # Tailwind only sees the HTML pages: use here only classes that one of them already uses.
    blocks = {
        "category:summary": f'<p class="mt-1.5 max-w-4xl text-slate-700">{summary}</p>',
        "category:table": render_table(sheet, products),
        "category:groups": f'<ul class="mt-2">{groups}</ul>' if groups else "<p>Sin datos hoy.</p>",
    }
    for name, content in re.findall(r"<!-- (shared:\w+):start -->\s*(.*?)\s*<!-- \1:end -->", home, re.S):
        blocks[name] = content

    def fill(match):
        if match[1] not in blocks:
            raise BuildError(f"{category.slug}/index.html uses an unknown block: {match[1]}")
        return blocks[match[1]]

    return re.sub(r"<!-- ((?:shared|category):\w+) -->", fill, template)


def add_lastmod(sitemap: str, updated_on: date) -> str:
    """Date every URL in the sitemap with the day of the sheet's last update."""
    if "</loc>" not in sitemap or "<lastmod>" in sitemap:
        raise BuildError("sitemap.xml must contain at least one URL and no lastmod.")
    return sitemap.replace("</loc>", f"</loc>\n    <lastmod>{updated_on.isoformat()}</lastmod>")


def build(sheet_html: str, output: Path, root: Path = ROOT) -> int:
    """Write the site to `output` and return the number of products."""
    sheet = parse_sheet(sheet_html)
    content = f"{render_filters(sheet.products)}\n      {render_table(sheet)}"
    home = (root / "index.html").read_text(encoding="utf-8")
    pages = {"index.html": insert_table(home, content)}
    for category in CATEGORIES:
        path = f"{category.slug}/index.html"
        pages[path] = render_category((root / path).read_text(encoding="utf-8"), home, sheet, category)
    sitemap = add_lastmod((root / "sitemap.xml").read_text(encoding="utf-8"), sheet.updated_on)
    missing = [name for name in STATIC_FILES if not (root / name).is_file()]
    if missing:
        raise BuildError(f"Missing public files: {', '.join(missing)}")

    output.mkdir(parents=True, exist_ok=True)
    for path, page in pages.items():
        (output / path).parent.mkdir(exist_ok=True)
        (output / path).write_text(page, encoding="utf-8", newline="\n")
    (output / "sitemap.xml").write_text(sitemap, encoding="utf-8", newline="\n")
    for name in STATIC_FILES:
        shutil.copyfile(root / name, output / name)
    return len(sheet.products)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the site with the current price table.")
    parser.add_argument("--output", type=Path, default=ROOT / "_site")
    parser.add_argument("--source", type=Path, help="read a saved copy of the sheet instead of downloading it")
    arguments = parser.parse_args()
    try:
        html = arguments.source.read_text(encoding="utf-8") if arguments.source else fetch_sheet()
        count = build(html, arguments.output)
    except (BuildError, OSError) as error:
        print(f"::error::{error}")
        return 1
    print(f"Built {arguments.output} with {count} products.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
