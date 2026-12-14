"""Helpers for turning staff-entered admin text into lists."""


def split_list_field(text):
    """
    Split a staff-entered text field into a list of items.

    Rule: if the text has more than one line, every line is one item and
    commas inside a line are kept as punctuation. A single line with no line
    breaks is still split on commas, so older entries written as
    "a, b, c" keep working.

        "Branding at venue, entrance and stage\\nTwo VIP passes"
            -> ["Branding at venue, entrance and stage", "Two VIP passes"]
        "Logo on website, Two VIP passes"
            -> ["Logo on website", "Two VIP passes"]

    To keep a comma in a one-item field, end the item with a line break
    (press Enter once after it).
    """
    if not text:
        return []
    normalized = text.replace('\r\n', '\n').replace('\r', '\n')
    if '\n' in normalized:
        parts = normalized.split('\n')
    else:
        parts = normalized.split(',')
    return [part.strip() for part in parts if part.strip()]
