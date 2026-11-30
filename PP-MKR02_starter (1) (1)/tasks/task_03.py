
"""МКР PP. Завдання 03: Який CSS-селектор переможе."""

import re


def css_winner(selectors: list[str]) -> str:
    if not selectors:
        raise ValueError("Порожній список")

    def specificity(selector):
        selector = selector.strip()

        if not selector:
            raise ValueError("Порожній селектор")

        if "(" in selector or ")" in selector or "," in selector:
            raise ValueError(
                f"Непідтримуваний селектор: {selector}"
            )

        # Псевдоелементи із застарілим записом через одну двокрапку.
        pseudo_elements = re.findall(
            r"::[\w-]+|:(?:before|after|first-line|first-letter)\b",
            selector
        )

        # Кількість ідентифікаторів.
        ids = len(re.findall(r"#[\w-]+", selector))

        # Кількість класів.
        classes = len(re.findall(r"\.[\w-]+", selector))

        # Кількість атрибутів.
        attributes = len(re.findall(r"\[[^\]]*\]", selector))

        # Кількість псевдокласів.
        pseudo_classes = len(re.findall(
            r":(?!:)[\w-]+", selector
        ))

        for item in pseudo_elements:
            if item.startswith("::"):
                pseudo_classes -= 1
            else:
                pseudo_classes -= 1

        # Псевдоелементи додаються до третього числа.
        elements = len(pseudo_elements)

        # Видаляємо частини, які вже враховані.
        cleaned = re.sub(r"\[[^\]]*\]", " ", selector)
        cleaned = re.sub(r"#[\w-]+", " ", cleaned)
        cleaned = re.sub(r"\.[\w-]+", " ", cleaned)
        cleaned = re.sub(r"::[\w-]+", " ", cleaned)
        cleaned = re.sub(
            r":(?:before|after|first-line|first-letter)\b",
            " ",
            cleaned
        )
        cleaned = re.sub(r":[\w-]+", " ", cleaned)

        # Рахуємо назви HTML-тегів.
        elements += len(re.findall(
            r"(?<![\w-])[a-zA-Z][\w-]*",
            cleaned
        ))

        return ids, classes + attributes + pseudo_classes, elements

    best_selector = None
    best_specificity = (-1, -1, -1)
    best_number = 0

    for number, selector in enumerate(selectors, start=1):
        current = specificity(selector)

        if current >= best_specificity:
            best_selector = selector.strip()
            best_specificity = current
            best_number = number

    a, b, c = best_specificity

    return (
        f"Переможець: {best_selector} "
        f"({a},{b},{c}); номер: {best_number}"
    )
