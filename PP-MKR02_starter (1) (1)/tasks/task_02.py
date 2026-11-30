"""МКР PP. Завдання 02: Аудит HTML-сторінки."""

from html.parser import HTMLParser


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title_found = False
        self.title_text = ""
        self.lang = ""
        self.images = []
        self.headings = []
        self.scripts = []
        self.in_title = False
        self.in_head = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag == "html":
            self.lang = attrs.get("lang", "") or ""

        if tag == "head":
            self.in_head = True

        if tag == "body":
            self.in_head = False

        if tag == "title" and not self.title_found:
            self.title_found = True
            self.in_title = True

        if tag == "img":
            self.images.append(attrs)

        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings.append(int(tag[1]))

        if tag == "script" and self.in_head and attrs.get("src"):
            script_type = (attrs.get("type") or "").strip().lower()
            if "defer" not in attrs and "async" not in attrs and script_type != "module":
                self.scripts.append(attrs["src"])

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

        if tag in ("head", "body"):
            self.in_head = False

    def handle_data(self, data):
        if self.in_title:
            self.title_text += data


def page_audit(html: str) -> list[str]:
    if not isinstance(html, str):
        raise ValueError("Очікується рядок")

    parser = PageParser()
    parser.feed(html)

    result = []

    if not parser.title_found or not parser.title_text.strip():
        result.append("Немає заголовка title")

    if not parser.lang.strip():
        result.append("Немає атрибута lang у html")

    for img in parser.images:
        if "alt" not in img:
            src = img.get("src") or "(без src)"
            result.append(f"Зображення без alt: {src}")

    if parser.headings:
        if parser.headings[0] != 1:
            result.append(
                f"Перший заголовок h{parser.headings[0]}, а не h1"
            )

        for previous, current in zip(
            parser.headings, parser.headings[1:]
        ):
            if current > previous + 1:
                result.append(
                    f"Пропуск рівня заголовка: h{previous} -> h{current}"
                )

        count_h1 = parser.headings.count(1)
        if count_h1 > 1:
            result.append(f"Кілька h1: {count_h1}")

    for src in parser.scripts:
        result.append(f"Блокувальний скрипт у head: {src}")

    return result