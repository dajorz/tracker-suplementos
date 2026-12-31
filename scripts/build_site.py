"""Build the published site: insert the prices into index.html, the category pages and the product pages as real HTML.

Usage:
    python scripts/build_site.py [--output _site] [--source saved-pubhtml.html | --sheet-date YYYY-MM-DD] [--media product-media]

The published Google Sheet is the only source of prices. The product-media branch says which products
have a page and holds their charts. If anything about either looks wrong, the build fails before
writing, so the last valid version stays online.
Standard library only.
"""

import argparse
import json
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
SITE_URL = "https://nutrichollos.es/"
MEDIA_DIR = ROOT / "product-media"  # Checkout of the branch with the same name.

SHEET_URL = (
    "https://docs.google.com/spreadsheets/d/e/"
    "2PACX-1vS4kFZXNEAWRMb34W3yZiF3HItRKxUTmHtrLlq0wyfGXUSEwm7NrtQgKoQPmC2zhyKAbnz5Li6JGSY3"
    "/pubhtml?gid=0&single=true&widget=false&headers=false&chrome=false"
)

# Page that GitHub Pages serves, at the requested URL, for any address that does not exist.
NOT_FOUND_PAGE = "404.html"

# Everything the site serves besides sitemap.xml, the HTML pages and the product charts. Files not listed here are not published.
STATIC_FILES = (
    "tailwind.css",
    "llms.txt",
    "robots.txt",
    "favicon-v1.png",
    "apple-touch-icon-v1.png",
    "og-image-v2.png",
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
SHOP, PRODUCT, RANGE, PRICE, UNIT_PRICE, CHANGE, RATING, MINIMUM_DATE, AVAILABILITY, TYPE = range(len(HEADINGS))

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
    noun: str  # Singular; the plural adds an "s". Feminine in both categories.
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
        noun="creatina",
        groups=(("Creapure®", "creapure"), ("Monohidrato sin sello Creapure®", "monohidrato|micron")),
        summary="La creatina más barata hoy por kilo es",
    ),
    Category(
        slug="proteina",
        product_type="protein",
        unit="€/100 g prot.",
        unit_label="€/100 g de proteína",
        noun="proteína",
        groups=(("Vegetal", "soja|guisante|vegan|vegetal"), ("Caseína", "case[ií]n"), ("Whey", "whey|suero|evolate")),
        summary="La proteína whey más barata hoy es",
        summary_group="Whey",
    ),
)

# Source of every product page, published as producto/<slug>/index.html.
PRODUCT_TEMPLATE = "producto/index.html"

MAX_TITLE_LENGTH = 60  # Longer product titles go without the brand.

RELATED_PRODUCTS = 5  # Links to other products in each product page.

MIN_PRODUCTS = 10  # Detects a truncated sheet without blocking normal additions and removals.
FETCH_ATTEMPTS = 3
FETCH_TIMEOUT_SECONDS = 30
RETRY_DELAY_SECONDS = 10
# Google can serve the previous copy for some minutes after the tracker updates the sheet.
SHEET_WAIT_SECONDS = 8 * 60
SHEET_POLL_SECONDS = 30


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


@dataclass(frozen=True)
class ProductPage:
    """An entry of products.json. `shop` and `product` are the exact texts of the sheet."""

    slug: str
    shop: str
    product: str
    chart: Path
    chart_size: tuple[int, int]

    @property
    def path(self) -> str:
        return f"producto/{self.slug}/"


# Pages by the shop and product texts of their row.
ProductPages = dict[tuple[str, str], ProductPage]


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


def wait_for_sheet(expected: date) -> str:
    """Download the sheet until its update date is the expected one or later."""
    deadline = time.monotonic() + SHEET_WAIT_SECONDS
    while True:
        html = fetch_sheet()
        updated_on = parse_sheet(html).updated_on
        if updated_on >= expected:
            return html
        if time.monotonic() + SHEET_POLL_SECONDS > deadline:
            raise BuildError(f"The published sheet is still from {updated_on}; expected {expected}.")
        print(f"The published sheet is from {updated_on}; waiting for {expected}.", flush=True)
        time.sleep(SHEET_POLL_SECONDS)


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


