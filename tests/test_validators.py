import unittest

from seo_schema_pro import (
    faq_page, is_valid_url, organization, product, validate_schema,
)


class TestValidators(unittest.TestCase):
    def test_valid_organization(self):
        s = organization(name="Vector Insight Global",
                         url="https://www.vectorinsightglobal.com",
                         logo="https://www.vectorinsightglobal.com/logo.png",
                         same_as=["https://github.com/mohitpanchariya05"])
        self.assertTrue(validate_schema(s).is_valid)

    def test_missing_required_field(self):
        r = validate_schema({"@context": "https://schema.org",
                             "@type": "WebSite", "name": "X"})
        self.assertFalse(r.is_valid)
        self.assertTrue(any("url" in e for e in r.errors))

    def test_missing_type(self):
        self.assertFalse(validate_schema({"name": "X"}).is_valid)
        self.assertFalse(validate_schema("nope").is_valid)

    def test_url_checks(self):
        self.assertTrue(is_valid_url("https://example.com/x"))
        for bad in ("example.com", "ftp://example.com", "https://", "", None, 5):
            self.assertFalse(is_valid_url(bad))
        r = validate_schema(organization(name="X", url="not-a-url"))
        self.assertTrue(any("invalid URL" in e for e in r.errors))

    def test_recommended_warnings_not_errors(self):
        r = validate_schema(organization(name="X"))
        self.assertTrue(r.is_valid)
        self.assertTrue(r.warnings)

    def test_faq_deep_check(self):
        r = validate_schema(faq_page(faqs=[{"question": "Q?"}]))
        self.assertFalse(r.is_valid)

    def test_product_price_and_currency(self):
        bad = product(name="B", offers={"price": -1, "price_currency": "INR"})
        self.assertFalse(validate_schema(bad).is_valid)
        no_currency = product(name="B", offers={"price": 10})
        self.assertTrue(any("priceCurrency" in e
                            for e in validate_schema(no_currency).errors))

    def test_rating_range_and_date(self):
        r = validate_schema({"@context": "https://schema.org", "@type": "Review",
                             "itemReviewed": {"@type": "Thing", "name": "B"},
                             "author": {"@type": "Person", "name": "A"},
                             "reviewRating": {"@type": "Rating", "ratingValue": 9},
                             "datePublished": "19-12-2026"})
        self.assertFalse(r.is_valid)
        self.assertGreaterEqual(len(r.errors), 2)

    def test_list_validation(self):
        r = validate_schema([organization(name="A"), {"@type": "Person"}])
        self.assertFalse(r.is_valid)
        self.assertTrue(any(e.startswith("[1]") for e in r.errors))


if __name__ == "__main__":
    unittest.main()
