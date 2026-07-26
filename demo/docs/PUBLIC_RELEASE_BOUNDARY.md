# Public Release Boundary

## Release strategy

The public demo is a clean-room UI shell. It was built as an independent presentation layer rather than by deleting selected functions from the private monolithic application.

That distinction matters: a reduced copy of the private file can still expose class names, feature labels, default thresholds, model presets, file conventions, metadata schemas, comments, patch history and operational assumptions. The public shell avoids those leak paths by containing no import, runtime dependency or source-level reference to the private application.

## Included

- Panel hierarchy and operator workflow.
- Neutral model-family names.
- Synthetic charts, logs, metrics and tables.
- Generic validation terminology.
- Safe JSON exports explicitly marked as synthetic.
- Dependency-free Tkinter implementation.

## Excluded

- Private strategy and setup conditions.
- Feature engineering and feature names.
- Target, label and reward construction.
- Estimator definitions and training code.
- Hyperparameter presets and tuning ranges.
- Model loading, serialization and inference logic.
- Real backtest, risk and position-sizing algorithms.
- Execution bridges and messaging integrations.
- Private paths, datasets, model artifacts and credentials.

## Repository rule

Never import the private application from the public demo, even conditionally. Never copy a private function into the demo merely to make a button functional. Public buttons should use synthetic state or clearly labeled placeholders.
