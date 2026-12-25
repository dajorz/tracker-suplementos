import contextlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import build_site  # noqa: E402
from build_site import BuildError  # noqa: E402

FIXTURE = (Path(__file__).parent / "fixtures" / "pubhtml.html").read_text(encoding="utf-8")


def new_format(html: str) -> str:
    """The same sheet as the tracker will publish it: units inside the cells and a «Tipo» column."""
    types = {"Creatin": "Creatina", "Vitamina": "Otros", "Omega": "Otros", ">Tienda<": "Tipo", "actualización": ""}

    def add_type(match):
        row = match[0]
        value = next((value for text, value in types.items() if text in row), "Proteína" if "http" in row else "")
        return row.replace("</tr>", f"<td>{value}</td></tr>")

    html = html.replace(">€/100 g prot.<", ">Precio por cantidad<")
    html = re.sub(r">([\d,]+ €) (\([^<]* · [^<]*%\))<", r">\1/100 g prot. \2<", html)
    html = html.replace(">13,90 €</td><td class=\"s", ">13,90 €</td><td data-kg class=\"s", 1)
    html = re.sub(r"(<td data-kg[^>]*>)—<", r"\g<1>13,90 €/kg (1 kg)<", html)
    return re.sub(r"<tr.*?</tr>", add_type, html, flags=re.S)


