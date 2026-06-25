Решение тестового задания
## Что сделано

- Исходные данные `CATEGORIES` и `PRODUCTS` оставлены без изменений.
- Исправлена функция `build_yml(products, categories, generated_at)`.
- XML формируется через `xml.etree.ElementTree`, без ручной конкатенации тегов.
- Добавлена фильтрация товаров по условиям задания.
- Некорректные записи пропускаются по явным правилам и не ломают весь фид.
- Категории выводятся только для товаров, реально попавших в фид, без дублей.
- Цены форматируются с точкой и двумя знаками после точки.
- `oldprice` выводится только если старая цена строго больше текущей.
- Атрибут `available` принимает только значения `true` или `false`.
- Специальные символы безопасно экранируются XML-парсером.
- Пустое описание не добавляется в XML.
- Добавлены автоматические тесты.
- Добавлен пример подключения функции к Django view.

## Структура

```text
.
├── feed_task.py
├── test_feed_task.py
├── django_view_example.py
├── README.md
└── .gitignore
```

## Требования

Для запуска основной функции и тестов достаточно Python 3.10+.

Внешние зависимости не требуются: используется только стандартная библиотека
Python. Django нужен только для реального использования примера из
`django_view_example.py`; тесты и генератор фида от него не зависят.

## Как запустить тесты

```bash
python -m unittest -v
```


## Как посмотреть XML

```bash
python feed_task.py
```

В сформированный фид должны попасть только товары:

```text
101, 102, 107
```

Категории в фиде:

```text
1 - Чай
2 - Посуда
```

Дата генерации для примера из `__main__`:

```xml
<yml_catalog date="2026-06-18 12:00">
```

## Быстрая проверка XML-парсинга

```bash
python -c "from datetime import datetime; import xml.etree.ElementTree as ET; from feed_task import PRODUCTS, CATEGORIES, build_yml; xml = build_yml(PRODUCTS, CATEGORIES, datetime(2026, 6, 18, 12, 0)); ET.fromstring(xml); print('XML OK')"
```

Ожидаемый вывод:

```text
XML OK
```

## Django view

Пример подключения находится в файле `django_view_example.py`.

Идея подключения:

```python
from django.http import HttpResponse
from django.utils import timezone

from feed_task import CATEGORIES, PRODUCTS, build_yml


def yml_feed_view(request):
    xml = build_yml(
        products=PRODUCTS,
        categories=CATEGORIES,
        generated_at=timezone.now(),
    )
    return HttpResponse(xml, content_type="application/xml; charset=utf-8")
```
