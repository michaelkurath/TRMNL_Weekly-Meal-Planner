# Weekly Meal Planner

A [TRMNL](https://trmnl.com) plugin for planning breakfast, lunch, and dinner for every day of the week on an ePaper display.

<img width="150" alt="Works with TRMNL" src="https://trmnl.com/images/brand/badges/light/works-with-trmnl/trmnl-badge-works-with-light.svg" />

## Features

- Plan breakfast, lunch, and dinner for all seven days
- Show or hide individual meal types
- Automatic highlighting of the current day
- Day names in English, German, French, Italian, Spanish, and Dutch
- Layouts for full screen, half horizontal, half vertical, and quadrant views
- Responsive sizing for TRMNL and TRMNL X

## Quick setup

Open the plugin's custom settings on a phone or computer. Paste seven dinner lines (Monday through Sunday) into **Weekly dinners**; empty lines fall back to previously saved individual dinners. Use a dash for an intentionally unplanned dinner.

Expand **Breakfast by day**, **Lunch by day**, or **Dinner by day** if you prefer individual fields. You only need to fill the meals you want. Expand **Display settings** to select your language and hide meal types you do not use. All existing field names and stored meal values are retained.

The display distributes seven day cards across the available content height, with larger single-meal text on the full-screen layout. The current day remains highlighted; longer names are clipped or wrapped according to the layout to retain all seven days.

## Development

Templates and settings live in [`src/`](src/) and can be previewed locally with [trmnlp](https://github.com/usetrmnl/trmnlp):

```sh
gem install trmnl_preview
trmnlp serve
```

This repository is connected through [TRMNL GitHub Sync](https://help.trmnl.com/en/articles/15977899-github-sync).

## License

Published under the [TRMNL Community Plugin License](LICENSE). The plugin's visual design, data parsing logic, and markup are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The highlighted weekday uses the account's local time zone via TRMNL's
`trmnl.user.utc_offset`. The default refresh interval is 15 minutes; actual
device display changes also depend on its playlist and wake schedule.

Regression tests (independent Liquid renderer):
```sh
python -m pip install python-liquid==3.0.0
TZ=UTC python -m unittest discover -s tests
```
