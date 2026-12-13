# Changelog

All notable changes to Lucy will be documented here.

## Unreleased — Version 2 preparation

### Added
- Add calendar-month seasonal return statistics by ticker.
- Export the seasonal report to `data/nasdaq_seasonality.csv`.
- Add unit tests for completed-month handling, missing calendar months, analysis-date boundaries, empty data and company-name mapping.
- Retrieve up to ten years of daily adjusted prices to support a longer seasonal history.

### Fixed
- Preserve missing calendar months so multi-month price changes are not misclassified as single-month returns.
- Ignore price observations dated after the analysis date.
- Correct the security-name regular expression used by the Nasdaq universe filter.
- Correct console newline formatting.

### Documentation
- Reframe the project around seasonal market research and future entry-window analysis.
- Document the seasonal calculation, CSV fields, assumptions and limitations.
- Clarify that current seasonal statistics are descriptive and are not forecasts or trading signals.

### Still to verify before release
- Run the full test suite against the committed repository files.
- Exercise the complete workflow with a controlled sample dataset.
- Verify a live data download and CSV export.
- Review failure handling, reproducibility, dependency compatibility and licence.
- Review the final README and release notes before publishing Version 2.

## 1.0 — Initial repository

- Initial Nasdaq historical five-year adjusted-price ranking script.
- Dependencies: pandas and yfinance.
