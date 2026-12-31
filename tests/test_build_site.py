import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import build_site  # noqa: E402
from build_site import BuildError  # noqa: E402

FIXTURE = (Path(__file__).parent / "fixtures" / "pubhtml.html").read_text(encoding="utf-8")


# A minimal file with a PNG's signature, IHDR (1200x675) and end.
PNG = (
    b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + (1200).to_bytes(4, "big") + (675).to_bytes(4, "big")
    + b"\x08\x02\0\0\0crc!" + b"\0\0\0\0IEND\xaeB`\x82"
)
ISOLATE = {"slug": "hsn-isolate-2kg", "shop": "HSN", "product": "100% Whey Protein Isolate (2Kg)"}
DIET_WHEY = {"slug": "myprotein-diet-whey", "shop": "MyProtein", "product": "Impact Diet Whey (2.5kg Crema de Cookies)"}


def write_media(folder: Path, entries) -> Path:
    """Write a copy of the product-media branch with a chart per entry."""
    folder.mkdir()
    (folder / "products.json").write_text(json.dumps(entries), encoding="utf-8")
    for entry in entries:
        (folder / f"{entry['slug']}.png").write_bytes(PNG)
    return folder


def rendered_row(sheet_html: str, product: str) -> str:
    table = build_site.render_table(build_site.parse_sheet(sheet_html))
    return next(line for line in table.splitlines() if product in line)


class ParseSheetTests(unittest.TestCase):
    def assert_rejected(self, sheet_html: str, message: str) -> None:
        self.assertNotEqual(sheet_html, FIXTURE, "the test did not modify the fixture")
        with self.assertRaisesRegex(BuildError, message):
            build_site.parse_sheet(sheet_html)

    def test_reads_date_products_and_links(self):
        sheet = build_site.parse_sheet(FIXTURE)
        self.assertEqual(sheet.updated, "Última actualización: 25/12/2026 07:31 (hora de Madrid)")
        self.assertGreaterEqual(len(sheet.products), build_site.MIN_PRODUCTS)
        first = sheet.products[0]
        self.assertEqual(
            [cell.text for cell in first],
            [
                "HSN",
                "100% Whey Protein Isolate (2Kg)",
                "69,99 € [·●········] 93,91 €",
                "72,99 €",
                "3,92 €/100 g prot. (2 kg · 93 %)",
                "+0,00 € (+0,0 %)",
                "Barato para su histórico",
                "24/12/2026",
                "Disponible (25/12/2026)",
                "Proteína",
            ],
        )
        self.assertEqual(
            first[build_site.PRODUCT].link,
            "https://www.hsnstore.com/marcas/raw-series/100-whey-protein-isolate-2kg-sin-sabor",
        )

    def test_rejects_page_without_table(self):
        self.assert_rejected("<html><body>Sign in</body></html>", "price table")

    def test_rejects_renamed_heading(self):
        self.assert_rejected(FIXTURE.replace(">Precio actual<", ">Precio<"), "column headings")

    def test_type_column_is_not_shown(self):
        table = build_site.render_table(build_site.parse_sheet(FIXTURE))
        self.assertEqual(table.count("columnheader"), 9)
        self.assertNotIn(">Tipo<", table)
        self.assertNotIn(">Creatina<", table)

    def test_rejects_missing_or_invalid_date(self):
        self.assert_rejected(FIXTURE.replace("Última actualización", "Nota"), "update date")
        self.assert_rejected(FIXTURE.replace("25/12/2026 07:31", "45/12/2026 07:31"), "update date")

    def test_rejects_truncated_sheet(self):
        rows = re.findall(r"<tr.*?</tr>", FIXTURE, re.S)
        self.assert_rejected(f'<table class="waffle">{"".join(rows[:8])}</table>', "Only 5 products")

    def test_rejects_missing_column(self):
        self.assert_rejected(re.sub(r"<td[^>]*>72,99 €</td>", "", FIXTURE), "9 columns instead of 10")

    def test_rejects_missing_required_value(self):
        self.assert_rejected(FIXTURE.replace(">72,99 €<", "><"), "no value for 'Precio actual'")


class ShopUrlTests(unittest.TestCase):
    def test_unwraps_google_redirect(self):
        url = build_site.shop_url("https://www.google.com/url?q=https://shop.es/p?a%3D1%26b%3D2&sa=D")
        self.assertEqual(url, "https://shop.es/p?a=1&b=2")

    def test_rejects_anything_but_https(self):
        for href in (None, "", "http://shop.es", "javascript:alert(1)", "/url?q=https://shop.es",
                     "https://www.google.com/url?q=javascript:alert(1)", "https://[bad"):
            with self.subTest(href=href):
                self.assertIsNone(build_site.shop_url(href))


