def join_pt(items: list[str]) -> str:
    items = [i for i in items if i]
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " e " + items[-1]


def capitalize_first(text: str) -> str:
    return text[:1].upper() + text[1:] if text else text

