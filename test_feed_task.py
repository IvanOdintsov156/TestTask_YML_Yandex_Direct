from datetime import datetime
import unittest
import xml.etree.ElementTree as ET

from feed_task import CATEGORIES, PRODUCTS, build_yml


class BuildYmlTests(unittest.TestCase):
    def setUp(self):
        self.xml = build_yml(
            products=PRODUCTS,
            categories=CATEGORIES,
            generated_at=datetime(2026, 6, 18, 12, 0),
        )
        self.root = ET.fromstring(self.xml)

    def offers_by_id(self):
        offers = self.root.findall("./shop/offers/offer")
        return {offer.attrib["id"]: offer for offer in offers}

    def test_returns_parseable_yml_document_with_formatted_date(self):
        self.assertEqual(self.root.tag, "yml_catalog")
        self.assertEqual(self.root.attrib["date"], "2026-06-18 12:00")
        self.assertIsNotNone(self.root.find("./shop/currencies/currency"))

    def test_declares_utf8_xml_document(self):
        declaration = self.xml.split("?>", 1)[0]

        self.assertTrue(self.xml.startswith("<?xml "))
        self.assertIn("encoding='UTF-8'", declaration)

    def test_includes_only_valid_products_sorted_by_id(self):
        offers = self.root.findall("./shop/offers/offer")

        self.assertEqual(
            [offer.attrib["id"] for offer in offers],
            ["101", "102", "107"],
        )

    def test_includes_only_used_active_categories_once_sorted_by_id(self):
        categories = self.root.findall("./shop/categories/category")

        self.assertEqual(
            [(category.attrib["id"], category.text) for category in categories],
            [("1", "Чай"), ("2", "Посуда")],
        )

    def test_sets_available_from_stock(self):
        offers = self.offers_by_id()

        self.assertEqual(offers["101"].attrib["available"], "true")
        self.assertEqual(offers["102"].attrib["available"], "false")
        self.assertEqual(offers["107"].attrib["available"], "true")

    def test_formats_prices_with_dot_and_two_decimal_places(self):
        offers = self.offers_by_id()

        self.assertEqual(offers["101"].findtext("price"), "490.00")
        self.assertEqual(offers["102"].findtext("price"), "1500.00")
        self.assertEqual(offers["107"].findtext("price"), "700.50")

    def test_adds_oldprice_only_when_it_is_greater_than_current_price(self):
        offers = self.offers_by_id()

        self.assertEqual(offers["101"].findtext("oldprice"), "590.00")
        self.assertIsNone(offers["102"].find("oldprice"))
        self.assertIsNone(offers["107"].find("oldprice"))

    def test_escapes_special_characters_without_changing_parsed_text(self):
        offer = self.offers_by_id()["101"]

        self.assertEqual(
            offer.findtext("name"),
            'Чай "Лес & травы" <сбор №1>',
        )
        self.assertEqual(
            offer.findtext("description"),
            "Вкус: мята & чабрец > классический чай",
        )

    def test_omits_empty_description(self):
        offer = self.offers_by_id()["107"]

        self.assertIsNone(offer.find("description"))

    def test_skips_malformed_products_without_breaking_feed(self):
        products = PRODUCTS + [
            object(),
            {
                "id": 108,
                "name": "Некорректный товар",
                "slug": "broken-product",
                "category_id": 1,
                "price": "not-a-price",
                "old_price": None,
                "stock": 1,
                "description": "Цена не является числом",
                "image_url": "https://example.test/media/broken.jpg",
                "is_active": True,
            },
        ]

        xml = build_yml(
            products=products,
            categories=CATEGORIES,
            generated_at=datetime(2026, 6, 18, 12, 0),
        )
        root = ET.fromstring(xml)
        offers = root.findall("./shop/offers/offer")

        self.assertEqual(
            [offer.attrib["id"] for offer in offers],
            ["101", "102", "107"],
        )


if __name__ == "__main__":
    unittest.main()
