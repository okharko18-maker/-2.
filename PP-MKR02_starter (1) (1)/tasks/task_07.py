
"""МКР PP. Завдання 07: Виторг за містами."""


def revenue_by_city(payload: dict) -> list[str]:
    # 1. Перевіряємо статус API.
    status = payload.get("status")

    if status != "ok":
        raise ValueError(f"Помилка API: {status}")

    # 2. Перевіряємо наявність списку замовлень.
    data = payload.get("data")

    if not isinstance(data, list):
        raise ValueError("Немає даних")

    cities = {}
    seen_ids = set()

    # 3. Обробляємо замовлення.
    for order in data:
        order_id = order.get("id")

        # Повторні ID повністю ігноруємо.
        if order_id in seen_ids:
            continue

        seen_ids.add(order_id)

        # Враховуємо лише оплачені замовлення.
        if order.get("status") != "paid":
            continue

        customer = order.get("customer")
        city = "Невідомо"

        if isinstance(customer, dict):
            customer_city = customer.get("city")

            if customer_city is not None and str(customer_city).strip():
                city = str(customer_city).strip()

        # 4. Обчислюємо суму замовлення.
        order_total = 0

        for item in order.get("items", []):
            qty = item.get("qty")
            price_kop = item.get("price_kop")
            discount = item.get("discount", 0)

            if (
                not isinstance(qty, (int, float))
                or not isinstance(price_kop, (int, float))
                or not isinstance(discount, (int, float))
                or qty <= 0
                or price_kop < 0
                or not 0 <= discount <= 100
            ):
                raise ValueError(
                    f"Некоректна позиція в замовленні {order_id}"
                )

            # Кожну позицію округлюємо вниз окремо.
            item_total = int(
                qty * price_kop * (100 - discount) // 100
            )

            order_total += item_total

        # 5. Додаємо результат до відповідного міста.
        if city not in cities:
            cities[city] = {
                "count": 0,
                "revenue": 0
            }

        cities[city]["count"] += 1
        cities[city]["revenue"] += order_total

    # 6. Якщо оплачених замовлень немає.
    if not cities:
        return ["Немає оплачених замовлень"]

    # Форматування суми у гривнях.
    def format_money(kop):
        hryvnias = kop // 100
        kopecks = kop % 100

        formatted_hryvnias = f"{hryvnias:,}".replace(",", " ")

        return f"{formatted_hryvnias},{kopecks:02d}"

    # 7. Сортуємо міста за виторгом, потім за назвою.
    sorted_cities = sorted(
        cities.items(),
        key=lambda entry: (
            -entry[1]["revenue"],
            entry[0]
        )
    )

    result = []
    total_count = 0
    total_revenue = 0

    for city, values in sorted_cities:
        count = values["count"]
        revenue = values["revenue"]

        result.append(
            f"{city}: {count} замовл., "
            f"{format_money(revenue)} грн"
        )

        total_count += count
        total_revenue += revenue

    # 8. Додаємо загальний підсумок.
    result.append(
        f"Усього: {total_count} замовл., "
        f"{format_money(total_revenue)} грн"
    )

    return result
