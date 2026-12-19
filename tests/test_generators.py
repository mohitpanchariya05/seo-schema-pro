import unittest

from seo_schema_pro import (
    GENERATORS, article, breadcrumb_list, faq_page, generate, generate_bulk,
    how_to, local_business, organization, person, product, review,
    to_graph, to_html_snippet, website,
)


class TestGenerators(unittest.TestCase):
    def test_ten_types_registered(self):
        self.assertEqual(len(GENERATORS), 10)

    def test_organization(self):
        s = organization(name="Vector Insight Global",
                         url="https://www.vectorinsightglobal.com",
                         founder="Mohit Panchariya")
        self.assertEqual(s["@context"], "https://schema.org")
        self.assertEqual(s["@type"], "Organization")
        self.assertEqual(s["founder"], {"@type": "Person",
                                        "name": "Mohit Panchariya"})
        self.assertNotIn("logo", s)  # empty fields dropped

    def test_local_business_geo_and_address(self):
        s = local_business(name="Shop", address={"addressLocality": "Jodhpur"},
                           geo=(26.24, 73.02), telephone="+91-000")
        self.assertEqual(s["address"]["@type"], "PostalAddress")
        self.assertEqual(s["geo"]["latitude"], 26.24)

    def test_article(self):
        s = article(headline="Hello", author="Mohit Panchariya",
                    date_published="2026-12-19", url="https://example.com/a")
        self.assertEqual(s["author"]["@type"], "Person")
        self.assertEqual(s["mainEntityOfPage"]["@id"], "https://example.com/a")

    def test_faq(self):
        s = faq_page(faqs=[{"question": "Q?", "answer": "A."}])
        self.assertEqual(s["mainEntity"][0]["acceptedAnswer"]["text"], "A.")

    def test_product_offer_and_rating(self):
        s = product(name="Book", offers={"price": 999, "price_currency": "INR"},
                    aggregate_rating={"rating_value": 4.8, "review_count": 3})
        self.assertEqual(s["offers"]["priceCurrency"], "INR")
        self.assertEqual(s["aggregateRating"]["reviewCount"], 3)

    def test_breadcrumb_positions(self):
        s = breadcrumb_list(items=[("Home", "https://example.com/"),
                                   ("Blog", "https://example.com/blog/")])
        self.assertEqual([i["position"] for i in s["itemListElement"]], [1, 2])

    def test_how_to(self):
        s = how_to(name="Do it", steps=["Step one", {"name": "Two", "text": "x"}],
                   supply=["Laptop"], tool=["Python"])
        self.assertEqual(s["step"][0]["text"], "Step one")
        self.assertEqual(s["supply"][0]["@type"], "HowToSupply")

    def test_website_search_action(self):
        s = website(name="Site", url="https://example.com",
                    search_url_template="https://example.com/?s={search_term_string}")
        self.assertEqual(s["potentialAction"]["@type"], "SearchAction")

    def test_person_and_review(self):
        p = person(name="Mohit Panchariya", job_title="Founder",
                   works_for="Vector Insight Global")
        self.assertEqual(p["worksFor"]["@type"], "Organization")
        r = review(item_reviewed="Book", author="Reader", review_rating=5)
        self.assertEqual(r["reviewRating"]["ratingValue"], 5)

    def test_generate_case_insensitive_and_unknown(self):
        self.assertEqual(generate("faqpage", {"faqs": []})["@type"], "FAQPage")
        with self.assertRaises(ValueError):
            generate("Nope", {})

    def test_bulk_all_config_shapes(self):
        by_list = generate_bulk([{"type": "Person", "fields": {"name": "A"}},
                                 {"type": "Person", "name": "B"}])
        self.assertEqual(len(by_list), 2)
        by_dict = generate_bulk({"schemas": [{"type": "Person",
                                              "fields": {"name": "A"}}]})
        self.assertEqual(by_dict[0]["name"], "A")
        by_map = generate_bulk({"Person": [{"name": "A"}, {"name": "B"}]})
        self.assertEqual(len(by_map), 2)
        with self.assertRaises(ValueError):
            generate_bulk([{"fields": {}}])

    def test_html_snippet_escapes_script_close(self):
        html = to_html_snippet(faq_page(
            faqs=[{"question": "Q", "answer": "</script><b>x</b>"}]))
        self.assertTrue(html.startswith('<script type="application/ld+json">'))
        self.assertNotIn("</script><b>", html)
        self.assertIn("<\\/script>", html)

    def test_graph(self):
        g = to_graph([person(name="A"), organization(name="B")])
        self.assertEqual(len(g["@graph"]), 2)
        self.assertNotIn("@context", g["@graph"][0])


if __name__ == "__main__":
    unittest.main()
