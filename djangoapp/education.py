"""Education table helpers (UG / PG / Ph.D / Post Ph.D -> subject, institution, year).

The table is stored as a small JSON string in the ``education`` text field so the
same structure works on every department staff model and on faculty accounts.
"""
import json

LEVELS = [('UG', 'UG'), ('PG', 'PG'), ('PHD', 'Ph.D'), ('POSTPHD', 'Post Ph.D')]
FIELDS = ('subject', 'institution', 'year')


def field_name(level, field):
    return f'edu_{level}_{field}'


def parse(text):
    """Return {level: {subject, institution, year}} for all four levels."""
    try:
        data = json.loads(text) if text else {}
    except (TypeError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    return {
        level: {f: str((data.get(level) or {}).get(f, '') or '').strip() for f in FIELDS}
        for level, _ in LEVELS
    }


def dump(get):
    """Build the stored JSON from ``get(name) -> str`` (e.g. request.POST.get)."""
    data = {
        level: {f: (get(field_name(level, f)) or '').strip() for f in FIELDS}
        for level, _ in LEVELS
    }
    if not any(v for row in data.values() for v in row.values()):
        return ''
    return json.dumps(data)


def rows(text):
    """Non-empty rows for display, in UG -> Post Ph.D order."""
    parsed = parse(text)
    return [
        {'degree': label, **parsed[level]}
        for level, label in LEVELS
        if any(parsed[level].values())
    ]


def form_rows(text):
    """All four rows for edit forms (with input names) so empty ones can be filled."""
    parsed = parse(text)
    return [
        {
            'level': level, 'degree': label,
            **{f: parsed[level][f] for f in FIELDS},
            **{f'name_{f}': field_name(level, f) for f in FIELDS},
        }
        for level, label in LEVELS
    ]
