"""Runnable demo: python examples/demo.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from seo_schema_pro import (  # noqa: E402
    faq_page, organization, product, to_html_snippet, validate_schema,
)

org = organization(
    name="Vector Insight Global",
    url="https://www.vectorinsightglobal.com",
    logo="https://www.vectorinsightglobal.com/logo.png",
    founder="Mohit Panchariya",
    same_as=["https://github.com/mohitpanchariya05"],
)
faq = faq_page(faqs=[{"question": "What is GEO?",
                      "answer": "Generative Engine Optimization."}])
book = product(
    name="Get Cited, Get Clients",
    description="Beginner guide to AI search visibility.",
    brand="Vector Insight Global",
    offers={"price": 999, "price_currency": "INR",
            "availability": "https://schema.org/InStock"},
    aggregate_rating={"rating_value": 4.8, "review_count": 12},
)

for schema in (org, faq, book):
    result = validate_schema(schema)
    print(f"{schema['@type']}: valid={result.is_valid} warnings={result.warnings}")
    print(to_html_snippet(schema))
    print()