def png_size(path: Path) -> tuple[int, int]:
    """Width and height of a PNG, checking that the file is complete."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR" or data[-8:-4] != b"IEND":
        raise BuildError(f"{path.name} is not a valid PNG.")
    return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")


def load_product_pages(media: Path) -> ProductPages:
    """Read products.json and check the chart of every product. The tracker decides who is listed."""
    try:
        entries = json.loads((media / "products.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise BuildError(f"Could not read products.json of the product-media branch: {error}") from None
    if not isinstance(entries, list) or not entries:
        raise BuildError("products.json must be a list with at least one product.")

    pages: ProductPages = {}
    slugs = set()
    for entry in entries:
        values = [entry.get(key) for key in ("slug", "shop", "product")] if isinstance(entry, dict) else []
        if not values or not all(isinstance(value, str) and value for value in values):
            raise BuildError(f"products.json has an entry without slug, shop or product: {entry!r}")
        slug, shop, product = values
        if not re.fullmatch(r"[a-z0-9-]+", slug):
            raise BuildError(f"products.json has an invalid slug: {slug!r}")
        if slug in slugs or (shop, product) in pages:
            raise BuildError(f"products.json repeats a product: {slug!r}")
        chart = media / f"{slug}.png"
        if not chart.is_file():
            raise BuildError(f"The chart of {product!r} is missing: {chart.name}")
        slugs.add(slug)
        pages[shop, product] = ProductPage(slug, shop, product, chart, png_size(chart))
    return pages


def product_key(row: list[Cell]) -> tuple[str, str]:
    return row[SHOP].text, row[PRODUCT].text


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


CHART_ICON = (
    '<svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.75"'
    ' stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 2v12h12M5 10l3-3 2 2 4-5"/></svg>'
)


def render_range(text: str, page: ProductPage | None, root_url: str) -> str:
    """Render the recorded range, which CSS draws as a bar, linked to the product's chart if it has one."""
    content = escape(text)
    match = re.fullmatch(r"([\d.,]+ €) (\[([·●]+)\]) ([\d.,]+ €)", text)
    if match and "●" in match[3]:
        position = round(100 * match[3].index("●") / max(len(match[3]) - 1, 1))
        content = (
            f'<span>{match[1]}</span> <span class="price-bar" style="--position: {position}%">{match[2]}</span>'
            f" <span>{match[4]}</span>"
        )
    if not page:
        return f'<span class="price-range">{content}</span>'
    if text in ("", NO_VALUE):  # The price has never changed.
        text = content = "Ver gráfico"
    label = f"{escape(text)}, histórico de {escape(page.product)}"
    return (
        f'<a class="price-range" href="{root_url}{page.path}" title="Ver gráfico de precios" aria-label="{label}">'
        f"{content}{CHART_ICON}</a>"
    )


def is_routine(column: int, text: str, updated: str) -> bool:
    """Whether the value is the expected one, so the page can play it down: no change, or available today."""
    if column == CHANGE:
        return re.match(r"[+-]?0,00 €", text) is not None
    if column == AVAILABILITY and text.startswith("Disponible"):
        date = re.search(r"\d{2}/\d{2}/\d{4}", text)
        return date is None or date[0] in updated
    return False


# The explicit ARIA roles keep the table semantics, because CSS lays the rows out as grids.
def render_product(
    row: list[Cell], pages: ProductPages | None = None, root_url: str = "", updated: str = ""
) -> str:
    """Render a table row. `root_url` is the relative URL from the page to the home page."""
    if row[TYPE].text not in PRODUCT_TYPES.values():
        print(f"::warning::Unknown type {row[TYPE].text!r} for {row[PRODUCT].text!r}; filtered as «Otros».")
    page = (pages or {}).get(product_key(row))
    cells = []
    for column, cell in enumerate(row[:TYPE]):  # The type only feeds the filter.
        text = escape(cell.text)
        if column == PRODUCT:
            if cell.link:
                text = f'<a href="{escape(cell.link)}" target="_blank" rel="noopener noreferrer">{text}</a>'
            cells.append(f'<th scope="row" role="rowheader">{text}</th>')
            continue
        cell_class = ""
        if cell.text in ("", NO_VALUE) and not (column == RANGE and page):
            cell_class = ' class="is-empty"'
        elif is_routine(column, cell.text, updated):
            cell_class = ' class="is-routine"'
        if column == RANGE:
            text = render_range(cell.text, page, root_url)
        elif column in (UNIT_PRICE, CHANGE):
            text = re.sub(r" (\(.*\))$", r' <span class="is-detail">\1</span>', text)
        elif column == RATING:
            text = f"<span>{text}</span>"
        cells.append(f'<td role="cell"{cell_class}>{text}</td>')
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


