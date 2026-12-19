"""Output helpers: JSON serialisation and HTML snippet embedding."""
from __future__ import annotations

import json
from typing import Any


def to_json(schema: Any, indent: int = 2) -> str:
    return json.dumps(schema, indent=indent, ensure_ascii=False)


def to_html_snippet(schema: Any, indent: int = 2) -> str:
    """Return a paste-ready ``<script type="application/ld+json">`` block.

    ``</`` inside string values is escaped so embedded content can never
    break out of the script tag.
    """
    payload = to_json(schema, indent=indent).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{payload}\n</script>'


def to_graph(schemas: list[dict]) -> dict:
    """Combine several schemas into one ``@graph`` document."""
    cleaned = [{k: v for k, v in s.items() if k != "@context"} for s in schemas]
    return {"@context": "https://schema.org", "@graph": cleaned}
