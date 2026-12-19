"""Validation for generated JSON-LD: required fields, URL/date/price checks."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any
from urllib.parse import urlparse

REQUIRED_FIELDS: dict[str, list[str]] = {
    "Organization": ["name"],
    "LocalBusiness": ["name", "address"],
    "Article": ["headline", "author", "datePublished"],
    "FAQPage": ["mainEntity"],
    "Product": ["name", "offers"],
    "BreadcrumbList": ["itemListElement"],
    "HowTo": ["name", "step"],
    "WebSite": ["name", "url"],
    "Person": ["name"],
    "Review": ["itemReviewed", "author", "reviewRating"],
}

# Recommended (warning-level) fields that unlock rich results.
RECOMMENDED_FIELDS: dict[str, list[str]] = {
    "Organization": ["url", "logo", "sameAs"],
    "LocalBusiness": ["telephone", "openingHours", "geo"],
    "Article": ["image", "dateModified", "publisher"],
    "Product": ["description", "image", "brand"],
    "HowTo": ["description", "totalTime"],
    "Person": ["url", "jobTitle", "sameAs"],
}

URL_FIELDS = {"url", "logo", "image", "item", "@id", "sameAs"}
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass
class ValidationResult:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return not self.errors

    def __bool__(self) -> bool:
        return self.is_valid

    def to_dict(self) -> dict:
        return {"valid": self.is_valid, "errors": self.errors,
                "warnings": self.warnings}


def is_valid_url(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    parsed = urlparse(value.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc) \
        and "." in parsed.netloc


def _check_urls(node: Any, path: str, result: ValidationResult) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            child = f"{path}.{key}" if path else key
            if key in URL_FIELDS:
                values = value if isinstance(value, list) else [value]
                for v in values:
                    if isinstance(v, str) and not is_valid_url(v):
                        result.errors.append(f"{child}: invalid URL {v!r}")
            elif key == "email" and isinstance(value, str) \
                    and not EMAIL_RE.match(value):
                result.errors.append(f"{child}: invalid email {value!r}")
            else:
                _check_urls(value, child, result)
    elif isinstance(node, list):
        for i, item in enumerate(node):
            _check_urls(item, f"{path}[{i}]", result)


def _check_date(value: Any, path: str, result: ValidationResult) -> None:
    if value is None:
        return
    try:
        datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return
    except ValueError:
        pass
    try:
        date.fromisoformat(str(value))
    except ValueError:
        result.errors.append(f"{path}: invalid ISO date {value!r}")


def validate_schema(schema: Any) -> ValidationResult:
    """Validate one schema dict (or a list of them, merged)."""
    if isinstance(schema, list):
        merged = ValidationResult()
        for i, item in enumerate(schema):
            r = validate_schema(item)
            merged.errors += [f"[{i}] {e}" for e in r.errors]
            merged.warnings += [f"[{i}] {w}" for w in r.warnings]
        return merged

    if isinstance(schema, dict) and "@graph" in schema:
        items = [{**item, "@context": item.get("@context", schema.get("@context"))}
                 if isinstance(item, dict) else item
                 for item in schema["@graph"]]
        return validate_schema(items)

    result = ValidationResult()
    if not isinstance(schema, dict):
        result.errors.append("schema must be a JSON object")
        return result
    if schema.get("@context") != "https://schema.org":
        result.warnings.append('@context should be "https://schema.org"')
    type_ = schema.get("@type")
    if not type_:
        result.errors.append("missing required field: @type")
        return result
    if type_ not in REQUIRED_FIELDS:
        result.warnings.append(f"unknown @type {type_!r}; only generic checks applied")

    for req in REQUIRED_FIELDS.get(type_, []):
        if schema.get(req) in (None, "", [], {}):
            result.errors.append(f"{type_}: missing required field: {req}")
    for rec in RECOMMENDED_FIELDS.get(type_, []):
        if schema.get(rec) in (None, "", [], {}):
            result.warnings.append(f"{type_}: recommended field missing: {rec}")

    _check_urls(schema, "", result)
    for date_field in ("datePublished", "dateModified", "foundingDate"):
        _check_date(schema.get(date_field), date_field, result)

    # Type-specific deep checks
    if type_ == "FAQPage":
        for i, q in enumerate(schema.get("mainEntity") or []):
            if not q.get("name"):
                result.errors.append(f"mainEntity[{i}]: missing question name")
            if not (q.get("acceptedAnswer") or {}).get("text"):
                result.errors.append(f"mainEntity[{i}]: missing acceptedAnswer.text")
    if type_ == "BreadcrumbList":
        for i, item in enumerate(schema.get("itemListElement") or []):
            if item.get("position") != i + 1:
                result.errors.append(
                    f"itemListElement[{i}]: position should be {i + 1}")
            if not item.get("name"):
                result.errors.append(f"itemListElement[{i}]: missing name")
    if type_ == "Product":
        offers = schema.get("offers") or {}
        price = offers.get("price")
        if price is not None:
            try:
                if float(price) < 0:
                    result.errors.append("offers.price: must be >= 0")
            except (TypeError, ValueError):
                result.errors.append(f"offers.price: not a number {price!r}")
        if price is not None and not offers.get("priceCurrency"):
            result.errors.append("offers.priceCurrency: required when price is set")
        rating = (schema.get("aggregateRating") or {}).get("ratingValue")
        if rating is not None and not (0 <= float(rating) <= 5):
            result.errors.append("aggregateRating.ratingValue: must be 0-5")
    if type_ == "HowTo":
        for i, step in enumerate(schema.get("step") or []):
            if not (step.get("text") or step.get("name")):
                result.errors.append(f"step[{i}]: missing text")
    if type_ == "Review":
        rating = (schema.get("reviewRating") or {}).get("ratingValue")
        if rating is None:
            result.errors.append("reviewRating.ratingValue: missing")
        elif not (0 <= float(rating) <= 5):
            result.errors.append("reviewRating.ratingValue: must be 0-5")
    if type_ == "Article" and len(str(schema.get("headline", ""))) > 110:
        result.warnings.append("headline: longer than 110 characters (Google guideline)")
    return result
