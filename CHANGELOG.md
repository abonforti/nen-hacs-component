# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.4.0] - 2026-12-24

### Added

- Monthly gas history in long-term statistics, going back to the start of the contract. Each month is recorded in the month it was used, and NeN's estimates are replaced once the real reading arrives. The statistic can be used as a gas source in the Energy Dashboard.

## [1.3.0] - 2026-12-24

### Added

- Diagnostics download, from the integration's menu. It holds the consumption history and contract data NeN returned, with account, property and supply identifiers redacted.

### Removed

- The `/invoices` call. Its result was never read by anything, so it cost one request per refresh and produced nothing. The endpoint stays documented in `docs/API.md`.

## [1.2.0] - 2026-08-08

### Added

- Reauthentication. When NeN rejects the stored password, Home Assistant now prompts for a new one instead of failing silently every six hours. The existing config entry is updated in place, so entity IDs and recorded history survive; previously the only remedy was deleting and re-adding the integration, which lost both.
- Monthly Rate exposes `contract_activation_date`, from the contract's activation date.

### Fixed

- A network failure or an AWS outage during login was reported as an authentication error. Only a credential rejection from Cognito counts as one now; anything else is treated as transient and retried, so a passing outage cannot prompt for a password that is still correct.

## [1.1.0] - 2026-08-08

### Added

- An options flow to choose which contracts to set up, from the integration's **Configure** menu. Deselecting a contract removes its devices and entities; contracts added to the account later are set up automatically.
- Monthly Rate exposes `rate_before_discount`, `discount` and `cost_breakdown` attributes, the last splitting the rate into the categories NeN itself uses.
- `docs/API.md`, documenting the endpoints the integration calls.

### Fixed

- Monthly Rate ignored `subscriptionDiscount`, so accounts with a discount saw a higher rate than the NeN app shows. The sensor now reports the rate net of the discount. Accounts without a discount are unaffected.

### Internal

- `coordinator.py` brought under test, from no coverage to 94%.
- The CI type check now runs against the real dependencies. Without them installed, `ignore_missing_imports` was hiding every error that depended on aiohttp's or Home Assistant's types, including two genuine ones in `api.py`.

## [1.0.0] - 2026-08-08

First tagged release. Everything below is what the integration ships with, not a diff against an earlier version.

### Added

- Config flow for setup through the UI with a NeN account email and password, authenticating against Cognito.
- A separate device per contract/POD, so accounts with more than one property are represented distinctly.
- Electricity sensors: consumption year-to-date, annual cap, annual cap usage percentage, last day consumption.
- Gas sensors: consumption year-to-date, last month consumption.
- Sensors for both utilities: monthly rate, commodity unit price, last bill date, last bill charge date, last bill payment status.
- English and Italian translations for the config flow.
- Device deletion for contracts the account no longer reports, so closed contracts can be removed from the UI.

### Notes

- Data is polled every 6 hours. NeN publishes no official API, so endpoints may change without notice.
- These sensors expose account-level totals and are not suitable as primary sources for the Home Assistant Energy Dashboard. See the README for details.
- Requires Home Assistant 2026.4.4 or later, enforced through `hacs.json`.

[1.4.0]: https://github.com/abonforti/nen-hacs-component/releases/tag/v1.4.0
[1.3.0]: https://github.com/abonforti/nen-hacs-component/releases/tag/v1.3.0
[1.2.0]: https://github.com/abonforti/nen-hacs-component/releases/tag/v1.2.0
[1.1.0]: https://github.com/abonforti/nen-hacs-component/releases/tag/v1.1.0
[1.0.0]: https://github.com/abonforti/nen-hacs-component/releases/tag/v1.0.0