def render_table(
    sheet: PriceSheet,
    products: list[list[Cell]] | None = None,
    pages: ProductPages | None = None,
    root_url: str = "",
) -> str:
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
            *(render_product(row, pages, root_url, sheet.updated) for row in products),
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


def fill_template(template: str, home: str, blocks: dict[str, str], path: str) -> str:
    """Replace the comments of a page with `blocks` and the shared blocks of index.html."""
    shared = dict(re.findall(r"<!-- (shared:\w+):start -->\s*(.*?)\s*<!-- \1:end -->", home, re.S))
    blocks = {**blocks, **shared}

    def fill(match):
        if match[1] not in blocks:
            raise BuildError(f"{path} uses an unknown block: {match[1]}")
        return blocks[match[1]]

    return re.sub(r"<!-- ((?:shared|category|product):\w+) -->", fill, template)


def render_category(
    template: str, home: str, sheet: PriceSheet, category: Category, pages: ProductPages | None = None
) -> str:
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
        "category:table": render_table(sheet, products, pages, "../"),
        "category:groups": f'<ul class="mt-2">{groups}</ul>' if groups else "<p>Sin datos hoy.</p>",
    }
    return fill_template(template, home, blocks, f"{category.slug}/index.html")


def recorded_range(row: list[Cell]) -> tuple[str, str]:
    """Recorded minimum and maximum, as the sheet writes them."""
    match = re.fullmatch(r"([\d.,]+ €) \[[·●]+\] ([\d.,]+ €)", row[RANGE].text)
    if match:
        return match[1], match[2]
    if row[RATING].text == "Sin cambios de precio":  # The sheet leaves the range empty: both are the current price.
        return row[PRICE].text, row[PRICE].text
    print(f"::warning::No recorded range for {row[PRODUCT].text!r}: {row[RANGE].text!r}")
    return NO_VALUE, NO_VALUE


def euros(text: str) -> float | None:
    match = re.fullmatch(r"([\d.]+,\d+) €", text)
    return float(match[1].replace(".", "").replace(",", ".")) if match else None


def percent(ratio: float) -> str:
    return f"un {ratio:.0%}".replace("%", " %") if ratio >= 0.01 else "menos de un 1 %"


def product_link(row: list[Cell], pages: ProductPages) -> str:
    """Name and shop of a product, linked to its page if it has one. Only for product pages."""
    name = f"{escape(row[PRODUCT].text)} de {escape(row[SHOP].text)}"
    page = pages.get(product_key(row))
    return f'<a href="../../{page.path}" class="underline underline-offset-2">{name}</a>' if page else name


def describe_history(row: list[Cell]) -> str:
    """Compare the price with the recorded minimum and maximum."""
    if row[RATING].text == "Sin cambios de precio":
        return "No hemos registrado ningún cambio de precio."
    minimum_text, maximum_text = recorded_range(row)
    price, minimum, maximum = euros(row[PRICE].text), euros(minimum_text), euros(maximum_text)
    if not price or not minimum or not maximum:
        return ""
    if price <= minimum:
        return f"Es su mínimo registrado, {percent(1 - price / maximum)} por debajo de su máximo ({maximum_text})."
    day = row[MINIMUM_DATE].text
    since = f", del {escape(day)}" if day not in ("", NO_VALUE) else ""
    text = f"Está {percent(price / minimum - 1)} por encima de su mínimo registrado ({minimum_text}{since})"
    if price >= maximum:
        return f"{text} y en su máximo registrado."
    return f"{text} y {percent(1 - price / maximum)} por debajo de su máximo ({maximum_text})."


