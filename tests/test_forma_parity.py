"""The parity tool's approved-deviation logic is strict: exact property, old and new value; nothing else passes."""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import forma_parity as fp  # noqa: E402

REF = "  --ef-color-accent-primary: #905831;"


class LineDeltas(unittest.TestCase):
    def test_approved_triple_passes(self):
        self.assertEqual(fp.line_deltas([REF], ["  --ef-color-accent-primary: #8c5530;"]), [])
        self.assertEqual(fp.line_deltas([REF.replace("ef", "forma")], ["  --forma-color-accent-primary: #8c5530;"]), [])

    def test_wrong_new_value_fails(self):
        self.assertEqual(len(fp.line_deltas([REF], ["  --ef-color-accent-primary: #8c5531;"])), 1)

    def test_wrong_old_value_fails(self):
        self.assertEqual(len(fp.line_deltas(["  --ef-color-accent-primary: #905832;"], ["  --ef-color-accent-primary: #8c5530;"])), 1)

    def test_other_property_with_same_old_value_fails(self):
        # control.active shares #905831 with accent.primary and is out of scope.
        self.assertEqual(len(fp.line_deltas(["  --ef-color-control-active: #905831;"], ["  --ef-color-control-active: #8c5530;"])), 1)
        self.assertEqual(len(fp.line_deltas(["  --ef-color-text-muted: #686d68;"], ["  --ef-color-text-muted: #5f635f;"])), 1)
        self.assertEqual(len(fp.line_deltas(["  --ef-color-control-track: #686d68;"], ["  --ef-color-control-track: #5f635f;"])), 1)

    def test_other_changes_and_line_count_fail(self):
        self.assertEqual(len(fp.line_deltas(["a { color: red; }"], ["a { color: blue; }"])), 1)
        self.assertEqual(len(fp.line_deltas([REF], [REF, REF])), 1)

    def test_comments_only_differ_when_allowed(self):
        self.assertEqual(len(fp.line_deltas(["/* a */"], ["/* b */"])), 1)
        self.assertEqual(fp.line_deltas(["/* a */"], ["/* b */"], comments_ok=True), [])
        self.assertEqual(len(fp.line_deltas(["/* a */"], ["body {}"], comments_ok=True)), 1)


class SourceDeviations(unittest.TestCase):
    def test_marketing_repoint_must_start_from_forma_reference(self):
        tokens = {"semantic": {"light": {"color": {"text": {"secondary": {"$value": "{primitive.color.graphite}"}}}},
                               "dark": {"color": {"accent": {"primary": {"$value": "{primitive.color.other}"}}}}}}
        with self.assertRaises((AssertionError, KeyError)):
            fp.with_marketing_deviations(tokens)

    def test_primitive_change_must_start_from_forma_value(self):
        with self.assertRaises(AssertionError):
            fp.with_primitive_deviations({"color": {"verdigris": {"$value": fp.srgb_value("#000000")},
                                                    "verdigris-light": {"$value": fp.srgb_value("#698d84")}}})

    def test_srgb_value_matches_forma_encoding(self):
        self.assertEqual(fp.srgb_value("#8c5530")["components"], [0.54902, 0.333333, 0.188235])


if __name__ == "__main__":
    unittest.main()