class RenderTests(unittest.TestCase):
    def test_row_states(self):
        cases = {
            "100% Real Whey Isolate (1814g": '<tr role="row" class="is-minimum" data-',
            "100% Whey Protein Isolate (2Kg)": '<tr role="row" class="is-cheap" data-',
            "Creatina Monohidrato 1000mg (240": '<tr role="row" class="is-unavailable" data-',
            "Impact Diet Whey": '<tr role="row" data-',
        }
        for product, opening in cases.items():
            with self.subTest(product=product):
                self.assertIn(opening, rendered_row(FIXTURE, product))

    def test_best_deals_come_first(self):
        def product(rating, availability="Disponible"):
            row = [build_site.Cell("x")] * len(build_site.HEADINGS)
            row[build_site.RATING] = build_site.Cell(rating)
            row[build_site.AVAILABILITY] = build_site.Cell(availability)
            return row

        expected = [
            product("En su mínimo registrado"),
            product("Barato para su histórico"),
            product("En su precio habitual"),
            product("Sin cambios de precio"),
            product("Sin histórico suficiente"),
            product("Nueva valoración"),
            product("Caro para su histórico"),
            product("En su máximo registrado"),
            product("En su mínimo registrado", "No disponible (25/12/2026)"),
        ]
        # The unknown rating ties with "Sin histórico suficiente", so only those two depend on input order.
        shuffled = [expected[i] for i in (8, 7, 4, 1, 5, 6, 3, 0, 2)]
        self.assertEqual(sorted(shuffled, key=build_site.deal_rank), expected)

    def test_same_rating_keeps_sheet_order(self):
        sheet = build_site.parse_sheet(FIXTURE)
        table = build_site.render_table(sheet)
        cheap = [
            row[build_site.PRODUCT].text
            for row in sheet.products
            if build_site.row_class(row) == "is-cheap"
        ]
        self.assertGreater(len(cheap), 1)
        positions = [table.index(f">{name}<") for name in cheap]
        self.assertEqual(positions, sorted(positions))

    def test_cells_without_data_are_marked(self):
        row = rendered_row(FIXTURE, "Creatina Monohidrato 1000mg (240")
        self.assertIn('<td role="cell" class="is-empty">—</td>', row)
        self.assertIn('<td role="cell">14,53 €</td>', row)

    def test_range_bar_marks_the_current_price(self):
        cases = {"100% Real Whey Isolate": 0, "Creatina Monohidrato 200 Mesh": 33, "Creatina MicronPure": 100}
        for product, position in cases.items():
            with self.subTest(product=product):
                self.assertIn(f'class="price-bar" style="--position: {position}%"', rendered_row(FIXTURE, product))
        self.assertNotIn("price-bar", rendered_row(FIXTURE.replace("[·●········]", "[··········]"), "Isolate (2Kg)"))

    def test_only_expected_values_are_played_down(self):
        updated = "Última actualización: 25/12/2026 07:31 (hora de Madrid)"
        cases = {
            (build_site.CHANGE, "+0,00 € (+0,0 %)"): True,
            (build_site.CHANGE, "-0,80 € (-5,2 %)"): False,
            (build_site.CHANGE, "+10,00 € (+5,2 %)"): False,
            (build_site.AVAILABILITY, "Disponible (25/12/2026)"): True,
            (build_site.AVAILABILITY, "Disponible (24/12/2026)"): False,  # Old data stays visible.
            (build_site.AVAILABILITY, "No disponible (25/12/2026)"): False,
            (build_site.PRICE, "0,00 €"): False,
        }
        for (column, text), expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(build_site.is_routine(column, text, updated), expected)

    def test_unavailable_wins_over_minimum(self):
        html = FIXTURE.replace("Sin histórico suficiente", "En su mínimo registrado")
        self.assertIn('class="is-unavailable"', rendered_row(html, "Creatina Monohidrato 1000mg (240"))

    def test_unknown_rating_is_white_and_warns(self):
        html = FIXTURE.replace("Sin cambios de precio", "Nueva valoración")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            row = rendered_row(html, "Impact Diet Whey")
        self.assertIn('<tr role="row" data-', row)
        self.assertIn("::warning::Unknown rating 'Nueva valoración'", output.getvalue())

    def test_cell_markup_is_escaped(self):
        html = FIXTURE.replace("Impact Diet Whey", "&lt;script&gt;alert(1)&lt;/script&gt;")
        table = build_site.render_table(build_site.parse_sheet(html))
        self.assertNotIn("<script", table)
        self.assertIn("&lt;script&gt;alert(1)", table)

    def test_product_without_valid_link_is_plain_text(self):
        html = FIXTURE.replace("q=https://www.hsnstore.com/marcas/raw-series/100-whey", "q=javascript:x")
        row = rendered_row(html, "100% Whey Protein Isolate (2Kg)")
        self.assertIn('<th scope="row" role="rowheader">100% Whey Protein Isolate (2Kg)</th>', row)


