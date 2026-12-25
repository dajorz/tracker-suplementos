"""Build the published site: insert the price table into index.html as real HTML.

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
from datetime import datetime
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

# Everything the site serves besides index.html. Files not listed here are not published.
STATIC_FILES = (
    "tailwind.css",
    "llms.txt",
    "robots.txt",
    "sitemap.xml",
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
SHOP, PRODUCT, _, PRICE, UNIT_COST, _, RATING, _, AVAILABILITY, TYPE = range(len(HEADINGS))

# The sheet's previous format, accepted until the tracker publishes the new one: another name for
# UNIT_COST and no TYPE column.
OLD_HEADINGS = (*HEADINGS[:UNIT_COST], "€/100 g prot.", *HEADINGS[UNIT_COST + 1 : TYPE])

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
    headings: tuple[str, ...]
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
        datetime.strptime(match[1] if match else "", "%d/%m/%Y %H:%M")
    except ValueError:
        raise BuildError(f"The update date is missing or unreadable: {updated!r}") from None

    found = tuple(cell.text for cell in headings)
    if found not in (HEADINGS, OLD_HEADINGS):
        raise BuildError(f"Unexpected column headings: {found}")

    if len(products) < MIN_PRODUCTS:
        raise BuildError(f"Only {len(products)} products found; expected at least {MIN_PRODUCTS}.")

    for number, row in enumerate(products, start=1):
        if len(row) != len(found):
            raise BuildError(f"Product {number} has {len(row)} columns instead of {len(found)}.")
        for column in (SHOP, PRODUCT, PRICE):
            if not row[column].text:
                raise BuildError(f"Product {number} has no value for {HEADINGS[column]!r}.")

    return PriceSheet(updated, found, products)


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
    """Key of PRODUCT_TYPES. The old sheet format has no type, so there it is deduced."""
    if len(row) > TYPE:
        return next((key for key, label in PRODUCT_TYPES.items() if label == row[TYPE].text), "other")
    if row[UNIT_COST].text not in ("", NO_VALUE):
        return "protein"
    return "creatine" if "creatin" in row[PRODUCT].text.casefold() else "other"


# The explicit ARIA roles keep the table semantics on narrow screens, where CSS lays rows out as cards.
def render_product(row: list[Cell], headings: tuple[str, ...]) -> str:
    if len(row) > TYPE and row[TYPE].text not in PRODUCT_TYPES.values():
        print(f"::warning::Unknown type {row[TYPE].text!r} for {row[PRODUCT].text!r}; filtered as «Otros».")
    cells = []
    for column, cell in enumerate(row[:TYPE]):  # The type only feeds the filter.
        text = escape(cell.text)
        if column != PRODUCT:
            empty = ' class="is-empty"' if cell.text in ("", NO_VALUE) else ""
            # On narrow screens CSS shows this label, so it always matches the sheet's own heading.
            label = f' data-label="{escape(headings[column])}"' if column == UNIT_COST else ""
            cells.append(f'<td role="cell"{empty}{label}>{text}</td>')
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


def render_table(sheet: PriceSheet) -> str:
    headings = "".join(f'<th scope="col" role="columnheader">{escape(heading)}</th>' for heading in sheet.headings[:TYPE])
    return "\n".join(
        [
            '<div class="price-table-scroll" role="region" aria-label="Tabla de precios" tabindex="0">',
            '        <table class="price-table" role="table">',
            f"          <caption><span>{escape(sheet.updated)}</span></caption>",
            f'          <thead role="rowgroup"><tr role="row">{headings}</tr></thead>',
            '          <tbody role="rowgroup">',
            # sorted() is stable, so products with the same rating keep the sheet's order.
            *(render_product(row, sheet.headings) for row in sorted(sheet.products, key=deal_rank)),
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


def build(sheet_html: str, output: Path, root: Path = ROOT) -> int:
    """Write the site to `output` and return the number of products."""
    sheet = parse_sheet(sheet_html)
    content = f"{render_filters(sheet.products)}\n      {render_table(sheet)}"
    page = insert_table((root / "index.html").read_text(encoding="utf-8"), content)
    missing = [name for name in STATIC_FILES if not (root / name).is_file()]
    if missing:
        raise BuildError(f"Missing public files: {', '.join(missing)}")

    output.mkdir(parents=True, exist_ok=True)
    (output / "index.html").write_text(page, encoding="utf-8", newline="\n")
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
