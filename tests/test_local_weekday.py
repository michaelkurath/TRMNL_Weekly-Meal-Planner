"""Run with: TZ=UTC python -m unittest discover -s tests (python-liquid==3.0.0)."""
import re
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from liquid import render

ROOT = Path(__file__).resolve().parents[1]
LAYOUTS = ("full", "half_horizontal", "half_vertical", "quadrant")
SHARED = (ROOT / "src/shared.liquid").read_text()
CASES = (
    ("2026-12-21T13:30:00Z", "Australia/Sydney"),
    ("2026-12-21T12:59:00Z", "Australia/Sydney"),
    ("2026-12-20T13:00:00Z", "Australia/Sydney"),
    ("2026-12-22T00:30:00Z", "America/Los_Angeles"),
    ("2026-12-21T18:30:00Z", "Asia/Kolkata"),
    ("2026-12-21T23:00:00Z", "Europe/Zurich"),
    ("2026-12-31T23:30:00Z", "Pacific/Auckland"),
    ("2027-01-03T23:30:00Z", "Europe/Zurich"),
    ("2027-07-01T14:00:00Z", "Australia/Sydney"),
    ("2026-12-22T00:00:00Z", "UTC"),
)
DAY_NAMES = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


class LocalWeekdayTest(unittest.TestCase):
    def test_all_layouts_and_week_boundaries(self):
        for timestamp, zone in CASES:
            local = datetime.fromisoformat(timestamp).astimezone(ZoneInfo(zone))
            offset = int(local.utcoffset().total_seconds())
            data = {"trmnl": {"user": {"utc_offset": offset, "locale": "en"},
                              "plugin_settings": {"custom_fields_values": {}}}}
            # Substitute a fixed UTC instant for Liquid's clock; execute the actual template.
            shared = SHARED.replace("'now'", "'" + timestamp + "'")
            for layout in LAYOUTS:
                with self.subTest(timestamp=timestamp, zone=zone, layout=layout):
                    markup = (ROOT / f"src/{layout}.liquid").read_text()
                    output = render(shared + markup + "\nWEEK={{ current_week }}", data)
                    highlighted = re.findall(r'<div class="meal-card today">\s*<div class="meal-day">([^<]+)', output)
                    self.assertEqual(highlighted, [DAY_NAMES[local.weekday()]])
                    self.assertIn(f"WEEK={local.isocalendar().week:02d}", output)

    def test_missing_offset_defaults_to_utc(self):
        data = {"trmnl": {"user": {"locale": "en"},
                          "plugin_settings": {"custom_fields_values": {}}}}
        shared = SHARED.replace("'now'", "'2026-12-22T00:00:00Z'")
        output = render(shared + "{{ current_dow }}", data)
        self.assertTrue(output.endswith("2"))

    def test_default_refresh(self):
        settings = (ROOT / "src/settings.yml").read_text()
        self.assertRegex(settings, r"(?m)^refresh_interval: 15$")


if __name__ == "__main__":
    unittest.main()