NEW_FIXTURE = new_format(FIXTURE)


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
                "3,92 € (2 kg · 93 %)",
                "+0,00 € (+0,0 %)",
                "Barato para su histórico",
                "24/12/2026",
                "Disponible (25/12/2026)",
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

    def test_accepts_the_old_and_the_new_format(self):
        for html, heading in ((FIXTURE, "€/100 g prot."), (NEW_FIXTURE, "Precio por cantidad")):
            with self.subTest(heading=heading):
                sheet = build_site.parse_sheet(html)
                self.assertEqual(sheet.headings[build_site.UNIT_COST], heading)
                table = build_site.render_table(sheet)
                self.assertIn(f'<th scope="col" role="columnheader">{heading}</th>', table)
                self.assertEqual(table.count("columnheader"), 9)
                self.assertNotIn(">Tipo<", table)
                self.assertNotIn(">Creatina<", table)

    def test_rejects_a_mix_of_both_formats(self):
        self.assert_rejected(FIXTURE.replace(">€/100 g prot.<", ">Precio por cantidad<"), "column headings")
        self.assert_rejected(NEW_FIXTURE.replace(">Precio por cantidad<", ">€/100 g prot.<"), "column headings")
        self.assert_rejected(NEW_FIXTURE.replace("<td>Otros</td>", "", 1), "9 columns instead of 10")

    def test_rejects_other_unit_cost_heading(self):
        self.assert_rejected(FIXTURE.replace(">€/100 g prot.<", ">€/kg<"), "column headings")

    def test_rejects_missing_or_invalid_date(self):
        self.assert_rejected(FIXTURE.replace("Última actualización", "Nota"), "update date")
        self.assert_rejected(FIXTURE.replace("25/12/2026 07:31", "45/12/2026 07:31"), "update date")

    def test_rejects_truncated_sheet(self):
        rows = re.findall(r"<tr.*?</tr>", FIXTURE, re.S)
        self.assert_rejected(f'<table class="waffle">{"".join(rows[:8])}</table>', "Only 5 products")

    def test_rejects_missing_column(self):
        self.assert_rejected(re.sub(r"<td[^>]*>72,99 €</td>", "", FIXTURE), "8 columns")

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

    def test_unit_cost_label_follows_the_sheet_heading(self):
        product = "100% Whey Protein Isolate (2Kg)"
        self.assertIn(
            '<td role="cell" data-label="€/100 g prot.">3,92 € (2 kg · 93 %)</td>',
            rendered_row(FIXTURE, product),
        )
        self.assertIn(
            '<td role="cell" data-label="Precio por cantidad">3,92 €/100 g prot. (2 kg · 93 %)</td>',
            rendered_row(NEW_FIXTURE, product),
        )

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
    def test_type_comes_from_the_new_format(self):
        # Its €/kg would make this creatine a protein if the type were still deduced.
        self.assertIn('data-type="creatine"', rendered_row(NEW_FIXTURE, ">13,90 €/kg (1 kg)<"))
        html = NEW_FIXTURE.replace("<td>Proteína</td>", "<td>Otros</td>")
        self.assertIn('data-type="other"', rendered_row(html, "Impact Diet Whey"))

    def test_unknown_type_is_other_and_warns_once(self):
        html = NEW_FIXTURE.replace("<td>Creatina</td>", "<td>Barritas</td>", 1)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            sheet = build_site.parse_sheet(html)
            build_site.render_filters(sheet.products)
            table = build_site.render_table(sheet)
        self.assertEqual(output.getvalue().count("::warning::Unknown type 'Barritas'"), 1)
        self.assertEqual(table.count('data-type="other"'), 3)

    def test_type_is_deduced_from_the_old_format(self):
        cases = [
            ("Whey con creatina", "3,92 € (2 kg · 93 %)", "protein"),
            ("Creatina Creapure (500g)", "—", "creatine"),
            ("THE Creatine Creapure", "", "creatine"),
            ("Vitamina D3", "—", "other"),
        ]
        for name, protein_price, expected in cases:
            row = [build_site.Cell("x")] * len(build_site.OLD_HEADINGS)
            row[build_site.PRODUCT] = build_site.Cell(name)
            row[build_site.UNIT_COST] = build_site.Cell(protein_price)
            with self.subTest(name=name):
                self.assertEqual(build_site.product_type(row), expected)

    def test_options_match_the_rows(self):
        for name, html in (("old", FIXTURE), ("new", NEW_FIXTURE)):
            sheet = build_site.parse_sheet(html)
            filters, table = build_site.render_filters(sheet.products), build_site.render_table(sheet)
            for key, label in build_site.PRODUCT_TYPES.items():
                with self.subTest(format=name, type=key):
                    count = table.count(f'data-type="{key}"')
                    self.assertGreater(count, 0)
                    self.assertIn(f"{label} <b>{count}</b>", filters)
        shops = re.findall(r'<option value="([^"]+)"', filters)
        self.assertEqual(len(shops), len(set(shops)))
        self.assertEqual(set(shops), set(re.findall(r'data-shop="([^"]+)"', table)))

    def test_shop_name_is_escaped(self):
        row = [build_site.Cell('A"<b>')] * len(build_site.OLD_HEADINGS)
        row[build_site.RATING] = build_site.Cell("Sin cambios de precio")
        for html in (build_site.render_filters([row]), build_site.render_product(row, build_site.OLD_HEADINGS)):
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
            build_site.build(FIXTURE, output)
            self.assertEqual(
                {path.name for path in output.iterdir()}, {"index.html", *build_site.STATIC_FILES}
            )
            page = (output / "index.html").read_text(encoding="utf-8")
        self.assertIn("100% Whey Protein Isolate (2Kg)", page)
        self.assertIn('<form id="price-filters"', page)
        self.assertNotIn("<iframe", page)
        self.assertNotIn("docs.google.com", page)
        self.assertIn('<link rel="stylesheet" href="tailwind.css">', page)
        self.assertNotIn("<script src=", page)

    def test_writes_nothing_when_the_sheet_is_invalid(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "site"
            with self.assertRaises(BuildError):
                build_site.build("<html></html>", output)
            self.assertFalse(output.exists())


class FetchTests(unittest.TestCase):
    def test_gives_up_after_the_allowed_attempts(self):
        with mock.patch("build_site.time.sleep"), \
             mock.patch("build_site.urllib.request.urlopen", side_effect=OSError("offline")) as urlopen, \
             self.assertRaisesRegex(BuildError, "3 attempts: offline"):
            build_site.fetch_sheet()
        self.assertEqual(urlopen.call_count, build_site.FETCH_ATTEMPTS)


if __name__ == "__main__":
    unittest.main()