def describe_rank(sheet: PriceSheet, row: list[Cell], category: Category, pages: ProductPages) -> str:
    """Compare the unit price with the available products of the same type."""
    price = unit_price(row, category.unit)
    if price is None or is_unavailable(row):
        return ""
    # Already sorted, so the first product of any selection is its cheapest one.
    offers = [
        other for other in category_products(sheet, category)
        if not is_unavailable(other) and unit_price(other, category.unit) is not None
    ]
    if len(offers) < 2:
        return ""
    rank = 1 + sum(unit_price(other, category.unit) < price for other in offers)
    others = f"las {len(offers)} {category.noun}s disponibles que comparamos por cantidad"
    position = f"es la más barata de {others}" if rank == 1 else f"puesto {rank} de {others}, de más barata a más cara"
    text = (
        f"Sale a <strong>{row[UNIT_PRICE].text.split(' ')[0]} {category.unit_label}</strong>:"
        f" {position}."
    )
    group = product_group(row, category)
    if rank == 1 or group is None:
        return text
    cheapest = next(other for other in offers if product_group(other, category) == group)
    if unit_price(cheapest, category.unit) == price:
        return f"{text} Dentro de su tipo ({group}), ninguna sale más barata."
    cheapest_price = cheapest[UNIT_PRICE].text.split(" ")[0]
    return (
        f"{text} La más barata de su tipo ({group}) es {product_link(cheapest, pages)},"
        f" a {cheapest_price} {category.unit_label}."
    )


def render_product_summary(
    sheet: PriceSheet, row: list[Cell], category: Category | None, pages: ProductPages
) -> str:
    name, shop, price = escape(row[PRODUCT].text), escape(row[SHOP].text), escape(row[PRICE].text)
    if is_unavailable(row):
        # The last price may be old, so it is not compared with anything.
        sentences = [f"{name} no está disponible ahora mismo en {shop}. Su último precio conocido es {price}."]
    else:
        sentences = [f"{name} cuesta <strong>{price}</strong> en {shop}.", describe_history(row)]
        if category:
            sentences.append(describe_rank(sheet, row, category, pages))
    return f'<p class="mt-1.5 text-slate-700 leading-relaxed">{" ".join(filter(None, sentences))}</p>'


