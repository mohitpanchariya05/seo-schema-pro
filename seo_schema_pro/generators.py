"""JSON-LD schema generators for Schema.org types.

Zero dependencies — Python standard library only.
Every generator returns a plain ``dict`` ready for ``json.dumps`` or
:func:`seo_schema_pro.core.to_html_snippet`.
"""
from __future__ import annotations

from typing import Any, Iterable, Mapping, Sequence

CONTEXT = "https://schema.org"


def _clean(value: Any) -> Any:
    """Recursively drop None / empty-string / empty-collection values."""
    if isinstance(value, Mapping):
        return {k: _clean(v) for k, v in value.items()
                if v is not None and v != "" and v != [] and v != {}}
    if isinstance(value, (list, tuple)):
        return [_clean(v) for v in value if v is not None and v != ""]
    return value


def _base(type_: str, fields: Mapping[str, Any]) -> dict:
    return _clean({"@context": CONTEXT, "@type": type_, **fields})


def _person(value: Any) -> Any:
    if isinstance(value, str):
        return {"@type": "Person", "name": value}
    if isinstance(value, Mapping) and "@type" not in value:
        return {"@type": "Person", **value}
    return value


def _org(value: Any) -> Any:
    if isinstance(value, str):
        return {"@type": "Organization", "name": value}
    if isinstance(value, Mapping) and "@type" not in value:
        return {"@type": "Organization", **value}
    return value


def _address(value: Any) -> Any:
    if isinstance(value, str):
        return {"@type": "PostalAddress", "streetAddress": value}
    if isinstance(value, Mapping) and "@type" not in value:
        return {"@type": "PostalAddress", **value}
    return value


# ---------------------------------------------------------------- generators
def organization(name=None, url=None, logo=None, description=None, email=None,
                 telephone=None, address=None, same_as=None,
                 founding_date=None, founder=None, **extra) -> dict:
    return _base("Organization", {
        "name": name, "url": url, "logo": logo, "description": description,
        "email": email, "telephone": telephone,
        "address": _address(address) if address else None,
        "sameAs": list(same_as) if same_as else None,
        "foundingDate": founding_date,
        "founder": _person(founder) if founder else None, **extra})


def local_business(name=None, url=None, telephone=None, address=None,
                   opening_hours=None, price_range=None, geo=None,
                   image=None, description=None, email=None,
                   same_as=None, **extra) -> dict:
    geo_obj = None
    if geo:
        geo_obj = geo if isinstance(geo, Mapping) and "@type" in geo else {
            "@type": "GeoCoordinates",
            "latitude": geo.get("latitude") if isinstance(geo, Mapping) else geo[0],
            "longitude": geo.get("longitude") if isinstance(geo, Mapping) else geo[1]}
    return _base("LocalBusiness", {
        "name": name, "url": url, "telephone": telephone, "email": email,
        "address": _address(address) if address else None,
        "openingHours": opening_hours, "priceRange": price_range,
        "geo": geo_obj, "image": image, "description": description,
        "sameAs": list(same_as) if same_as else None, **extra})


def article(headline=None, author=None, date_published=None, date_modified=None,
            image=None, description=None, url=None, publisher=None,
            **extra) -> dict:
    return _base("Article", {
        "headline": headline,
        "author": _person(author) if author else None,
        "datePublished": date_published, "dateModified": date_modified,
        "image": image, "description": description,
        "mainEntityOfPage": {"@type": "WebPage", "@id": url} if url else None,
        "publisher": _org(publisher) if publisher else None, **extra})


def faq_page(faqs: Sequence[Mapping[str, str]] = None, questions=None,
             **extra) -> dict:
    items = faqs or questions or []
    entities = []
    for item in items:
        q = item.get("question") or item.get("name") or item.get("q")
        a = item.get("answer") or item.get("text") or item.get("a")
        entities.append({"@type": "Question", "name": q,
                         "acceptedAnswer": {"@type": "Answer", "text": a}})
    return _base("FAQPage", {"mainEntity": entities, **extra})


def product(name=None, description=None, image=None, brand=None, sku=None,
            offers=None, aggregate_rating=None, review=None, url=None,
            **extra) -> dict:
    offer_obj = None
    if offers:
        o = dict(offers)
        offer_obj = {"@type": "Offer",
                     "price": o.get("price"),
                     "priceCurrency": o.get("price_currency") or o.get("priceCurrency"),
                     "availability": o.get("availability"),
                     "url": o.get("url") or url,
                     "itemCondition": o.get("item_condition") or o.get("itemCondition")}
        # preserve any extra offer keys verbatim
        for k, v in o.items():
            if k not in {"price", "price_currency", "priceCurrency", "availability",
                         "url", "item_condition", "itemCondition"}:
                offer_obj[k] = v
    rating_obj = None
    if aggregate_rating:
        r = dict(aggregate_rating)
        rating_obj = {"@type": "AggregateRating",
                      "ratingValue": r.get("rating_value", r.get("ratingValue")),
                      "reviewCount": r.get("review_count", r.get("reviewCount")),
                      "bestRating": r.get("best_rating", r.get("bestRating"))}
    return _base("Product", {
        "name": name, "description": description, "image": image,
        "brand": _org(brand) if isinstance(brand, (str, Mapping)) and brand else brand,
        "sku": sku, "offers": offer_obj, "aggregateRating": rating_obj,
        "review": review, **extra})


