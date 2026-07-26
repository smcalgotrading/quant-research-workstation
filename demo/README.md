# Quant Research Workstation — Public Demo

![Quant Research Workstation public demo](screenshots/public-demo.png)

A lightweight, dependency-free desktop demo of the **Quant Research Workstation** interface and research workflow.

This repository is intentionally a **UI-only portfolio release**. It demonstrates how the workstation is organized without publishing proprietary trading logic, internal feature engineering, model implementations, private datasets, production risk formulas, or execution integrations.

## What the demo includes

- Research Studio with dataset preview, timeframe controls and synthetic candidate review.
- ML Studio panels for CatBoost, time-series models and classic ML baselines.
- Professional-style Forward Test Lab with setup, decision, risk, charts, metrics, predictions and schema-review tabs.
- Synthetic charts, tables, logs and exportable demo metadata.
- A clear public/private architecture boundary.

## What is intentionally excluded

- Trading setup definitions and signal-generation logic.
- Private feature names, encoders and preprocessing pipelines.
- Label, target, reward and threshold construction.
- Real model builders, training loops, presets and search spaces.
- Backtest, risk and position-sizing formulas used by the private application.
- Trained models, datasets, credentials, logs and local paths.
- MetaTrader, broker, Telegram or production execution connectivity.

## Run locally

```bash
python app.py
```

Requirements:

- Python 3.10+
- Tkinter, normally included with standard desktop Python installations
- No third-party Python packages

## Demo behavior

All rows, metrics, scores, charts and events shown by the application are synthetic. The action buttons run local mock workflows for interface demonstration only. No estimator is trained and no trading strategy is evaluated.

## Suggested placement

This package is designed to be added to the existing `quant-research-workstation` portfolio repository, for example:

```text
quant-research-workstation/
├── README.md
├── demo/
│   ├── app.py
│   ├── README.md
│   ├── requirements.txt
│   └── docs/
│       ├── PUBLIC_RELEASE_BOUNDARY.md
│       └── SECURITY_CHECKLIST.md
└── images/
    └── public-demo.png
```

## Disclaimer

This project is provided for software-architecture, UI and research-workflow demonstration. It is not financial advice, a trading recommendation, a live execution system, or evidence of future performance.
