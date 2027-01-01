"""Settings and render regressions: use actual shared + layout Liquid."""
from pathlib import Path
from html.parser import HTMLParser
import itertools
import unittest
import yaml
from liquid import render

ROOT = Path(__file__).resolve().parents[1]
DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
MEALS = ("breakfast", "lunch", "dinner")
LAYOUTS = ("full", "half_horizontal", "half_vertical", "quadrant")
SHARED = (ROOT / "src/shared.liquid").read_text().replace("'now'", "'2027-01-01T12:00:00Z'")

def markup(layout, fields):
    data = {"trmnl": {"user": {"locale": "en", "utc_offset": 0}, "plugin_settings": {"custom_fields_values": fields}}}
    return render(SHARED + (ROOT / f"src/{layout}.liquid").read_text(), data)

class MealParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.values = []
        self.in_value = False
    def handle_starttag(self, tag, attrs):
        if tag == "span" and dict(attrs).get("class") == "meal-value":
            self.in_value = True
            self.values.append("")
    def handle_endtag(self, tag):
        if tag == "span":
            self.in_value = False
    def handle_data(self, data):
        if self.in_value:
            self.values[-1] += data

class MealPlannerTest(unittest.TestCase):
    def test_existing_keys_unchanged_grouped_optional(self):
        config = yaml.safe_load((ROOT / "src/settings.yml").read_text())
        self.assertEqual(config["id"], 30089)
        self.assertEqual(config["strategy"], "static")
        fields = {f["keyname"]: f for f in config["custom_fields"]}
        self.assertEqual(set(fields), {"author_bio","locale","weekly_dinners",*("show_" + m for m in MEALS),*(f"{d}_{m}" for d in DAYS for m in MEALS)})
        for meal in MEALS:
            self.assertEqual(fields["show_" + meal]["options"], ["true", "false"])
            self.assertEqual(fields["show_" + meal]["default"], "true")
            for day in DAYS:
                f = fields[f"{day}_{meal}"]
                self.assertTrue(f["optional"])
                self.assertEqual(f["group"], meal.title() + " by day")
        self.assertNotIn("group", fields["weekly_dinners"])

    def test_all_layouts_and_toggle_combinations(self):
        saved = {f"{day}_{meal}": day + "-" + meal for day in DAYS for meal in MEALS}
        for layout, selection in itertools.product(LAYOUTS, itertools.product((True, False), repeat=3)):
            for flags in ([str(v).lower() for v in selection], selection):
                with self.subTest(layout=layout, flags=flags):
                    content = markup(layout, {**saved, **{"show_" + m: flag for m, flag in zip(MEALS, flags)}})
                    self.assertIn("meal-count-" + str(sum(selection)), content)
                    p = MealParser()
                    p.feed(content)
                    expected = [saved[f"{d}_{m}"] for d in DAYS for m, visible in zip(MEALS, selection) if visible]
                    self.assertEqual(p.values, expected)

    def test_weekly_paste_preserves_legacy_fallbacks_and_literal_text(self):
        fields = {"show_breakfast": "false", "show_lunch": "false", "weekly_dinners":"<Pasta> & sauce\r\n\r\n-\r\nSoup", **{d + "_dinner": "saved-" + d for d in DAYS}, "friday_dinner":"Fish & chips"}
        for layout in LAYOUTS:
            content = markup(layout, fields)
            p = MealParser()
            p.feed(content)
            self.assertEqual(p.values, ["<Pasta> & sauce","saved-tuesday","-","Soup","Fish & chips","saved-saturday","saved-sunday"])
            self.assertNotIn("<Pasta>", content)
            self.assertIn("&lt;Pasta&gt; &amp; sauce", content)
            self.assertIn("Fish &amp; chips", content)

if __name__ == "__main__":
    unittest.main()
