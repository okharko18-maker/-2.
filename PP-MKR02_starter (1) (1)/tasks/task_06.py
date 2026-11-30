
"""МКР PP. Завдання 06: Ввічливий збір каталогу."""

import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser


def scrape_catalog(base_url: str, max_pages: int = 20) -> list[dict]:
    if not isinstance(base_url, str) or not base_url.strip():
        raise ValueError("Некоректна базова адреса")

    if not isinstance(max_pages, int) or max_pages < 1:
        raise ValueError("Некоректна кількість сторінок")

    base_url = base_url.rstrip("/")
    headers = {"User-Agent": "ClassBot/1.0"}

    # Отримуємо правила robots.txt.
    robots_url = urljoin(base_url + "/", "robots.txt")

    robots_response = requests.get(
        robots_url,
        headers=headers,
        timeout=10
    )

    robots = RobotFileParser()
    robots.set_url(robots_url)

    if robots_response.status_code == 200:
        robots.parse(robots_response.text.splitlines())
    elif robots_response.status_code == 404:
        robots.parse([])
    else:
        raise ValueError(
            f"Не вдалося отримати robots.txt: "
            f"{robots_response.status_code}"
        )

    current_url = urljoin(base_url + "/", "catalog")

    visited_pages = set()
    visited_products = set()
    items = []

    for _ in range(max_pages):
        if current_url in visited_pages:
            break

        # Не відвідуємо сторінки, заборонені robots.txt.
        if not robots.can_fetch("ClassBot/1.0", current_url):
            break

        visited_pages.add(current_url)

        response = requests.get(
            current_url,
            headers=headers,
            timeout=10
        )

        if response.status_code != 200:
            break

        soup = BeautifulSoup(response.text, "html.parser")

        # Збираємо товари зі сторінки.
        for product in soup.select("div.product"):
            name_link = product.select_one("a.name[href]")
            price_element = product.select_one("span.price")

            if name_link is None or price_element is None:
                continue

            name = name_link.get_text(strip=True)

            price_text = price_element.get_text(strip=True)
            price_text = price_text.replace("грн", "")
            price_text = price_text.replace("\xa0", "")
            price_text = re.sub(r"\s+", "", price_text)
            price_text = price_text.replace(",", ".")

            if not re.fullmatch(r"\d+(?:\.\d+)?", price_text):
                continue

            price = float(price_text)
            product_url = urljoin(current_url, name_link["href"])

            if product_url in visited_products:
                continue

            visited_products.add(product_url)

            stock_element = product.select_one("span.stock")
            stock_text = (
                stock_element.get_text(strip=True).lower()
                if stock_element is not None
                else ""
            )

            in_stock = (
                "в наявності" in stock_text
                and "немає" not in stock_text
                and "нема" not in stock_text
            )

            items.append({
                "name": name,
                "price": price,
                "in_stock": in_stock,
                "url": product_url
            })

        # Шукаємо наступну сторінку.
        next_link = soup.select_one('a[rel~="next"][href]')

        if next_link is None:
            break

        next_url = urljoin(current_url, next_link["href"])

        if next_url in visited_pages:
            break

        current_url = next_url

    return items