class FilterTests(unittest.TestCase):
    def test_type_comes_from_the_sheet(self):
        self.assertIn('data-type="creatine"', rendered_row(FIXTURE, "Creatina Monohidrato 200 Mesh"))
        html = FIXTURE.replace("<td>Proteína</td>", "<td>Otros</td>")
        self.assertIn('data-type="other"', rendered_row(html, "Impact Diet Whey"))

    def test_unknown_type_is_other_and_warns_once(self):
        html = FIXTURE.replace("<td>Creatina</td>", "<td>Barritas</td>", 1)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            sheet = build_site.parse_sheet(html)
            build_site.render_filters(sheet.products)
            table = build_site.render_table(sheet)
        self.assertEqual(output.getvalue().count("::warning::Unknown type 'Barritas'"), 1)
        self.assertEqual(table.count('data-type="other"'), 3)

    def test_options_match_the_rows(self):
        sheet = build_site.parse_sheet(FIXTURE)
        filters, table = build_site.render_filters(sheet.products), build_site.render_table(sheet)
        for key, label in build_site.PRODUCT_TYPES.items():
            with self.subTest(type=key):
                count = table.count(f'data-type="{key}"')
                self.assertGreater(count, 0)
                self.assertIn(f"{label} <b>{count}</b>", filters)
        shops = re.findall(r'<option value="([^"]+)"', filters)
        self.assertEqual(len(shops), len(set(shops)))
        self.assertEqual(set(shops), set(re.findall(r'data-shop="([^"]+)"', table)))

    def test_shop_name_is_escaped(self):
        row = [build_site.Cell('A"<b>')] * len(build_site.HEADINGS)
        row[build_site.RATING] = build_site.Cell("Sin cambios de precio")
        row[build_site.TYPE] = build_site.Cell("Otros")
        for html in (build_site.render_filters([row]), build_site.render_product(row)):
            self.assertIn('"A&quot;&lt;b&gt;"', html)
            self.assertNotIn('A"<b>', html)


class InsertTableTests(unittest.TestCase):
    def test_replaces_only_the_marked_region(self):
        page = f"before {build_site.START_MARKER} fallback {build_site.END_MARKER} after"
        result = build_site.insert_table(page, "TABLE")
        self.assertRegex(result, r"(?s)^before .*TABLE.* after$")
        self.assertNotIn("fallback", result)

    def test_rejects_missing_duplicated_or_swapped_markers(self):
        start, end = build_site.START_MARKER, build_site.END_MARKER
        for page in ("", start, end, start + end + start + end, end + start):
            with self.subTest(page=page), self.assertRaisesRegex(BuildError, "markers"):
                build_site.insert_table(page, "TABLE")


