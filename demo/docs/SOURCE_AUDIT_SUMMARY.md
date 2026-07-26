# Source Audit Summary

## Analyzed private source

- File size: 2,186,793 bytes
- Line count: 46,081
- SHA-256: `3b12a35e2925063a130d1fd3dcc96bec92a41d50c5b4ae09ab4916b5acf50dad`
- Python AST parse: successful
- Function definitions found: 1,299
- Class definitions found: 48
- Import nodes found: 799

## Main public-facing product areas observed

- Dataset loading and column-selection workspace.
- Trading-rule and setup-discovery panels.
- CatBoost classification, regression and gate/regime panels.
- Classic machine-learning model controls.
- Deep time-series model experimentation and walk-forward controls.
- Professional CSV forward-test, diagnostics, comparison and export panels.

## Why the original file should not be published in reduced form

The source contains many generations of patches, aliases, legacy implementations and repeated definitions. A manual deletion approach can leave behind sensitive implementation details through:

- feature-engineering helpers and internal column conventions;
- target, label and class-mapping behavior;
- model presets and tuning ranges;
- forward-test and equity/risk calculations;
- metadata schemas and model naming rules;
- cache, output and artifact conventions;
- comments describing internal design decisions;
- legacy code that may remain reachable after newer functions are removed.

The recommended public-release pattern is an independent UI shell with no dependency on the private source.

## Automated sensitive-string scan

A basic regex-based scan found no obvious embedded values matching common patterns for:

- API keys;
- GitHub tokens;
- AWS access keys;
- Telegram bot tokens;
- private-key blocks;
- hard-coded HTTP/HTTPS URLs;
- email addresses;
- Windows absolute paths.

This is not a guarantee that the private source is safe to publish. The primary exposure risk is proprietary trading and ML implementation detail, not only credentials.

## Demo response

The accompanying demo was built as a clean public shell and contains:

- no import from the private source;
- no third-party ML or trading dependencies;
- no real training or inference implementation;
- no production backtest, risk or execution logic;
- no private feature names or model presets;
- synthetic data, metrics, charts and exports only.
