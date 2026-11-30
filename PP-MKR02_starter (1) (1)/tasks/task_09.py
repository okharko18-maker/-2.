
"""МКР. Завдання 09: Агрегатор журналу з файлу."""


def summarize_log(path: str) -> tuple:
    summaries = {}
    errors = []

    with open(path, "r", encoding="utf-8") as file:
        line_number = 0

        for line in file:
            line = line.strip()

            # Порожні рядки пропускаємо і не нумеруємо.
            if not line:
                continue

            line_number += 1
            parts = [part.strip() for part in line.split(";")]

            # Перевірка кількості полів.
            if len(parts) != 3:
                errors.append(
                    f"Рядок {line_number}: очікується 3 поля"
                )
                continue

            level, service, milliseconds = parts

            # Перевірка рівня.
            if level not in ("INFO", "WARN", "ERROR"):
                errors.append(
                    f"Рядок {line_number}: некоректний рівень"
                )
                continue

            # Перевірка назви сервісу.
            if not service:
                errors.append(
                    f"Рядок {line_number}: порожній сервіс"
                )
                continue

            # Перевірка часу — лише цифри.
            if not milliseconds.isascii() or not milliseconds.isdigit():
                errors.append(
                    f"Рядок {line_number}: некоректний час"
                )
                continue

            milliseconds = int(milliseconds)

            if service not in summaries:
                summaries[service] = {
                    "count": 0,
                    "total": 0,
                    "max_ms": milliseconds
                }

            summaries[service]["count"] += 1
            summaries[service]["total"] += milliseconds
            summaries[service]["max_ms"] = max(
                summaries[service]["max_ms"],
                milliseconds
            )

    # Обчислюємо середній час.
    result = {}

    for service, values in summaries.items():
        result[service] = {
            "count": values["count"],
            "avg_ms": round(
                values["total"] / values["count"], 2
            ),
            "max_ms": values["max_ms"]
        }

    return result, errors