class BuildTests(unittest.TestCase):
    def test_publishes_only_public_files(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "site"
            build_site.build(FIXTURE, write_media(Path(folder) / "media", [ISOLATE]), output)
            self.assertEqual(
                {path.relative_to(output).as_posix() for path in output.rglob("*") if path.is_file()},
                {
                    "index.html", "404.html", "creatina/index.html", "proteina/index.html", "sitemap.xml", *build_site.STATIC_FILES,
                    "producto/hsn-isolate-2kg/index.html", "producto/hsn-isolate-2kg/hsn-isolate-2kg.png",
                },
            )
            page = (output / "index.html").read_text(encoding="utf-8")
        self.assertIn("100% Whey Protein Isolate (2Kg)", page)
        self.assertIn('<form id="price-filters"', page)
        self.assertNotIn("<iframe", page)
        self.assertNotIn("docs.google.com", page)
        self.assertIn('<link rel="stylesheet" href="tailwind.css">', page)
        self.assertNotIn("<script src=", page)

    def test_not_found_page_works_at_any_depth(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "site"
            build_site.build(FIXTURE, write_media(Path(folder) / "media", [ISOLATE]), output)
            page = (output / "404.html").read_text(encoding="utf-8")
        self.assertNotIn("<!-- shared:", page)
        self.assertIn('<meta name="robots" content="noindex">', page)
        for url in re.findall(r'(?:href|src)="([^"]+)"', page):
            self.assertRegex(url, r"^(https://|/)")

    def test_sitemap_lists_every_page_with_the_sheet_date(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "site"
            build_site.build(FIXTURE, write_media(Path(folder) / "media", [ISOLATE]), output)
            urls = ElementTree.parse(output / "sitemap.xml").getroot()
        namespace = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
        self.assertEqual(
            [(url.findtext(f"{namespace}loc"), url.findtext(f"{namespace}lastmod")) for url in urls],
            [
                (f"https://nutrichollos.es/{path}", "2026-12-25")
                for path in ("", "creatina/", "proteina/", "producto/hsn-isolate-2kg/")
            ],
        )

    def test_product_that_left_the_sheet_has_no_page_and_warns(self):
        gone = {"slug": "hsn-gone", "shop": "HSN", "product": "Retirado (1kg)"}
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as log:
            output = Path(folder) / "site"
            build_site.build(FIXTURE, write_media(Path(folder) / "media", [ISOLATE, gone]), output)
            self.assertEqual([path.name for path in (output / "producto").iterdir()], ["hsn-isolate-2kg"])
            for page in output.rglob("*.*ml"):
                self.assertNotIn("hsn-gone", page.read_text(encoding="utf-8"))
        self.assertIn("::warning::'Retirado (1kg)'", log.getvalue())

    def test_writes_nothing_when_the_sheet_or_the_media_is_invalid(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "site"
            media = write_media(Path(folder) / "media", [ISOLATE])
            for sheet_html, media_folder in (("<html></html>", media), (FIXTURE, Path(folder) / "missing")):
                with self.subTest(media=media_folder.name), self.assertRaises(BuildError):
                    build_site.build(sheet_html, media_folder, output)
                self.assertFalse(output.exists())


class ProductMediaTests(unittest.TestCase):
    def load(self, entries, change=lambda media: None):
        with tempfile.TemporaryDirectory() as folder:
            media = write_media(Path(folder) / "media", entries)
            change(media)
            return build_site.load_product_pages(media)

    def test_reads_products_and_chart_size(self):
        page = self.load([ISOLATE, DIET_WHEY])["HSN", ISOLATE["product"]]
        self.assertEqual((page.path, page.chart_size), ("producto/hsn-isolate-2kg/", (1200, 675)))

    def test_rejects_unreadable_manifest(self):
        cases = {"not json": "Could not read", "{}": "at least one", "[]": "at least one", '["x"]': "without slug",
                 '[{"slug": "a", "shop": "HSN"}]': "without slug", '[{"slug": 1, "shop": "a", "product": "b"}]': "without"}
        for text, message in cases.items():
            with self.subTest(text=text), self.assertRaisesRegex(BuildError, message):
                self.load([ISOLATE], lambda media: (media / "products.json").write_text(text, encoding="utf-8"))

    def test_rejects_unsafe_slug(self):
        for slug in ("Hsn", "a_b", "ñ", "a.b", "a\n"):
            with self.subTest(slug=slug), self.assertRaisesRegex(BuildError, "invalid slug"):
                self.load([{**ISOLATE, "slug": slug}])

    def test_rejects_repeated_slug_or_product(self):
        for other in ({**DIET_WHEY, "slug": ISOLATE["slug"]}, {**ISOLATE, "slug": "other"}):
            with self.subTest(other=other), self.assertRaisesRegex(BuildError, "repeats"):
                self.load([ISOLATE, other])

    def test_rejects_missing_or_damaged_chart(self):
        with self.assertRaisesRegex(BuildError, "Whey Protein Isolate.*missing"):
            self.load([ISOLATE], lambda media: (media / "hsn-isolate-2kg.png").unlink())
        for data in (b"", PNG[:-20], b"<html>"):
            with self.subTest(data=data), self.assertRaisesRegex(BuildError, "not a valid PNG"):
                self.load([ISOLATE], lambda media: (media / "hsn-isolate-2kg.png").write_bytes(data))


class ProductPageTests(unittest.TestCase):
    @staticmethod
    def page(entry):
        return build_site.ProductPage(entry["slug"], entry["shop"], entry["product"], Path(), (1200, 675))

    def render(self, entry, sheet_html=FIXTURE):
        home = (build_site.ROOT / "index.html").read_text(encoding="utf-8")
        template = (build_site.ROOT / build_site.PRODUCT_TEMPLATE).read_text(encoding="utf-8")
        sheet = build_site.parse_sheet(sheet_html)
        row = next(row for row in sheet.products if row[build_site.PRODUCT].text == entry["product"])
        return build_site.render_product_page(template, home, sheet, row, self.page(entry))

    def test_figures_come_from_the_sheet(self):
        page = self.render(ISOLATE)
        figures = dict(re.findall(r"<div><dt>(.*?)</dt><dd>(.*?)</dd></div>", page))
        self.assertEqual(
            figures,
            {
                "Precio actual": "72,99 €",
                "Precio por cantidad": "3,92 €/100 g prot. (2 kg · 93 %)",
                "Valoración": "Barato para su histórico",
                "Mínimo registrado": "69,99 € (24/12/2026)",
                "Máximo registrado": "93,91 €",
                "Disponibilidad (fecha del dato)": "Disponible (25/12/2026)",
            },
        )
        self.assertIn('href="https://www.hsnstore.com/marcas/raw-series/100-whey-protein-isolate-2kg-sin-sabor"', page)

    def test_page_is_complete(self):
        page = self.render(ISOLATE)
        self.assertNotRegex(page, r"<!-- (shared|product):")
        self.assertEqual(page.count("<h1"), 1)
        self.assertIn('src="hsn-isolate-2kg.png" width="1200" height="675"', page)
        self.assertIn('alt="Gráfico del precio de 100% Whey Protein Isolate (2Kg) en HSN en los últimos 90 días"', page)
        self.assertIn('<link rel="canonical" href="https://nutrichollos.es/producto/hsn-isolate-2kg/">', page)
        self.assertIn('href="../../proteina/"', page)
        for url in re.findall(r'(?:href|src)="([^"]+)"', page):
            self.assertRegex(url, r"^(https://|\.\./\.\./|hsn-isolate-2kg\.png$)")

    def test_shared_image_is_the_dated_chart(self):
        page = self.render(ISOLATE)
        tags = dict(re.findall(r'<meta property="(og:image[^"]*)" content="([^"]*)">', page))
        self.assertEqual(
            tags,
            {
                "og:image": "https://nutrichollos.es/producto/hsn-isolate-2kg/hsn-isolate-2kg.png?v=2026-12-25",
                "og:image:width": "1200",
                "og:image:height": "675",
                "og:image:alt": "Gráfico del precio de 100% Whey Protein Isolate (2Kg) en HSN en los últimos 90 días",
            },
        )

    def test_metadata_has_no_changing_figures(self):
        head = self.render(ISOLATE).split("<style>")[0]
        self.assertNotIn("€", head)
        self.assertNotIn("/12/2026", head)

    def test_title_drops_the_brand_when_it_does_not_fit(self):
        for product, title in (
            ("Omega 3X", "Omega 3X en HSN: precio e histórico | NutriChollos"),
            (ISOLATE["product"], "100% Whey Protein Isolate (2Kg) en HSN: precio e histórico"),
        ):
            with self.subTest(product=product):
                self.assertEqual(build_site.page_title(self.page({**ISOLATE, "product": product})), title)
        page = self.render(ISOLATE)
        self.assertEqual(page.count("100% Whey Protein Isolate (2Kg) en HSN: precio e histórico"), 3)

    @staticmethod
    def product_nodes(page):
        data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
        return [node for node in data["@graph"] if node["@type"] == "Product"]

    def test_product_markup_describes_the_offer_of_the_shop(self):
        self.assertEqual(
            self.product_nodes(self.render(ISOLATE)),
            [
                {
                    "@type": "Product",
                    "name": "100% Whey Protein Isolate (2Kg)",
                    "url": "https://nutrichollos.es/producto/hsn-isolate-2kg/",
                    "offers": {
                        "@type": "Offer",
                        "price": "72.99",
                        "priceCurrency": "EUR",
                        "availability": "https://schema.org/InStock",
                        "seller": {"@type": "Organization", "name": "HSN"},
                        "url": "https://www.hsnstore.com/marcas/raw-series/100-whey-protein-isolate-2kg-sin-sabor",
                    },
                }
            ],
        )
        page = self.render(ISOLATE, FIXTURE.replace("Disponible (", "No disponible ("))
        self.assertEqual(self.product_nodes(page)[0]["offers"]["availability"], "https://schema.org/OutOfStock")

    def test_unreadable_price_has_no_product_markup_and_warns(self):
        with contextlib.redirect_stdout(io.StringIO()) as log:
            page = self.render(ISOLATE, FIXTURE.replace("72,99 €", "consultar"))
        self.assertEqual(self.product_nodes(page), [])
        self.assertIn("::warning::Unreadable price", log.getvalue())

    def test_breadcrumbs_follow_the_type(self):
        for type_, length in (("Proteína", 3), ("Otros", 2)):
            with self.subTest(type=type_):
                page = self.render(ISOLATE, FIXTURE.replace("<td>Proteína</td>", f"<td>{type_}</td>"))
                data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
                self.assertEqual(len(data["@graph"][1]["itemListElement"]), length)
                self.assertEqual("../../proteina/" in page, length == 3)

    def test_product_whose_price_never_changed(self):
        page = self.render(DIET_WHEY)
        self.assertIn("<dt>Mínimo registrado</dt><dd>76,49 € (25/12/2026)</dd>", page)
        self.assertIn("<dt>Máximo registrado</dt><dd>76,49 €</dd>", page)

    def test_unavailable_product_shows_its_last_known_price(self):
        page = self.render(ISOLATE, FIXTURE.replace("Disponible (", "No disponible ("))
        self.assertIn("<dt>Último precio conocido</dt><dd>72,99 €</dd>", page)

    def test_name_is_escaped(self):
        entry = {**ISOLATE, "product": "</script><b>"}
        page = self.render(entry, FIXTURE.replace("100% Whey Protein Isolate (2Kg)", "&lt;/script&gt;&lt;b&gt;"))
        self.assertNotIn("</script><b>", page)
        self.assertIn("&lt;/script&gt;&lt;b&gt;", page)

    def test_summary_compares_the_price_with_its_history(self):
        def row(price, range_="50,00 € [·····●····] 100,00 €", rating="En su precio habitual"):
            values = ["HSN", "x", range_, price, "—", "—", rating, "29/11/2026", "Disponible", "Otros"]
            return [build_site.Cell(value) for value in values]

        cases = [
            (row("75,00 €"), "Está un 50 % por encima de su mínimo registrado (50,00 €, del 29/11/2026)"
                             " y un 25 % por debajo de su máximo (100,00 €)."),
            (row("50,00 €"), "Es su mínimo registrado, un 50 % por debajo de su máximo (100,00 €)."),
            (row("100,00 €"), "Está un 100 % por encima de su mínimo registrado (50,00 €, del 29/11/2026)"
                              " y en su máximo registrado."),
            (row("50,10 €"), "Está menos de un 1 % por encima de su mínimo registrado (50,00 €, del 29/11/2026)"
                             " y un 50 % por debajo de su máximo (100,00 €)."),
            (row("75,00 €", "—", "Sin cambios de precio"), "No hemos registrado ningún cambio de precio."),
        ]
        for product, expected in cases:
            with self.subTest(price=product[build_site.PRICE].text):
                self.assertEqual(build_site.describe_history(product), expected)

    def test_summary_ranks_by_unit_price_and_links_the_cheapest_of_its_group(self):
        def row(name, unit, availability="Disponible"):
            values = ["HSN", name, "—", "9,00 €", unit, "—", "—", "—", availability, "Creatina"]
            return [build_site.Cell(value) for value in values]

        rows = [
            row("Creatina Monohidrato A", "10,00 €/kg (1 kg)"),
            row("Creatina Creapure B", "20,00 €/kg (1 kg)"),
            row("Creatina Creapure C", "30,00 €/kg (1 kg)"),
            row("Creatina Creapure D", "5,00 €/kg (1 kg)", "No disponible"),
        ]
        sheet = build_site.PriceSheet("", None, rows)
        creatine = build_site.CATEGORIES[0]
        pages = {("HSN", "Creatina Creapure B"): self.page({**ISOLATE, "slug": "b"})}
        texts = [build_site.describe_rank(sheet, product, creatine, pages) for product in rows]
        self.assertIn("es la más barata de las 3 creatinas", texts[0])
        self.assertIn("puesto 2 de las 3 creatinas", texts[1])
        self.assertIn("ninguna sale más barata", texts[1])
        self.assertIn('(Creapure®) es <a href="../../producto/b/"', texts[2])
        self.assertIn("a 20,00 €/kg.", texts[2])
        self.assertEqual(texts[3], "")

    def test_related_products_are_available_neighbours_with_a_page(self):
        def row(name, availability="Disponible"):
            values = ["HSN", name, "—", "9,00 €", "—", "—", "—", "—", availability, "Otros"]
            return [build_site.Cell(value) for value in values]

        rows = [row(name) for name in "abcdefgh"] + [row("gone", "No disponible"), row("nopage")]
        sheet = build_site.PriceSheet("", None, rows)
        pages = {("HSN", name): self.page({**ISOLATE, "slug": name}) for name in [*"abcdefgh", "gone"]}
        for index, expected in ((0, "bcdef"), (4, "cdfgh"), (7, "cdefg")):
            with self.subTest(index=index):
                html = build_site.render_related(sheet, rows[index], None, pages)
                self.assertEqual("".join(re.findall(r'producto/(\w+)/"', html)), expected)
        self.assertEqual(build_site.render_related(sheet, rows[0], None, {}), "")

    def test_only_the_range_of_products_with_a_page_links_to_it(self):
        sheet = build_site.parse_sheet(FIXTURE)
        pages = {(entry["shop"], entry["product"]): self.page(entry) for entry in (ISOLATE, DIET_WHEY)}
        table = build_site.render_table(sheet, pages=pages, root_url="../")
        self.assertEqual(table.count('href="../producto/'), 2)
        self.assertIn(
            '<a class="price-range" href="../producto/hsn-isolate-2kg/" title="Ver gráfico de precios"'
            ' aria-label="69,99 € [·●········] 93,91 €, histórico de 100% Whey Protein Isolate (2Kg)"><span>69,99 €</span>',
            table,
        )
        self.assertIn('>Ver gráfico<svg ', table)
        self.assertEqual(table.count("<svg "), 2)
        self.assertNotIn("producto/", build_site.render_table(sheet))


class CategoryTests(unittest.TestCase):
    CREATINE, PROTEIN = build_site.CATEGORIES

    def render(self, category, sheet_html=FIXTURE):
        home = (build_site.ROOT / "index.html").read_text(encoding="utf-8")
        template = (build_site.ROOT / category.slug / "index.html").read_text(encoding="utf-8")
        return build_site.render_category(template, home, build_site.parse_sheet(sheet_html), category)

    @staticmethod
    def product(name, unit_price, availability="Disponible", type_="Creatina"):
        values = ["HSN", name, "8,98 € [·●········] 12,98 €", "12,97 €", unit_price, "—",
                  "Caro para su histórico", "29/11/2026", availability, type_]
        return [build_site.Cell(value) for value in values]

    def test_reads_the_unit_price(self):
        cases = {"13,90 €/kg (1 kg)": 13.9, "1.013,90 €/kg (1 g)": 1013.9, "—": None, "3,92 €/100 g prot. (2 kg)": None}
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(build_site.unit_price(self.product("x", text), "€/kg"), expected)

    def test_sorted_by_unit_price_with_unpriced_and_unavailable_last(self):
        expected = [
            self.product("a", "9,00 €/kg (1 kg)"),
            self.product("b", "13,90 €/kg (1 kg)"),
            self.product("c", "—"),
            self.product("d", "5,00 €/kg (1 kg)", "No disponible (25/12/2026)"),
        ]
        rows = [*reversed(expected), self.product("e", "1,00 €/100 g prot. (1 kg)", type_="Proteína")]
        sheet = build_site.PriceSheet("", None, rows)
        self.assertEqual(build_site.category_products(sheet, self.CREATINE), expected)

    def test_price_is_put_in_context(self):
        self.assertEqual(
            build_site.describe_price(self.product("a", "12,97 €/kg (1 kg)")),
            "Cuesta 12,97 € (valoración: «caro para su histórico»); su mínimo registrado es 8,98 €, del 29/11/2026.",
        )

    def test_groups_come_from_the_name(self):
        cases = {
            "Creatina Excell Creapure (500g)": "Creapure®",
            "Creatina MicronPure (300g)": "Monohidrato sin sello Creapure®",
            "Creatina HCL": None,
        }
        for name, group in cases.items():
            self.assertEqual(build_site.product_group(self.product(name, "—"), self.CREATINE), group)
        cases = {"Evolate 2.0": "Whey", "Evocasein 2.0": "Caseína", "Proteína de Soja Aislada": "Vegetal"}
        for name, group in cases.items():
            self.assertEqual(build_site.product_group(self.product(name, "—"), self.PROTEIN), group)

    def test_pages_are_complete_and_only_list_their_type(self):
        for category in build_site.CATEGORIES:
            with self.subTest(category=category.slug):
                page = self.render(category)
                self.assertNotRegex(page, r"<!-- (shared|category):")
                self.assertEqual(set(re.findall(r'data-type="(\w+)"', page)), {category.product_type})
                self.assertIn(category.summary, page)
                self.assertIn("Actualizado el 25/12/2026.", page)
                self.assertEqual(page.count("<h1"), 1)
                self.assertIn('id="cookie-consent-banner"', page)
                title = re.search(r"<title>(.*?)</title>", page)[1]
                description = re.search(r'name="description" content="(.*?)"', page)[1]
                self.assertLessEqual(len(title), 60)
                self.assertLessEqual(len(description), 160)
                # Pages live one level down, so every relative URL must go up.
                for url in re.findall(r'(?:href|src)="([^"]+)"', page):
                    self.assertRegex(url, r"^(https://|\.\./)")

    def test_page_is_built_without_available_products(self):
        html = FIXTURE.replace("Disponible (", "No disponible (")
        with contextlib.redirect_stdout(io.StringIO()) as output:
            page = self.render(self.CREATINE, html)
        self.assertIn("no hay ningún producto disponible", page)
        self.assertIn("::warning::", output.getvalue())

    def test_unknown_block_is_rejected(self):
        with self.assertRaisesRegex(BuildError, "unknown block"):
            build_site.render_category("<!-- shared:nope -->", "", build_site.parse_sheet(FIXTURE), self.CREATINE)


class FetchTests(unittest.TestCase):
    def test_gives_up_after_the_allowed_attempts(self):
        with mock.patch("build_site.time.sleep"), \
             mock.patch("build_site.urllib.request.urlopen", side_effect=OSError("offline")) as urlopen, \
             self.assertRaisesRegex(BuildError, "3 attempts: offline"):
            build_site.fetch_sheet()
        self.assertEqual(urlopen.call_count, build_site.FETCH_ATTEMPTS)


class WaitForSheetTests(unittest.TestCase):
    TODAY = date(2026, 12, 26)

    @staticmethod
    def sheet(day: str) -> str:
        html, count = re.subn(r"(Última actualización: )\d{2}/\d{2}/\d{4}", rf"\g<1>{day}", FIXTURE)
        assert count == 1
        return html

    def wait(self, *copies):
        """Run with a fake clock that only advances while sleeping."""
        clock = [0]
        sleep = mock.Mock(side_effect=lambda seconds: clock.__setitem__(0, clock[0] + seconds))
        last = copies[-1]
        served = iter(copies)
        with mock.patch("build_site.time.sleep", sleep), \
             mock.patch("build_site.time.monotonic", lambda: clock[0]), \
             mock.patch("build_site.fetch_sheet", side_effect=lambda: next(served, last)), \
             contextlib.redirect_stdout(io.StringIO()):
            try:
                return build_site.wait_for_sheet(self.TODAY), clock[0]
            except BuildError as error:
                return error, clock[0]

    def test_current_or_newer_sheet_is_used_at_once(self):
        for day in ("26/12/2026", "27/12/2026"):
            self.assertEqual(self.wait(self.sheet(day)), (self.sheet(day), 0))

    def test_waits_while_google_serves_the_previous_copy(self):
        old, new = self.sheet("25/12/2026"), self.sheet("26/12/2026")
        self.assertEqual(self.wait(old, old, new), (new, 2 * build_site.SHEET_POLL_SECONDS))

    def test_gives_up_with_both_dates(self):
        error, waited = self.wait(self.sheet("25/12/2026"))
        self.assertRegex(str(error), "2026-12-25; expected 2026-12-26")
        self.assertEqual(waited, build_site.SHEET_WAIT_SECONDS)

    def test_invalid_date_is_rejected(self):
        with mock.patch("sys.argv", ["build_site.py", "--sheet-date", "26/12/2026"]), \
             mock.patch("build_site.fetch_sheet") as fetch, \
             contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            build_site.main()
        fetch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
