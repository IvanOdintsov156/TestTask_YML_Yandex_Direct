from datetime import datetime
from decimal import Decimal, InvalidOperation
import sys
import xml.etree.ElementTree as ET


CATEGORIES = [
    {
        "id": 1,
        "name": "Чай",
        "is_active": True,
    },
    {
        "id": 2,
        "name": "Посуда",
        "is_active": True,
    },
    {
        "id": 3,
        "name": "Подарочные наборы",
        "is_active": False,
    },
]

PRODUCTS = [
    {
        "id": 101,
        "name": 'Чай "Лес & травы" <сбор №1>',
        "slug": "les-i-travy",
        "category_id": 1,
        "price": "490.00",
        "old_price": "590.00",
        "stock": 12,
        "description": "Вкус: мята & чабрец > классический чай",
        "image_url": "https://example.test/media/tea-101.jpg",
        "is_active": True,
    },
    {
        "id": 102,
        "name": "Чайник стеклянный",
        "slug": "glass-teapot",
        "category_id": 2,
        "price": "1500.00",
        "old_price": "1400.00",
        "stock": 0,
        "description": "Стеклянный чайник объёмом 800 мл",
        "image_url": "https://example.test/media/teapot-102.jpg",
        "is_active": True,
    },
    {
        "id": 103,
        "name": "Скрытый товар",
        "slug": "hidden-product",
        "category_id": 1,
        "price": "350.00",
        "old_price": None,
        "stock": 5,
        "description": "Товар отключён администратором",
        "image_url": "https://example.test/media/product-103.jpg",
        "is_active": False,
    },
    {
        "id": 104,
        "name": "Пробник чая",
        "slug": "tea-sample",
        "category_id": 1,
        "price": "0.00",
        "old_price": None,
        "stock": 30,
        "description": "Бесплатный пробник",
        "image_url": "https://example.test/media/product-104.jpg",
        "is_active": True,
    },
    {
        "id": 105,
        "name": "Чашка фарфоровая",
        "slug": "porcelain-cup",
        "category_id": 2,
        "price": "700.00",
        "old_price": "900.00",
        "stock": 4,
        "description": "Фарфоровая чашка",
        "image_url": None,
        "is_active": True,
    },
    {
        "id": 106,
        "name": "Подарочный набор",
        "slug": "gift-set",
        "category_id": 3,
        "price": "2500.00",
        "old_price": "3000.00",
        "stock": 2,
        "description": "Товар находится в неактивной категории",
        "image_url": "https://example.test/media/product-106.jpg",
        "is_active": True,
    },
    {
        "id": 107,
        "name": "Чай улун молочный",
        "slug": "milk-oolong",
        "category_id": 1,
        "price": "700.50",
        "old_price": None,
        "stock": 3,
        "description": "",
        "image_url": "https://example.test/media/product-107.jpg",
        "is_active": True,
    },
]


SHOP_URL = "https://example.test"
PRICE_PRECISION = Decimal("0.01")


def _format_generated_at(generated_at):
    if not hasattr(generated_at, "strftime"):
        raise TypeError("generated_at must support strftime()")

    return generated_at.strftime("%Y-%m-%d %H:%M")


def _to_decimal(value):
    if value is None:
        return None

    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None

    if not result.is_finite():
        return None

    return result


def _format_price(value):
    return str(value.quantize(PRICE_PRECISION))


def _is_valid_image_url(value):
    return isinstance(value, str) and value.startswith(("http://", "https://"))


def _is_present_text(value):
    return isinstance(value, str) and bool(value.strip())


def _stock_to_available(stock):
    quantity = _to_decimal(stock)
    return "true" if quantity is not None and quantity > 0 else "false"


def _active_categories(categories):
    result = {}

    for category in categories:
        if not isinstance(category, dict):
            continue
        if not category.get("is_active"):
            continue
        if category.get("id") is None:
            continue
        if not _is_present_text(category.get("name")):
            continue

        result[category["id"]] = category

    return result


def _eligible_products(products, active_categories):
    filtered = []
    used_ids = set()

    for product in products:
        if not isinstance(product, dict):
            continue

        product_id = product.get("id")
        category = active_categories.get(product.get("category_id"))
        price = _to_decimal(product.get("price"))

        if product_id is None or product_id in used_ids:
            continue
        if not product.get("is_active"):
            continue
        if category is None:
            continue
        if not _is_present_text(product.get("name")):
            continue
        if not _is_present_text(product.get("slug")):
            continue
        if price is None or price <= 0:
            continue
        if not _is_valid_image_url(product.get("image_url")):
            continue

        filtered.append((product, category, price))
        used_ids.add(product_id)

    return sorted(filtered, key=lambda item: item[0]["id"])


def build_yml(products, categories, generated_at):
    active_categories = _active_categories(categories)
    feed_products = _eligible_products(products, active_categories)

    root = ET.Element("yml_catalog", {"date": _format_generated_at(generated_at)})
    shop = ET.SubElement(root, "shop")
    ET.SubElement(shop, "name").text = "Test Shop"
    ET.SubElement(shop, "company").text = "Test Company"
    ET.SubElement(shop, "url").text = SHOP_URL

    currencies = ET.SubElement(shop, "currencies")
    ET.SubElement(currencies, "currency", {"id": "RUB", "rate": "1"})

    category_ids = sorted({category["id"] for _, category, _ in feed_products})
    categories_element = ET.SubElement(shop, "categories")
    for category_id in category_ids:
        category = active_categories[category_id]
        ET.SubElement(
            categories_element,
            "category",
            {"id": str(category["id"])},
        ).text = category["name"]

    offers = ET.SubElement(shop, "offers")
    for product, _, price in feed_products:
        offer = ET.SubElement(
            offers,
            "offer",
            {
                "id": str(product["id"]),
                "available": _stock_to_available(product.get("stock")),
            },
        )
        ET.SubElement(offer, "url").text = (
            f"{SHOP_URL}/products/{product['slug']}/"
        )
        ET.SubElement(offer, "price").text = _format_price(price)

        old_price = _to_decimal(product.get("old_price"))
        if old_price is not None and old_price > 0 and old_price > price:
            ET.SubElement(offer, "oldprice").text = _format_price(old_price)

        ET.SubElement(offer, "currencyId").text = "RUB"
        ET.SubElement(offer, "categoryId").text = str(product["category_id"])
        ET.SubElement(offer, "picture").text = product["image_url"]
        ET.SubElement(offer, "name").text = product["name"]

        description = product.get("description")
        if _is_present_text(description):
            ET.SubElement(offer, "description").text = description

    return ET.tostring(
        root,
        encoding="UTF-8",
        xml_declaration=True,
        short_empty_elements=True,
    ).decode("UTF-8")


if __name__ == "__main__":
    result = build_yml(
        products=PRODUCTS,
        categories=CATEGORIES,
        generated_at=datetime(2026, 6, 18, 12, 0),
    )
    sys.stdout.buffer.write(result.encode("UTF-8"))
    sys.stdout.buffer.write(b"\n")