def breadcrumb_list(items: Sequence[Any] = None, **extra) -> dict:
    entities = []
    for i, item in enumerate(items or [], start=1):
        if isinstance(item, (list, tuple)):
            name, url = item[0], (item[1] if len(item) > 1 else None)
        else:
            name = item.get("name")
            url = item.get("url") or item.get("item")
        entities.append({"@type": "ListItem", "position": i,
                         "name": name, "item": url})
    return _base("BreadcrumbList", {"itemListElement": entities, **extra})


def how_to(name=None, description=None, steps=None, total_time=None,
           supply=None, tool=None, image=None, **extra) -> dict:
    step_objs = []
    for i, step in enumerate(steps or [], start=1):
        if isinstance(step, str):
            step_objs.append({"@type": "HowToStep", "position": i, "text": step})
        else:
            step_objs.append(_clean({
                "@type": "HowToStep", "position": i,
                "name": step.get("name"), "text": step.get("text"),
                "image": step.get("image"), "url": step.get("url")}))
    return _base("HowTo", {
        "name": name, "description": description, "totalTime": total_time,
        "image": image,
        "supply": [{"@type": "HowToSupply", "name": s} if isinstance(s, str) else s
                   for s in supply] if supply else None,
        "tool": [{"@type": "HowToTool", "name": t} if isinstance(t, str) else t
                 for t in tool] if tool else None,
        "step": step_objs, **extra})


def website(name=None, url=None, description=None, publisher=None,
            search_url_template=None, **extra) -> dict:
    action = None
    if search_url_template:
        action = {"@type": "SearchAction",
                  "target": {"@type": "EntryPoint",
                             "urlTemplate": search_url_template},
                  "query-input": "required name=search_term_string"}
    return _base("WebSite", {
        "name": name, "url": url, "description": description,
        "publisher": _org(publisher) if publisher else None,
        "potentialAction": action, **extra})


def person(name=None, url=None, job_title=None, works_for=None, same_as=None,
           image=None, email=None, description=None, **extra) -> dict:
    return _base("Person", {
        "name": name, "url": url, "jobTitle": job_title,
        "worksFor": _org(works_for) if works_for else None,
        "sameAs": list(same_as) if same_as else None,
        "image": image, "email": email, "description": description, **extra})


def review(item_reviewed=None, author=None, review_rating=None, review_body=None,
           date_published=None, **extra) -> dict:
    if isinstance(item_reviewed, str):
        item = {"@type": "Thing", "name": item_reviewed}
    elif isinstance(item_reviewed, Mapping) and "@type" not in item_reviewed:
        item = {"@type": "Thing", **item_reviewed}
    else:
        item = item_reviewed
    rating = None
    if review_rating is not None:
        if isinstance(review_rating, (int, float)):
            rating = {"@type": "Rating", "ratingValue": review_rating}
        else:
            r = dict(review_rating)
            rating = {"@type": "Rating",
                      "ratingValue": r.get("rating_value", r.get("ratingValue")),
                      "bestRating": r.get("best_rating", r.get("bestRating")),
                      "worstRating": r.get("worst_rating", r.get("worstRating"))}
    return _base("Review", {
        "itemReviewed": item,
        "author": _person(author) if author else None,
        "reviewRating": rating, "reviewBody": review_body,
        "datePublished": date_published, **extra})


GENERATORS = {
    "Organization": organization,
    "LocalBusiness": local_business,
    "Article": article,
    "FAQPage": faq_page,
    "Product": product,
    "BreadcrumbList": breadcrumb_list,
    "HowTo": how_to,
    "WebSite": website,
    "Person": person,
    "Review": review,
}


def generate(type_: str, fields: Mapping[str, Any] | None = None) -> dict:
    """Generate one schema by type name (case-insensitive)."""
    key = next((k for k in GENERATORS if k.lower() == type_.lower()), None)
    if key is None:
        raise ValueError(
            f"Unknown schema type {type_!r}. Supported: {', '.join(GENERATORS)}")
    return GENERATORS[key](**(fields or {}))


def generate_bulk(config: Any) -> list[dict]:
    """Bulk-generate from a config.

    Accepts a list of ``{"type": ..., "fields": {...}}`` items, a dict with a
    ``"schemas"`` list, or a dict mapping type name -> fields / list of fields.
    """
    items: list[tuple[str, Mapping]] = []
    if isinstance(config, Mapping) and "schemas" in config:
        config = config["schemas"]
    if isinstance(config, Mapping):
        for type_, fields in config.items():
            if isinstance(fields, list):
                items.extend((type_, f) for f in fields)
            else:
                items.append((type_, fields))
    elif isinstance(config, Iterable):
        for entry in config:
            if not isinstance(entry, Mapping) or "type" not in entry:
                raise ValueError(f"Bulk entry must have a 'type': {entry!r}")
            fields = entry.get("fields") or {
                k: v for k, v in entry.items() if k != "type"}
            items.append((entry["type"], fields))
    else:
        raise ValueError("Bulk config must be a list or dict")
    return [generate(t, f) for t, f in items]