def render_related(sheet: PriceSheet, row: list[Cell], category: Category | None, pages: ProductPages) -> str:
    """Link the available products next to this one: by unit price in a category, otherwise in the sheet's order."""
    if category:
        candidates = category_products(sheet, category)
    else:
        candidates = [other for other in sheet.products if product_type(other) == product_type(row)]
    candidates = [
        other for other in candidates
        if other is row or (not is_unavailable(other) and product_key(other) in pages)
    ]
    index = next(position for position, other in enumerate(candidates) if other is row)
    start = max(0, min(index - RELATED_PRODUCTS // 2, len(candidates) - RELATED_PRODUCTS - 1))
    related = [other for other in candidates[start : start + RELATED_PRODUCTS + 1] if other is not row]
    if not related:
        return ""

    items = []
    for other in related:
        text = f"{product_link(other, pages)}: {escape(other[PRICE].text)}"
        if category and unit_price(other, category.unit) is not None:
            text += f" ({other[UNIT_PRICE].text.split(' ')[0]} {category.unit_label})"
        items.append(f"<li>{text}</li>")
    if not category:
        heading = "Otros suplementos que seguimos"
    elif unit_price(row, category.unit) is None or is_unavailable(row):
        heading = f"Otras {category.noun}s que seguimos"
    else:
        heading = f"{category.noun.capitalize()}s con un precio por cantidad parecido"
    return (
        f'<h2 class="mt-8 text-xl font-semibold text-brand-navy">{heading}</h2>'
        f'\n      <ul class="mt-3 space-y-3 text-sm text-slate-700">{"".join(items)}</ul>'
    )


def page_title(page: ProductPage) -> str:
    title = f"{page.product} en {page.shop}: precio e histórico"
    branded = f"{title} | NutriChollos"
    return branded if len(branded) <= MAX_TITLE_LENGTH else title


def product_data(row: list[Cell], page: ProductPage) -> dict | None:
    """Product node with the shop's offer, or None if the price is unreadable. The seller is the shop, not this site."""
    price = euros(row[PRICE].text)
    if price is None:
        print(f"::warning::Unreadable price for {page.product!r}: {row[PRICE].text!r}; it has no Product markup.")
        return None
    offer = {
        "@type": "Offer",
        "price": f"{price:.2f}",
        "priceCurrency": "EUR",
        "availability": f"https://schema.org/{'OutOfStock' if is_unavailable(row) else 'InStock'}",
        "seller": {"@type": "Organization", "name": page.shop},
    }
    if row[PRODUCT].link:
        offer["url"] = row[PRODUCT].link
    return {"@type": "Product", "name": page.product, "url": f"{SITE_URL}{page.path}", "offers": offer}


def render_product_page(
    template: str,
    home: str,
    sheet: PriceSheet,
    row: list[Cell],
    page: ProductPage,
    pages: ProductPages | None = None,
) -> str:
    """Fill the product template. Every figure comes from the sheet; `pages` are the products that can be linked."""
    shop, product = escape(page.shop), escape(page.product)
    category = next((category for category in CATEGORIES if category.product_type == product_type(row)), None)
    url = f"{SITE_URL}{page.path}"

    minimum, maximum = recorded_range(row)
    if row[MINIMUM_DATE].text not in ("", NO_VALUE):
        minimum += f" ({row[MINIMUM_DATE].text})"
    figures = [
        ("Último precio conocido" if is_unavailable(row) else "Precio actual", row[PRICE].text),
        ("Precio por cantidad", row[UNIT_PRICE].text),
        ("Valoración", row[RATING].text),
        ("Mínimo registrado", minimum),
        ("Máximo registrado", maximum),
        ("Disponibilidad (fecha del dato)", row[AVAILABILITY].text),
    ]

    trail = [("NutriChollos", SITE_URL)]
    if category:
        trail.append((PRODUCT_TYPES[category.product_type], f"{SITE_URL}{category.slug}/"))
    trail.append((page.product, url))
    structured_data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "name": f"Precio de {page.product} en {page.shop}",
                "url": url,
                "inLanguage": "es-ES",
                "isPartOf": {"@id": f"{SITE_URL}#website"},
                "publisher": {"@id": f"{SITE_URL}#org"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": position, "name": name, "item": item}
                    for position, (name, item) in enumerate(trail, start=1)
                ],
            },
        ],
    }
    if product_node := product_data(row, page):
        structured_data["@graph"].append(product_node)

    # Tailwind only sees the HTML pages: use here only classes that one of them already uses.
    link_class = "inline-block py-1 font-medium text-brand-navy underline underline-offset-2"
    shop_link = ""
    if row[PRODUCT].link:
        shop_link = (
            f'<a href="{escape(row[PRODUCT].link)}" target="_blank" rel="noopener noreferrer" class="mt-4 inline-block'
            " rounded-full bg-brand-navy px-5 py-2.5 text-brand-lime font-medium hover:bg-brand-navy-hover"
            f' transition-colors">Ver en {shop}<span class="sr-only"> (se abre en una ventana nueva)</span></a>'
        )
    category_link = ""
    if category:
        name = PRODUCT_TYPES[category.product_type].lower()
        category_link = f' · <a href="../../{category.slug}/" class="{link_class}">Precio de la {name}</a>'

    width, height = page.chart_size
    chart_alt = f"Gráfico del precio de {product} en {shop} en los últimos 90 días"
    blocks = {
        "product:title": escape(page_title(page)),
        "product:name": product,
        "product:shop": shop,
        "product:url": url,
        # "<" is escaped so that no text can close the script element.
        "product:structured_data": json.dumps(structured_data, ensure_ascii=False, indent=2).replace("<", "\\u003c"),
        "product:updated": escape(sheet.updated),
        "product:summary": render_product_summary(sheet, row, category, pages or {}),
        "product:related": render_related(sheet, row, category, pages or {}),
        "product:figures": "".join(
            f"<div><dt>{label}</dt><dd>{escape(value)}</dd></div>"
            for label, value in figures
            if label != "Precio por cantidad" or value not in ("", NO_VALUE)
        ),
        "product:shop_link": shop_link,
        "product:chart": (
            f'<a href="{page.slug}.png"><img src="{page.slug}.png" width="{width}" height="{height}" class="w-full h-auto"'
            f' alt="{chart_alt}"></a>'
        ),
        # Apps cache shared images by URL: the date makes them fetch the new chart.
        "product:social_image": f"{url}{page.slug}.png?v={sheet.updated_on.isoformat()}",
        "product:chart_width": str(width),
        "product:chart_height": str(height),
        "product:chart_alt": chart_alt,
        "product:category_link": category_link,
    }
    return fill_template(template, home, blocks, PRODUCT_TEMPLATE)


