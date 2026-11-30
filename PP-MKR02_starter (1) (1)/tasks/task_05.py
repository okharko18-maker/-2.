
"""МКР PP. Завдання 05: Ланцюжок перенаправлень."""

import requests
from urllib.parse import urljoin, urlsplit


def trace_redirects(base_url: str, path: str, max_hops: int = 5) -> str:
    redirect_codes = {301, 302, 303, 307, 308}

    base = base_url.rstrip("/")
    current_path = path

    visited = {current_path}
    steps = []
    redirects = 0

    base_host = urlsplit(base).netloc

    while True:
        current_url = base + current_path

        response = requests.get(
            current_url,
            allow_redirects=False,
            timeout=5
        )

        code = response.status_code

        # Якщо це не перенаправлення — завершуємо ланцюжок.
        if code not in redirect_codes:
            steps.append(
                f"Крок {len(steps) + 1}: {current_path} -> {code}"
            )
            steps.append(
                f"Результат: {code}; перенаправлень: {redirects}"
            )
            return "\n".join(steps)

        # Перевіряємо наявність Location.
        location = response.headers.get("Location")

        if not location:
            raise ValueError(
                f"Немає Location у відповіді {code}"
            )

        # Отримуємо повну нову адресу.
        new_url = urljoin(current_url, location)
        parsed = urlsplit(new_url)

        # Перевіряємо, чи не веде адреса на інший хост.
        if parsed.netloc != base_host:
            raise ValueError(
                f"Перенаправлення за межі сервера: {new_url}"
            )

        # Беремо тільки шлях і запит, без хоста та фрагмента.
        new_path = parsed.path or "/"

        if parsed.query:
            new_path += "?" + parsed.query

        # Перевіряємо цикл перенаправлень.
        if new_path in visited:
            raise ValueError(
                f"Цикл перенаправлень: {new_path}"
            )

        # Перевіряємо максимальну кількість перенаправлень.
        if redirects >= max_hops:
            raise ValueError(
                f"Забагато перенаправлень: більше {max_hops}"
            )

        steps.append(
            f"Крок {len(steps) + 1}: "
            f"{current_path} -> {code} -> {new_path}"
        )

        visited.add(new_path)
        current_path = new_path
        redirects += 1
