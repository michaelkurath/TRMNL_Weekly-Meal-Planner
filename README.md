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
