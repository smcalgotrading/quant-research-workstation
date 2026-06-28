# Architecture Overview

## Purpose

This project is a **quantitative strategy research workstation** designed for structured experimentation on market data. It combines data preparation, setup discovery, model training, validation, experiment tracking, and forward testing inside a unified desktop environment.

The system is intended for **research workflows**, not live order execution.

## High-Level Architecture

The workstation is organized into five functional layers:

1. **Data Ingestion and Preparation**
2. **Discovery and Setup Mining**
3. **Modeling and Forecasting**
4. **Validation and Forward Testing**
5. **Experiment Tracking and Artifact Management**

``` text
CSV Data
   |
   v
Data Preparation
   |
   +--> Rule / Setup Discovery
   |
   +--> Classical ML
   |
   +--> Deep Time-Series Models
   |
   +--> NeuralForecast Workflows
   |
   v
Time-Aware Validation
   |
   v
Forward Testing
   |
   v
Artifacts, Reports, Leaderboards


```


## 1. Data Ingestion and Preparation

The platform starts from structured CSV-based market datasets. This layer is responsible for transforming raw research inputs into modeling-ready data.

### Responsibilities
- CSV loading
- column selection
- filtering by timeframe or conditions
- missing-value handling
- feature selection
- target selection
- leakage-aware preprocessing
- rolling or sequential data preparation
- sliding-window generation for time-series workflows

### Output
Prepared tabular or sequential datasets used by downstream modules.

## 2. Discovery and Setup Mining

This layer is focused on extracting interpretable combinations of feature conditions that may correlate with directional bias or reward asymmetry.

### Included methods
- association rule mining
- FP-Growth
- ECLAT
- directional support analysis
- reward-based filtering
- skew analysis
- greedy search
- genetic search

### Purpose
This module helps identify:
- candidate setups for further validation
- interpretable rule combinations
- potentially profitable feature interactions
- high-priority regions of the search space

## 3. Modeling and Forecasting

The modeling layer supports multiple research tracks under one interface.

### A. Classical Machine Learning
Typical supported model families:
- Logistic Regression
- Linear Regression
- Random Forest
- Gradient Boosting
- XGBoost
- LightGBM
- CatBoost
- SVM / SVR

### B. Deep Time-Series Modeling
Typical supported architectures:
- DLinear
- TSMixer
- GRU
- LSTM with attention
- Transformer Encoder
- CNN1D
- TCN
- ResNet1D

### C. NeuralForecast Integration
Typical supported families:
- PatchTST
- TFT
- NHITS
- NBEATSx
- TimesNet
- TiDE
- iTransformer

### Supported problem types
- binary classification
- multi-class classification
- regression
- directional prediction
- reward prediction
- sequence forecasting

## 4. Validation and Forward Testing

This layer ensures that research results are evaluated under time-aware conditions.

### Validation methods
- sequential splits
- walk-forward optimization
- purged validation
- embargoed validation
- fold-based evaluation
- last-fold preservation for live-style scoring

### Forward testing
The forward-testing module applies trained models to unseen CSV datasets and evaluates model decisions under out-of-sample conditions.

### Typical outputs
- predictions
- trade activation signals
- buy / sell / no-trade decisions
- equity curves
- drawdown charts
- summary metrics

## 5. Experiment Tracking and Artifact Management

This layer organizes research runs into reproducible outputs.

### Responsibilities
- hyperparameter sweeps
- leaderboard creation
- best-model tracking
- metadata capture
- duplicate-run control
- output folder management
- saved model persistence
- chart and report export

### Typical artifacts
- CSV reports
- JSON summaries
- model files
- charts
- fold-level logs
- leaderboard tables

## Interface Role

The application is implemented as a desktop research interface that coordinates multiple workflows from one place.

### Interface functions
- dataset loading
- filter configuration
- feature and target setup
- rule-discovery controls
- model configuration
- sweep launching
- validation monitoring
- forward-test execution
- result visualization

## Design Boundary

This repository represents a **research and validation environment**.

### In scope
- strategy research
- setup discovery
- model training
- validation
- experiment comparison
- forward testing

### Out of scope
- broker APIs
- order routing
- execution engines
- live position management
- production trading infrastructure

## Repository Note

The public repository may expose only selected components of the overall workstation, such as:
- documentation
- screenshots
- workflow descriptions
- architecture notes
- selected non-sensitive modules

Private datasets, live execution systems, and full proprietary research infrastructure are intentionally excluded.