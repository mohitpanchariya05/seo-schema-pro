"""SEO Schema Pro — zero-dependency Schema.org JSON-LD generator & validator.

By Mohit Panchariya, Vector Insight Global.
"""
from .core import to_graph, to_html_snippet, to_json
from .generators import (
    GENERATORS, article, breadcrumb_list, faq_page, generate, generate_bulk,
    how_to, local_business, organization, person, product, review, website,
)
from .validators import ValidationResult, is_valid_url, validate_schema

__version__ = "1.0.0"
__author__ = "Mohit Panchariya"
__all__ = [
    "GENERATORS", "ValidationResult", "__version__", "article",
    "breadcrumb_list", "faq_page", "generate", "generate_bulk", "how_to",
    "is_valid_url", "local_business", "organization", "person", "product",
    "review", "to_graph", "to_html_snippet", "to_json", "validate_schema",
    "website",
]
