"""WCAG AA contrast of the roles moved by OWNER-2026-11-30-01, read from the compiled CSS in dist/.

Covers the brand layer (dist/echelon.css, 1.1.1), the marketing theme and the application layer
(1.1.2): text-secondary, accent-primary and accent-secondary on the backgrounds they are used on,
inverse text on the accents, and the two app accents. 1.1.3 (OWNER-2026-11-30-04) adds text-muted on
the marketing surfaces. Values come from the committed output, so a
hand edit or a stale build fails here as well."""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import contrast  # noqa: E402

AA = 4.5


def block(css: str, selector: str) -> str:
    """Body of the first rule whose selector is exactly `selector`: up to the next closing brace (pure)."""
    start = css.index(selector + " {") + len(selector) + 2
    return css[start:css.index("}", start)]


def properties(body: str, prefix: str) -> dict:
    return dict(re.findall(rf"--{prefix}-([a-z0-9-]+): (#[0-9a-f]{{6}})", body))


def marketing(theme: str) -> dict:
    css = (ROOT / "dist/echelon-marketing.css").read_text()
    selector = ':root, [data-forma-theme="light"]' if theme == "light" else '[data-forma-theme="dark"]'
    return properties(block(css, selector), "forma-color")


def app(theme: str) -> dict:
    css = (ROOT / "dist/echelon-app.css").read_text()
    selector = ('[data-forma-brand="echelon"]' if theme == "light"
                else '[data-forma-theme="dark"] [data-forma-brand="echelon"], [data-forma-brand="echelon"][data-forma-theme="dark"]')
    return properties(block(css, selector), "echelon")


def ratio(a: str, b: str) -> float:
    return contrast.contrast_ratio(a, b)


class MarketingRoles(unittest.TestCase):
    ROLES = ("text-secondary", "accent-primary", "accent-secondary")

    def test_light_roles_reach_aa_on_every_light_surface(self):
        c = marketing("light")
        for role in self.ROLES:
            for surface in ("surface-primary", "surface-elevated", "surface-secondary"):
                with self.subTest(role=role, surface=surface):
                    self.assertGreaterEqual(ratio(c[role], c[surface]), AA)

    def test_dark_roles_reach_aa_on_primary_and_secondary_surfaces(self):
        c = marketing("dark")
        for role in ("accent-primary", "accent-secondary"):
            for surface in ("surface-primary", "surface-secondary"):
                with self.subTest(role=role, surface=surface):
                    self.assertGreaterEqual(ratio(c[role], c[surface]), AA)

    def test_dark_accents_on_elevated_do_not_regress(self):
        # Known gap, not fixed here: both accents are below AA on the dark elevated surface (#3a403c) in 1.1.1 too.
        c = marketing("dark")
        self.assertGreaterEqual(ratio(c["accent-primary"], c["surface-elevated"]), 2.94)
        self.assertGreaterEqual(ratio(c["accent-secondary"], c["surface-elevated"]), 2.90)

    def test_inverse_text_on_accent_backgrounds(self):
        for theme in ("light", "dark"):
            c = marketing(theme)
            for accent in ("accent-primary", "accent-secondary"):
                with self.subTest(theme=theme, accent=accent):
                    self.assertGreaterEqual(ratio(c["text-inverse"], c[accent]), AA)

    def test_out_of_scope_roles_keep_their_values(self):
        light, dark = marketing("light"), marketing("dark")
        self.assertEqual((light["control-track"], light["control-active"]), ("#686d68", "#905831"))
        self.assertEqual((dark["control-track"], dark["control-active"]), ("#686d68", "#a87e5e"))
        self.assertEqual((light["accent-hover"], dark["accent-hover"]), ("#74461f", "#c9a07f"))

    def test_light_muted_reaches_aa_on_every_light_surface_without_outranking_secondary(self):
        c = marketing("light")
        for surface in ("surface-primary", "surface-elevated", "surface-secondary"):
            with self.subTest(surface=surface):
                self.assertGreaterEqual(ratio(c["text-muted"], c[surface]), AA)
        # Hierarchy: muted is never darker (higher contrast on the surface) than secondary.
        self.assertLessEqual(ratio(c["text-muted"], c["surface-secondary"]), ratio(c["text-secondary"], c["surface-secondary"]))
        self.assertEqual(c["text-muted"], "#606560")

    def test_dark_muted_already_passes_aa_and_is_unchanged(self):
        c = marketing("dark")
        for surface in ("surface-primary", "surface-elevated", "surface-secondary"):
            with self.subTest(surface=surface):
                self.assertGreaterEqual(ratio(c["text-muted"], c[surface]), AA)
        self.assertEqual(c["text-muted"], "#e3e0d7")

    def test_marketing_matches_brand_layer(self):
        brand = (ROOT / "dist/echelon.css").read_text()
        selectors = {"light": '[data-forma-theme="light"] [data-forma-brand="echelon"], [data-forma-brand="echelon"][data-forma-theme="light"]',
                     "dark": '[data-forma-theme="dark"] [data-forma-brand="echelon"], [data-forma-brand="echelon"][data-forma-theme="dark"]'}
        for theme, selector in selectors.items():
            ours = marketing(theme)
            theirs = properties(block(brand, selector), "forma-color")
            for role in self.ROLES + ("text-inverse", "control-track", "control-active"):
                with self.subTest(theme=theme, role=role):
                    self.assertEqual(ours[role], theirs[role])


class AppAccents(unittest.TestCase):
    def test_light_action_and_rule_on_light_app_surfaces(self):
        t = app("light")
        for accent in ("action-primary", "accent-rule"):
            for surface in ("surface-canvas", "surface-raised", "surface-sunken", "surface-accent"):
                with self.subTest(accent=accent, surface=surface):
                    self.assertGreaterEqual(ratio(t[accent], t[surface]), AA)

    def test_dark_accents_on_dark_app_surfaces(self):
        t = app("dark")
        for accent in ("action-primary", "accent-rule"):
            for surface in ("surface-canvas", "surface-raised", "surface-sunken", "surface-chrome"):
                with self.subTest(accent=accent, surface=surface):
                    self.assertGreaterEqual(ratio(t[accent], t[surface]), AA)
        # The accent surface is the one place the rule stays below AA; as a rule it is non-text (3:1).
        self.assertGreaterEqual(ratio(t["accent-rule"], t["surface-accent"]), 3.0)

    def test_inverse_text_on_the_action_colour(self):
        for theme in ("light", "dark"):
            t = app(theme)
            with self.subTest(theme=theme):
                self.assertGreaterEqual(ratio(t["text-on-accent"], t["action-primary"]), AA)

    def test_light_rule_on_chrome_is_a_decorative_edge_not_a_text_pair(self):
        # 1.1.2 lowers the light rule on the dark chrome from 2.71 to 2.59; it adjoins the canvas at 5.29.
        t = app("light")
        self.assertGreaterEqual(ratio(t["accent-rule"], t["surface-canvas"]), AA)
        self.assertGreaterEqual(ratio(t["accent-rule"], t["surface-chrome"]), 2.5)


if __name__ == "__main__":
    unittest.main()
