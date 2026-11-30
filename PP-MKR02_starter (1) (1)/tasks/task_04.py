
"""МКР. Завдання 04: Звірка скрипта з DOM."""

from html.parser import HTMLParser
from collections import Counter
import re


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.handlers = []

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()

        for name, value in attrs:
            name = name.lower()

            if name == "id" and value is not None and value.strip():
                self.ids.append(value)

            if name in {
                "onclick", "onchange", "oninput", "onsubmit",
                "onload", "onmouseover", "onmouseout",
                "onkeydown", "onkeyup", "onfocus", "onblur"
            }:
                self.handlers.append((name, tag))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def find_js_ids(js):
    found = []
    i = 0
    length = len(js)

    while i < length:
        # Пропускаємо пробіли.
        if js[i].isspace():
            i += 1
            continue

        # Пропускаємо однорядкові коментарі.
        if js.startswith("//", i):
            end = js.find("\n", i)
            i = length if end == -1 else end + 1
            continue

        # Пропускаємо багаторядкові коментарі.
        if js.startswith("/*", i):
            end = js.find("*/", i + 2)
            i = length if end == -1 else end + 2
            continue

        # Пропускаємо рядки JavaScript.
        if js[i] in ("'", '"', "`"):
            quote = js[i]
            i += 1

            while i < length:
                if js[i] == "\\":
                    i += 2
                elif js[i] == quote:
                    i += 1
                    break
                else:
                    i += 1

            continue

        # Перевіряємо назви двох дозволених методів.
        match = re.match(
            r"(getElementById|querySelector)\b",
            js[i:]
        )

        if match:
            method = match.group(1)
            i += len(method)

            while i < length and js[i].isspace():
                i += 1

            if i >= length or js[i] != "(":
                continue

            i += 1

            while i < length and js[i].isspace():
                i += 1

            if i >= length or js[i] not in ("'", '"'):
                continue

            quote = js[i]
            i += 1
            start = i

            while i < length and js[i] != quote:
                if js[i] == "\\":
                    i += 2
                else:
                    i += 1

            if i >= length:
                continue

            value = js[start:i]
            i += 1

            while i < length and js[i].isspace():
                i += 1

            if i >= length or js[i] != ")":
                continue

            i += 1

            if method == "getElementById":
                if value:
                    found.append(value)

            elif re.fullmatch(r"#[A-Za-z_][A-Za-z0-9_-]*", value):
                found.append(value[1:])

            continue

        i += 1

    return found


def check_script(html: str, js: str) -> list[str]:
    if not isinstance(html, str) or not isinstance(js, str):
        raise ValueError("Очікується рядок")

    parser = PageParser()
    parser.feed(html)

    result = []

    # Ідентифікатори HTML.
    page_ids = parser.ids
    id_counts = Counter(page_ids)

    # Ідентифікатори зі звернень JavaScript.
    js_ids = find_js_ids(js)

    # Група 1: відсутні елементи.
    missing = []

    for element_id in js_ids:
        if element_id not in page_ids and element_id not in missing:
            missing.append(element_id)

    for element_id in missing:
        result.append(f"Немає елемента #{element_id}")

    # Група 2: дублікати id.
    duplicates = []

    for element_id in page_ids:
        if id_counts[element_id] > 1 and element_id not in duplicates:
            duplicates.append(element_id)

    for element_id in duplicates:
        result.append(f"Дубль id: {element_id}")

    # Група 3: вбудовані обробники подій.
    for name, tag in parser.handlers:
        result.append(
            f"Вбудований обробник {name} у <{tag}>"
        )

    return result

