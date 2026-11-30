
"""МКР. Завдання 10: Конвертер JSON і CSV."""

import json
import csv
import io


def records_to_json(records: list) -> str:
    """Перетворює список записів на JSON."""
    items = []

    for record in records:
        item = {
            "name": record["name"],
            "qty": record["qty"],
            "price": record["price"],
            "total": round(record["qty"] * record["price"], 2)
        }
        items.append(item)

    data = {"items": items}

    return json.dumps(data, indent=2, ensure_ascii=False)


def json_to_csv(text: str) -> str:
    """Перетворює JSON на CSV."""
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        raise ValueError("Некоректний JSON")

    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        raise ValueError("Відсутній ключ items")

    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")

    writer.writerow(["name", "qty", "price", "total"])

    for item in data["items"]:
        for field in ("name", "qty", "price"):
            if not isinstance(item, dict) or field not in item:
                raise ValueError(f"Відсутнє поле: {field}")

        name = item["name"]
        qty = item["qty"]
        price = item["price"]
        total = round(qty * price, 2)

        writer.writerow([
            name,
            qty,
            f"{price:.2f}",
            f"{total:.2f}"
        ])

    return output.getvalue()
