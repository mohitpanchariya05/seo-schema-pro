# SEO Schema Pro

**Zero-dependency Schema.org JSON-LD generator & validator for SEO, AEO and GEO.**
Generate correct structured data for 10 schema types, validate it before you ship it, bulk-build a whole site's markup from one JSON config, and paste the HTML snippet straight into any page — WordPress, static HTML, or a Python pipeline.

Built by **Mohit Panchariya**, founder of [Vector Insight Global](https://www.vectorinsightglobal.com) — the site this tool was created to serve.

![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen) ![License](https://img.shields.io/badge/license-MIT-green)

---

## Case study: why this exists

Vector Insight Global publishes AI/tech content, services and e-books, and competes for visibility in two places at once: classic Google results **and** AI answers (ChatGPT, Gemini, Perplexity). Both read structured data. Hand-writing JSON-LD for every post, product, FAQ and breadcrumb caused the usual problems:

| Problem | What went wrong | How SEO Schema Pro fixes it |
|---|---|---|
| Hand-written JSON-LD | Missing `@context`, typos in `@type`, forgotten required fields | Typed generator functions — structure is correct by construction |
| Broken URLs / dates | Relative URLs and non-ISO dates silently kill rich-result eligibility | Validator checks every URL, email, date, price and rating |
| One page at a time | Homepage needs Organization + WebSite + FAQ + Breadcrumb together | Bulk config → one `@graph` document for the whole page/site |
| Copy-paste errors | `</script>` inside an FAQ answer breaks the page | HTML snippet output escapes `</` automatically |
| Heavy tooling | SEO plugins are fine in WordPress, useless in scripts/CI | Pure Python stdlib — runs anywhere Python 3.10+ runs, zero installs |

**Result:** the same markup that powers Vector Insight Global's entity/FAQ/product schema can now be generated, validated in CI, and reused for client sites from a single JSON file — no plugin, no API key, no cost.

## Features

- **10 generators** — `Organization`, `LocalBusiness`, `Article`, `FAQPage`, `Product`, `BreadcrumbList`, `HowTo`, `WebSite` (with `SearchAction`), `Person`, `Review`
- **Validation** — required fields per type, recommended-field warnings, URL/email/ISO-date checks, price ≥ 0 + currency, rating range, FAQ/breadcrumb/HowTo deep checks
- **Bulk generation** — list, `{"schemas": [...]}` or type-map JSON config; optional `@graph` combining
- **HTML snippet output** — paste-ready `<script type="application/ld+json">` with script-breakout escaping
- **CLI** — `generate | validate | list`, file/stdin/stdout friendly, meaningful exit codes for CI
- **Zero dependencies** — Python standard library only; tests use `unittest`

## Quick start

```bash
git clone https://github.com/mohitpanchariya05/seo-schema-pro.git
cd seo-schema-pro          # no pip install needed to run from source
python -m seo_schema_pro list
```

### CLI

```bash
# Generate from flags
python -m seo_schema_pro generate --type Organization \
  --name "Vector Insight Global" --url "https://www.vectorinsightglobal.com"

# Generate from a JSON file, as an HTML snippet
python -m seo_schema_pro generate --input examples/faq.json --html

# Bulk-generate a whole site into one @graph, then validate it
python -m seo_schema_pro generate --bulk --graph \
  --input examples/bulk_config.json --output schema.json
python -m seo_schema_pro validate --input schema.json
```

Exit codes: `0` valid/success, `1` validation failed, `2` usage/IO error — so `validate` drops straight into CI.

### Python API

```python
from seo_schema_pro import organization, faq_page, product, to_html_snippet, validate_schema

org = organization(
    name="Vector Insight Global",
    url="https://www.vectorinsightglobal.com",
    logo="https://www.vectorinsightglobal.com/logo.png",
    founder="Mohit Panchariya",
    same_as=["https://github.com/mohitpanchariya05"],
)
assert validate_schema(org).is_valid
print(to_html_snippet(org))
```

```python
from seo_schema_pro import generate_bulk, to_graph

schemas = generate_bulk({"schemas": [
    {"type": "WebSite", "fields": {"name": "Vector Insight Global",
                                   "url": "https://www.vectorinsightglobal.com"}},
    {"type": "FAQPage", "fields": {"faqs": [
        {"question": "What is GEO?", "answer": "Generative Engine Optimization."}]}},
]})
print(to_graph(schemas))
```

Run the full demo: `python examples/demo.py`

## Supported types

| Type | Required fields (validated) | Typical use |
|---|---|---|
| Organization | `name` | Brand entity, knowledge panel |
| LocalBusiness | `name`, `address` | Maps / local pack |
| Article | `headline`, `author`, `datePublished` | Blog posts, news |
| FAQPage | `mainEntity` (Q + A each) | FAQ rich results, AI citations |
| Product | `name`, `offers` | E-books, e-commerce |
| BreadcrumbList | `itemListElement` | Breadcrumb trail in SERPs |
| HowTo | `name`, `step` | Tutorials, guides |
| WebSite | `name`, `url` | Sitelinks search box |
| Person | `name` | Author / founder entity |
| Review | `itemReviewed`, `author`, `reviewRating` | Review stars |

## Project structure

```
seo-schema-pro/
├── seo_schema_pro/
│   ├── generators.py   # 10 typed generators + bulk generation
│   ├── validators.py   # required fields, URL/date/price/rating checks
│   ├── core.py         # JSON, HTML snippet, @graph helpers
│   └── cli.py          # generate | validate | list
├── examples/           # demo.py, faq.json, bulk_config.json
├── tests/              # unittest suite (generators, validators, CLI)
└── pyproject.toml
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## Roadmap

- More types: `Event`, `Course`, `JobPosting`, `VideoObject`, `SoftwareApplication`
- Google rich-result profiles (stricter per-feature rules)
- WordPress/REST export helper

## Author

**Mohit Panchariya** — Founder, [Vector Insight Global](https://www.vectorinsightglobal.com) · [GitHub @mohitpanchariya05](https://github.com/mohitpanchariya05)

Writing and building at the intersection of AI tools, SaaS, cybersecurity and digital business — with a focus on getting cited by AI search (GEO/AEO), not just ranked by Google.

## License

MIT — see [LICENSE](LICENSE).