def add_urls(sitemap: str, urls: list[str]) -> str:
    """Add the product pages, which only the build knows, to the ones listed in sitemap.xml."""
    if sitemap.count("</urlset>") != 1:
        raise BuildError("sitemap.xml must contain exactly one urlset.")
    entries = "".join(f"  <url>\n    <loc>{escape(url)}</loc>\n  </url>\n" for url in urls)
    return sitemap.replace("</urlset>", f"{entries}</urlset>")


def add_lastmod(sitemap: str, updated_on: date) -> str:
    """Date every URL in the sitemap with the day of the sheet's last update."""
    if "</loc>" not in sitemap or "<lastmod>" in sitemap:
        raise BuildError("sitemap.xml must contain at least one URL and no lastmod.")
    return sitemap.replace("</loc>", f"</loc>\n    <lastmod>{updated_on.isoformat()}</lastmod>")


def build(sheet_html: str, media: Path, output: Path, root: Path = ROOT) -> int:
    """Write the site to `output` and return the number of products."""
    sheet = parse_sheet(sheet_html)
    rows = {product_key(row): row for row in sheet.products}
    product_pages = {}
    for key, page in load_product_pages(media).items():
        if key in rows:
            product_pages[key] = page
        else:
            print(f"::warning::{page.product!r} of {page.shop} has a chart but is not in the sheet; it has no page.")

    content = f"{render_filters(sheet.products)}\n      {render_table(sheet, pages=product_pages)}"
    home = (root / "index.html").read_text(encoding="utf-8")
    pages = {"index.html": insert_table(home, content)}
    for category in CATEGORIES:
        path = f"{category.slug}/index.html"
        pages[path] = render_category((root / path).read_text(encoding="utf-8"), home, sheet, category, product_pages)
    pages[NOT_FOUND_PAGE] = fill_template((root / NOT_FOUND_PAGE).read_text(encoding="utf-8"), home, {}, NOT_FOUND_PAGE)
    template = (root / PRODUCT_TEMPLATE).read_text(encoding="utf-8")
    for key, page in product_pages.items():
        pages[f"{page.path}index.html"] = render_product_page(template, home, sheet, rows[key], page, product_pages)
    urls = [f"{SITE_URL}{page.path}" for page in product_pages.values()]
    sitemap = add_lastmod(add_urls((root / "sitemap.xml").read_text(encoding="utf-8"), urls), sheet.updated_on)
    missing = [name for name in STATIC_FILES if not (root / name).is_file()]
    if missing:
        raise BuildError(f"Missing public files: {', '.join(missing)}")

    output.mkdir(parents=True, exist_ok=True)
    for path, page in pages.items():
        (output / path).parent.mkdir(parents=True, exist_ok=True)
        (output / path).write_text(page, encoding="utf-8", newline="\n")
    (output / "sitemap.xml").write_text(sitemap, encoding="utf-8", newline="\n")
    for name in STATIC_FILES:
        shutil.copyfile(root / name, output / name)
    for page in product_pages.values():
        shutil.copyfile(page.chart, output / page.path / page.chart.name)
    return len(sheet.products)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the site with the current price table.")
    parser.add_argument("--output", type=Path, default=ROOT / "_site")
    origin = parser.add_mutually_exclusive_group()
    origin.add_argument("--source", type=Path, help="read a saved copy of the sheet instead of downloading it")
    origin.add_argument("--sheet-date", type=date.fromisoformat, help="wait until the sheet is from this date or later")
    parser.add_argument("--media", type=Path, default=MEDIA_DIR, help="folder with the files of the product-media branch")
    arguments = parser.parse_args()
    try:
        if arguments.source:
            html = arguments.source.read_text(encoding="utf-8")
        elif arguments.sheet_date:
            html = wait_for_sheet(arguments.sheet_date)
        else:
            html = fetch_sheet()
        count = build(html, arguments.media, arguments.output)
    except (BuildError, OSError) as error:
        print(f"::error::{error}")
        return 1
    print(f"Built {arguments.output} with {count} products.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
