
"""МКР PP. Завдання 01: Розбір HTTP-відповіді."""

import re


def summarize_response(raw: str) -> str:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("Порожня відповідь")

    if "\r\n\r\n" in raw:
        headers_part, body = raw.split("\r\n\r\n", 1)
    else:
        headers_part = raw
        body = ""

    lines = headers_part.split("\r\n")

    match = re.fullmatch(
        r"(HTTP/\S+)\s+([0-9]{3})(?:\s+(.*))?",
        lines[0]
    )

    if not match:
        raise ValueError("Некоректний рядок стану")

    _, code_text, explanation = match.groups()
    code = int(code_text)

    if not 100 <= code <= 599:
        raise ValueError("Некоректний рядок стану")

    explanation = explanation or ""
    headers = {}

    for line in lines[1:]:
        if not line:
            continue

        if ":" not in line:
            raise ValueError(f"Некоректний заголовок: {line}")

        name, value = line.split(":", 1)
        name = name.strip().lower()

        if not name:
            raise ValueError(f"Некоректний заголовок: {line}")

        value = value.strip()

        if name in headers:
            headers[name] += ", " + value
        else:
            headers[name] = value

    content_length = headers.get("content-length")

    if content_length is not None and not re.fullmatch(r"[0-9]+", content_length):
        raise ValueError("Некоректний Content-Length")

    classes = {
        1: "інформаційна",
        2: "успіх",
        3: "перенаправлення",
        4: "помилка клієнта",
        5: "помилка сервера",
    }

    if explanation:
        status = f"Статус: {code} {explanation} ({classes[code // 100]})"
    else:
        status = f"Статус: {code} ({classes[code // 100]})"

    content_type = headers.get("content-type", "")
    content_type = content_type.split(";", 1)[0].strip().lower()

    if not content_type:
        content_type = "немає"

    body_length = len(body.encode("utf-8"))

    if content_length is None:
        length_status = "не вказано"
    elif int(content_length) == body_length:
        length_status = "збігається"
    else:
        length_status = "не збігається"

    return (
        f"{status}\n"
        f"Тип: {content_type}\n"
        f"Довжина тіла: {body_length} байт\n"
        f"Content-Length: {length_status}"
    )