# Changelog

All notable changes to Lucy will be documented here.

## Unreleased — Version 2 preparation

### Documentation
- Add a project overview and installation/run instructions.
- Add a user guide covering output files and troubleshooting.
- Explain the data pipeline and cumulative adjusted-price return calculation.
- Document external data sources, survivorship bias and responsible-use limitations.

### Not yet completed
- Rename `exchange_seasonality.py` to reflect its actual historical-return functionality.
- Add automated tests for filtering, price extraction, eligibility checks and return calculations.
- Add structured logging and clearer handling of download failures.
- Add sample output and a reproducible test fixture.
- Review dependency pinning, project metadata and licence.
- Validate the complete workflow before publishing a Version 2 release.

## 1.0 — Initial repository

- Initial Nasdaq historical five-year adjusted-price ranking script.
- Dependencies: pandas and yfinance.
