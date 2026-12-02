"""Regresión del catálogo operativo: no abre ninguna URL."""
import unittest

from app.analyzer.brand_catalog import BRAND_CATALOG, detect_brand_signal
from app.analyzer.url_analyzer import analyze_url
from app.ml.features import extract_features

class BrandCatalogTests(unittest.TestCase):
    def test_catalog_integrity(self):
        self.assertEqual(len(BRAND_CATALOG), len({b for b, _, _ in BRAND_CATALOG}))
        self.assertGreaterEqual(len(BRAND_CATALOG), 50)
        for brand, aliases, domains in BRAND_CATALOG:
            with self.subTest(brand=brand):
                self.assertTrue(aliases and domains)
                self.assertTrue(all(d == d.lower() and "." in d for d in domains))

    def test_reference_domains_not_flagged(self):
        for brand, _, domains in BRAND_CATALOG:
            for domain in domains:
                with self.subTest(brand=brand, domain=domain):
                    self.assertIsNone(detect_brand_signal(domain))
                    self.assertIsNone(detect_brand_signal("www." + domain))

    def test_reference_domains_still_receive_other_signals(self):
        result = analyze_url("http://www.bancoestado.cl:8080/login")
        names = {i["name"] for i in result["indicators"]}
        self.assertIn("Conexión HTTP", names)
        self.assertIn("Puerto no estándar", names)

    def test_original_fictitious_imitations(self):
        for host, brand in (
            ("solot0do.test", "solotodo"), ("mercadol1bre.test", "mercadolibre"),
            ("steamp0wered.test", "steam"), ("bancoestad0.test", "bancoestado"),
            ("inacapp.test", "inacap"), ("chileatiende-ayuda.test", "chileatiende"),
        ):
            with self.subTest(brand=brand):
                signal = detect_brand_signal(host)
                self.assertIsNotNone(signal)
                self.assertEqual(signal.brand, brand)

    def test_additional_independent_cases(self):
        for host, brand in (
            ("amazn.test", "amazon"), ("aliepxress.test", "aliexpress"),
            ("facebok.test", "facebook"), ("instagran.test", "instagram"),
            ("falabellaa.test", "falabella"), ("movsitar.test", "movistar"),
            ("bancochle.test", "bancochile"), ("claveunica-ayuda.test", "claveunica"),
        ):
            with self.subTest(brand=brand):
                signal = detect_brand_signal(host)
                self.assertIsNotNone(signal)
                self.assertEqual(signal.brand, brand)

    def test_suffix_boundary(self):
        self.assertIsNotNone(detect_brand_signal("facebook.com.example.test"))
        self.assertIsNone(detect_brand_signal("www.facebook.com"))

    def test_separated_tokens(self):
        signal = detect_brand_signal("mercado-libre.example.test")
        self.assertIsNotNone(signal)
        self.assertEqual(signal.brand, "mercadolibre")

    def test_no_generic_short_fuzzy(self):
        for host in ("example.com", "appletree.test", "parish.test", "clear.test", "abc.test"):
            with self.subTest(host=host):
                self.assertIsNone(detect_brand_signal(host))

    def test_spanish_terms_without_exposing_values(self):
        result = analyze_url("https://example.test/verificar?token=DEMO_PRIVATE")
        self.assertEqual(result["risk_score"], 7)
        self.assertNotIn("DEMO_PRIVATE", str(result))

    def test_legacy_ml_features_preserved(self):
        features = extract_features("https://solot0do.test/verificar")
        self.assertEqual(features["brand_outside_official"], 0)
        self.assertEqual(features["looks_like_brand_typo"], 0)
        self.assertEqual(features["sensitive_path_terms"], 0)
