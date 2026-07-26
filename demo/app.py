"""Quant Research Workstation — Public Demo Shell.

This module intentionally contains UI-only demonstration code. It does not include
proprietary strategy logic, model-training pipelines, execution connectivity,
private feature engineering, production risk logic, or internal data schemas.

Run:
    python app.py
"""

from __future__ import annotations

import csv
import json
import math
import random
import tkinter as tk
from dataclasses import asdict, dataclass
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Callable, Iterable

APP_TITLE = "Quant Research Workstation — Public Demo"
APP_VERSION = "0.1.0"


@dataclass(frozen=True)
class DemoMetric:
    name: str
    value: str


@dataclass(frozen=True)
class DemoCandidate:
    rank: int
    setup: str
    timeframe: str
    samples: int
    quality: str
    status: str


class QuantResearchDemo:
    """A standalone, dependency-free UI shell for portfolio demonstration."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1480x900")
        self.root.minsize(1120, 700)

        self.dataset_name = tk.StringVar(value="Embedded demo dataset")
        self.dataset_info = tk.StringVar(value="2,400 synthetic rows · 18 public-safe columns")
        self.output_folder = tk.StringVar(value=str(Path.cwd()))
        self.status = tk.StringVar(value="Public demo mode ready")
        self.progress = tk.DoubleVar(value=0.0)
        self.theme_var = tk.StringVar(value="dark")

        self.forward_metrics: list[DemoMetric] = []
        self.candidates: list[DemoCandidate] = []
        self.log_lines: list[str] = []
        self._active_after_ids: list[str] = []

        self._configure_style()
        self._build_shell()
        self._load_embedded_demo()
        self.root.protocol("WM_DELETE_WINDOW", self._close)

    # ------------------------------------------------------------------
    # Styling and shell
    # ------------------------------------------------------------------
    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        self.colors = {
            "bg": "#111827",
            "panel": "#182235",
            "panel_alt": "#202c42",
            "text": "#e5edf8",
            "muted": "#9ba9bc",
            "border": "#33445f",
            "accent": "#36c2a7",
            "accent_2": "#60a5fa",
            "warning": "#f6c85f",
            "danger": "#ef6a75",
            "good": "#71d6a0",
        }
        c = self.colors
        self.root.configure(background=c["bg"])
        style.configure(".", background=c["bg"], foreground=c["text"], font=("Segoe UI", 10))
        style.configure("TFrame", background=c["bg"])
        style.configure("Panel.TFrame", background=c["panel"])
        style.configure("AltPanel.TFrame", background=c["panel_alt"])
        style.configure("TLabel", background=c["bg"], foreground=c["text"])
        style.configure("Panel.TLabel", background=c["panel"], foreground=c["text"])
        style.configure("Muted.TLabel", background=c["panel"], foreground=c["muted"])
        style.configure("Title.TLabel", background=c["bg"], foreground=c["text"], font=("Segoe UI", 18, "bold"))
        style.configure("Subtitle.TLabel", background=c["bg"], foreground=c["muted"], font=("Segoe UI", 10))
        style.configure("Badge.TLabel", background=c["accent"], foreground="#071a17", padding=(9, 4), font=("Segoe UI", 9, "bold"))
        style.configure("WarningBadge.TLabel", background=c["warning"], foreground="#2c2100", padding=(9, 4), font=("Segoe UI", 9, "bold"))
        style.configure("Metric.TLabel", background=c["panel"], foreground=c["text"], font=("Segoe UI", 18, "bold"))
        style.configure("TButton", padding=(10, 7), background=c["panel_alt"], foreground=c["text"], bordercolor=c["border"])
        style.map("TButton", background=[("active", "#2b3a55")], foreground=[("disabled", "#6f7d91")])
        style.configure("Primary.TButton", background=c["accent"], foreground="#071a17", font=("Segoe UI", 10, "bold"))
        style.map("Primary.TButton", background=[("active", "#49d2b8")])
        style.configure("Danger.TButton", background="#4a2730", foreground="#ffdce1")
        style.configure("TNotebook", background=c["bg"], borderwidth=0)
        style.configure("TNotebook.Tab", background=c["panel"], foreground=c["muted"], padding=(14, 8))
        style.map("TNotebook.Tab", background=[("selected", c["panel_alt"])], foreground=[("selected", c["text"])])
        style.configure("TLabelframe", background=c["panel"], foreground=c["text"], bordercolor=c["border"], relief="solid")
        style.configure("TLabelframe.Label", background=c["panel"], foreground=c["text"], font=("Segoe UI", 10, "bold"))
        style.configure("TEntry", fieldbackground="#111b2b", foreground=c["text"], insertcolor=c["text"], bordercolor=c["border"])
        style.configure("TCombobox", fieldbackground="#111b2b", foreground=c["text"], arrowcolor=c["text"], bordercolor=c["border"])
        style.map("TCombobox", fieldbackground=[("readonly", "#111b2b")], foreground=[("readonly", c["text"])])
        style.configure("Treeview", background="#111b2b", fieldbackground="#111b2b", foreground=c["text"], rowheight=28, bordercolor=c["border"])
        style.configure("Treeview.Heading", background=c["panel_alt"], foreground=c["text"], font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", "#245b65")], foreground=[("selected", "#ffffff")])
        style.configure("Horizontal.TProgressbar", troughcolor="#0e1726", background=c["accent"], bordercolor=c["border"])
        style.configure("TCheckbutton", background=c["panel"], foreground=c["text"])
        style.map("TCheckbutton", background=[("active", c["panel"])])
        style.configure("TRadiobutton", background=c["panel"], foreground=c["text"])

    def _build_shell(self) -> None:
        shell = ttk.Frame(self.root, padding=12)
        shell.pack(fill="both", expand=True)
        shell.columnconfigure(1, weight=1)
        shell.rowconfigure(1, weight=1)

        self._build_header(shell)
        self._build_sidebar(shell)

        workspace = ttk.Frame(shell)
        workspace.grid(row=1, column=1, sticky="nsew", padx=(12, 0), pady=(10, 0))
        workspace.rowconfigure(0, weight=1)
        workspace.columnconfigure(0, weight=1)

        self.main_notebook = ttk.Notebook(workspace)
        self.main_notebook.grid(row=0, column=0, sticky="nsew")

        self.research_tab = ttk.Frame(self.main_notebook, padding=10)
        self.ml_tab = ttk.Frame(self.main_notebook, padding=10)
        self.forward_tab = ttk.Frame(self.main_notebook, padding=10)
        self.architecture_tab = ttk.Frame(self.main_notebook, padding=10)
        self.main_notebook.add(self.research_tab, text="Research Studio")
        self.main_notebook.add(self.ml_tab, text="ML Studio")
        self.main_notebook.add(self.forward_tab, text="Forward Test Lab")
        self.main_notebook.add(self.architecture_tab, text="Architecture & Scope")

        self._build_research_tab()
        self._build_ml_tab()
        self._build_forward_tab()
        self._build_architecture_tab()
        self._build_footer(shell)

    def _build_header(self, parent: ttk.Frame) -> None:
        header = ttk.Frame(parent)
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.columnconfigure(0, weight=1)

        left = ttk.Frame(header)
        left.grid(row=0, column=0, sticky="w")
        ttk.Label(left, text="Quant Research Workstation", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            left,
            text="Portfolio-safe desktop demo · UI workflow only · no strategy or execution engine",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        actions = ttk.Frame(header)
        actions.grid(row=0, column=1, sticky="e")
        ttk.Label(actions, text="PUBLIC DEMO", style="Badge.TLabel").pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="About release boundary", command=self._show_release_boundary).pack(side="left")

    def _build_sidebar(self, parent: ttk.Frame) -> None:
        sidebar = ttk.Frame(parent, style="Panel.TFrame", padding=12)
        sidebar.grid(row=1, column=0, sticky="ns", pady=(10, 0))
        sidebar.configure(width=300)
        sidebar.grid_propagate(False)

        ttk.Label(sidebar, text="Workspace", style="Panel.TLabel", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        ttk.Label(sidebar, text="Synthetic data and mock actions only", style="Muted.TLabel").pack(anchor="w", pady=(2, 10))

        data_box = ttk.LabelFrame(sidebar, text="Dataset preview", padding=10)
        data_box.pack(fill="x", pady=(0, 10))
        ttk.Label(data_box, textvariable=self.dataset_name, style="Panel.TLabel", wraplength=250).pack(anchor="w")
        ttk.Label(data_box, textvariable=self.dataset_info, style="Muted.TLabel", wraplength=250).pack(anchor="w", pady=(4, 8))
        ttk.Button(data_box, text="Load CSV headers", command=self._load_csv_headers).pack(fill="x", pady=2)
        ttk.Button(data_box, text="Use embedded demo", command=self._load_embedded_demo).pack(fill="x", pady=2)

        out_box = ttk.LabelFrame(sidebar, text="Export folder", padding=10)
        out_box.pack(fill="x", pady=(0, 10))
        ttk.Entry(out_box, textvariable=self.output_folder).pack(fill="x", pady=(0, 6))
        ttk.Button(out_box, text="Choose folder", command=self._choose_output_folder).pack(fill="x")

        scope_box = ttk.LabelFrame(sidebar, text="Public scope", padding=10)
        scope_box.pack(fill="x", pady=(0, 10))
        for text in (
            "✓ UI navigation and panel layout",
            "✓ Synthetic metrics and charts",
            "✓ Generic research workflow",
            "✕ Proprietary feature engineering",
            "✕ Training / scoring implementations",
            "✕ Broker or execution connectivity",
        ):
            style = "Muted.TLabel" if text.startswith("✕") else "Panel.TLabel"
            ttk.Label(scope_box, text=text, style=style, wraplength=250).pack(anchor="w", pady=2)

        ttk.Button(sidebar, text="Reset demo", command=self._reset_demo).pack(fill="x", pady=(4, 0))
        ttk.Button(sidebar, text="Exit", style="Danger.TButton", command=self._close).pack(fill="x", pady=(6, 0))

    def _build_footer(self, parent: ttk.Frame) -> None:
        footer = ttk.Frame(parent)
        footer.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        footer.columnconfigure(0, weight=1)
        ttk.Label(footer, textvariable=self.status, style="Subtitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Progressbar(footer, variable=self.progress, maximum=100).grid(row=0, column=1, sticky="e", ipadx=110)
        ttk.Label(footer, text=f"v{APP_VERSION}", style="Subtitle.TLabel").grid(row=0, column=2, sticky="e", padx=(12, 0))

    # ------------------------------------------------------------------
    # Research Studio
    # ------------------------------------------------------------------
    def _build_research_tab(self) -> None:
        tab = self.research_tab
        tab.columnconfigure(1, weight=1)
        tab.rowconfigure(0, weight=1)

        controls = ttk.Frame(tab, style="Panel.TFrame", padding=10)
        controls.grid(row=0, column=0, sticky="nsw", padx=(0, 10))

        dataset_box = ttk.LabelFrame(controls, text="Research configuration", padding=10)
        dataset_box.pack(fill="x", pady=(0, 8))
        self.research_mode = tk.StringVar(value="Rule discovery")
        self.algorithm = tk.StringVar(value="Greedy search")
        self.min_samples = tk.StringVar(value="120")
        self.max_rules = tk.StringVar(value="25")
        self._labeled_combo(dataset_box, "Workflow", self.research_mode, ["Rule discovery", "Feature review", "Candidate comparison"])
        self._labeled_combo(dataset_box, "Search mode", self.algorithm, ["Greedy search", "Association scan", "Genetic-style demo"])
        self._labeled_entry(dataset_box, "Minimum samples", self.min_samples)
        self._labeled_entry(dataset_box, "Max candidates", self.max_rules)

        tf_box = ttk.LabelFrame(controls, text="Timeframes", padding=10)
        tf_box.pack(fill="x", pady=(0, 8))
        self.tf_vars: dict[str, tk.BooleanVar] = {}
        for tf in ("H1", "M30", "M15", "M5", "M1"):
            var = tk.BooleanVar(value=tf in {"H1", "M30", "M15"})
            self.tf_vars[tf] = var
            ttk.Checkbutton(tf_box, text=tf, variable=var).pack(anchor="w")

        action_box = ttk.LabelFrame(controls, text="Demo actions", padding=10)
        action_box.pack(fill="x")
        ttk.Button(action_box, text="Preview feature groups", command=self._preview_feature_groups).pack(fill="x", pady=2)
        ttk.Button(action_box, text="Run mock discovery", style="Primary.TButton", command=self._run_mock_discovery).pack(fill="x", pady=2)
        ttk.Button(action_box, text="Export candidate summary", command=self._export_candidate_summary).pack(fill="x", pady=2)

        results = ttk.Frame(tab, style="Panel.TFrame", padding=10)
        results.grid(row=0, column=1, sticky="nsew")
        results.columnconfigure(0, weight=1)
        results.rowconfigure(1, weight=1)

        title_row = ttk.Frame(results, style="Panel.TFrame")
        title_row.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(title_row, text="Candidate setup overview", style="Panel.TLabel", font=("Segoe UI", 12, "bold")).pack(side="left")
        ttk.Label(title_row, text="All values are synthetic", style="WarningBadge.TLabel").pack(side="right")

        columns = ("rank", "setup", "timeframe", "samples", "quality", "status")
        self.candidate_tree = ttk.Treeview(results, columns=columns, show="headings")
        headings = {
            "rank": "Rank",
            "setup": "Public-safe setup label",
            "timeframe": "TF",
            "samples": "Samples",
            "quality": "Review score",
            "status": "Status",
        }
        widths = {"rank": 60, "setup": 300, "timeframe": 90, "samples": 100, "quality": 120, "status": 130}
        for col in columns:
            self.candidate_tree.heading(col, text=headings[col])
            self.candidate_tree.column(col, width=widths[col], anchor="center" if col != "setup" else "w")
        self.candidate_tree.grid(row=1, column=0, sticky="nsew")

        scroll = ttk.Scrollbar(results, orient="vertical", command=self.candidate_tree.yview)
        scroll.grid(row=1, column=1, sticky="ns")
        self.candidate_tree.configure(yscrollcommand=scroll.set)

        notes = ttk.LabelFrame(results, text="Review notes", padding=10)
        notes.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        ttk.Label(
            notes,
            text=(
                "The public demo shows how researchers move from dataset inspection to candidate review. "
                "Condition definitions, internal feature names, scoring formulas and strategy thresholds are intentionally replaced with neutral labels."
            ),
            style="Panel.TLabel",
            wraplength=900,
        ).pack(anchor="w")

    # ------------------------------------------------------------------
    # ML Studio
    # ------------------------------------------------------------------
    def _build_ml_tab(self) -> None:
        tab = self.ml_tab
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(0, weight=1)

        nb = ttk.Notebook(tab)
        nb.grid(row=0, column=0, sticky="nsew")

        cat = ttk.Frame(nb, padding=10)
        ts = ttk.Frame(nb, padding=10)
        classic = ttk.Frame(nb, padding=10)
        tools = ttk.Frame(nb, padding=10)
        nb.add(cat, text="CatBoost")
        nb.add(ts, text="Time-Series")
        nb.add(classic, text="Classic ML")
        nb.add(tools, text="Forward / Tools")

        self._build_catboost_panel(cat)
        self._build_timeseries_panel(ts)
        self._build_classic_ml_panel(classic)
        self._build_ml_tools_panel(tools)

    def _build_catboost_panel(self, parent: ttk.Frame) -> None:
        parent.columnconfigure(1, weight=1)
        left = ttk.Frame(parent, style="Panel.TFrame", padding=10)
        left.grid(row=0, column=0, sticky="nsw", padx=(0, 10))
        right = ttk.Frame(parent, style="Panel.TFrame", padding=10)
        right.grid(row=0, column=1, sticky="nsew")

        self.cb_task = tk.StringVar(value="Classification")
        self.cb_validation = tk.StringVar(value="Time-aware holdout")
        self.cb_device = tk.StringVar(value="Auto")
        self.cb_preset = tk.StringVar(value="Balanced demo")
        self._labeled_combo(left, "Task", self.cb_task, ["Classification", "Regression", "Gate / Regime"])
        self._labeled_combo(left, "Validation", self.cb_validation, ["Time-aware holdout", "Walk-forward preview"])
        self._labeled_combo(left, "Device", self.cb_device, ["Auto", "CPU", "GPU"])
        self._labeled_combo(left, "Public preset", self.cb_preset, ["Fast demo", "Balanced demo", "Robust demo"])
        ttk.Button(left, text="Run mock CatBoost job", style="Primary.TButton", command=lambda: self._run_mock_training("CatBoost")).pack(fill="x", pady=(10, 2))

        self.cb_summary = tk.Text(right, height=18, bg="#111b2b", fg=self.colors["text"], insertbackground=self.colors["text"], relief="flat", padx=12, pady=12)
        self.cb_summary.pack(fill="both", expand=True)
        self.cb_summary.insert("1.0", self._model_summary_text("CatBoost"))
        self.cb_summary.configure(state="disabled")

    def _build_timeseries_panel(self, parent: ttk.Frame) -> None:
        parent.columnconfigure(1, weight=1)
        left = ttk.Frame(parent, style="Panel.TFrame", padding=10)
        left.grid(row=0, column=0, sticky="nsw", padx=(0, 10))
        right = ttk.Frame(parent, style="Panel.TFrame", padding=10)
        right.grid(row=0, column=1, sticky="nsew")

        self.ts_model = tk.StringVar(value="TSMixer")
        self.ts_window = tk.StringVar(value="192")
        self.ts_horizon = tk.StringVar(value="1")
        self.ts_validation = tk.StringVar(value="3-fold walk-forward")
        self._labeled_combo(left, "Architecture", self.ts_model, ["TSMixer", "DLinear", "GRU", "Transformer Encoder"])
        self._labeled_entry(left, "Window length", self.ts_window)
        self._labeled_entry(left, "Forecast horizon", self.ts_horizon)
        self._labeled_combo(left, "Validation", self.ts_validation, ["Single holdout", "3-fold walk-forward", "5-fold walk-forward"])
        ttk.Button(left, text="Run mock time-series job", style="Primary.TButton", command=lambda: self._run_mock_training("Time-Series")).pack(fill="x", pady=(10, 2))

        self.ts_canvas = tk.Canvas(right, bg="#111b2b", highlightthickness=0, height=410)
        self.ts_canvas.pack(fill="both", expand=True)
        self.ts_canvas.bind("<Configure>", lambda _e: self._draw_training_preview(self.ts_canvas, "Time-Series validation preview"))

    def _build_classic_ml_panel(self, parent: ttk.Frame) -> None:
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(1, weight=1)
        top = ttk.Frame(parent, style="Panel.TFrame", padding=10)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        ttk.Label(top, text="Baseline model selection", style="Panel.TLabel", font=("Segoe UI", 12, "bold")).pack(side="left")
        ttk.Button(top, text="Run mock comparison", style="Primary.TButton", command=lambda: self._run_mock_training("Classic ML comparison")).pack(side="right")

        columns = ("model", "role", "validation", "score", "review")
        tree = ttk.Treeview(parent, columns=columns, show="headings")
        tree.grid(row=1, column=0, sticky="nsew")
        for col, title, width in (
            ("model", "Model family", 220),
            ("role", "Research role", 280),
            ("validation", "Validation", 190),
            ("score", "Synthetic score", 140),
            ("review", "Review status", 160),
        ):
            tree.heading(col, text=title)
            tree.column(col, width=width, anchor="w" if col in {"model", "role"} else "center")
        rows = [
            ("Logistic Regression", "Transparent baseline", "Sequential split", "0.61", "Baseline"),
            ("Random Forest", "Non-linear benchmark", "Sequential split", "0.66", "Review"),
            ("Gradient Boosting", "Boosted-tree benchmark", "Sequential split", "0.68", "Review"),
            ("SVM", "Margin-based benchmark", "Sequential split", "0.63", "Optional"),
        ]
        for row in rows:
            tree.insert("", "end", values=row)

    def _build_ml_tools_panel(self, parent: ttk.Frame) -> None:
        parent.columnconfigure(0, weight=1)
        public = ttk.LabelFrame(parent, text="Public-safe workflow", padding=12)
        public.grid(row=0, column=0, sticky="ew")
        steps = [
            "1. Load a dataset preview and select generic feature groups.",
            "2. Choose a model family and time-aware validation mode.",
            "3. Run a mock job to demonstrate status, logging and result review.",
            "4. Open the Forward Test Lab and inspect synthetic diagnostics.",
            "5. Export only demo metadata or screenshots — never private artifacts.",
        ]
        for step in steps:
            ttk.Label(public, text=step, style="Panel.TLabel").pack(anchor="w", pady=3)

        excluded = ttk.LabelFrame(parent, text="Intentionally excluded", padding=12)
        excluded.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        ttk.Label(
            excluded,
            text=(
                "No estimator construction, feature encoding, class mapping, target generation, hyperparameter presets, "
                "model serialization, inference pipeline or strategy-specific validation logic is present in this package."
            ),
            style="Panel.TLabel",
            wraplength=1000,
        ).pack(anchor="w")

    # ------------------------------------------------------------------
    # Forward Test Lab
    # ------------------------------------------------------------------
    def _build_forward_tab(self) -> None:
        tab = self.forward_tab
        tab.columnconfigure(1, weight=1)
        tab.rowconfigure(0, weight=1)

        controls = ttk.Frame(tab, style="Panel.TFrame", padding=10)
        controls.grid(row=0, column=0, sticky="nsw", padx=(0, 10))
        controls.configure(width=360)
        controls.grid_propagate(False)

        ctl_nb = ttk.Notebook(controls)
        ctl_nb.pack(fill="both", expand=True)
        setup = ttk.Frame(ctl_nb, padding=10)
        decision = ttk.Frame(ctl_nb, padding=10)
        risk = ttk.Frame(ctl_nb, padding=10)
        ctl_nb.add(setup, text="Setup")
        ctl_nb.add(decision, text="Decision")
        ctl_nb.add(risk, text="Risk / Export")

        self.forward_source = tk.StringVar(value="Synthetic score stream")
        self.forward_task = tk.StringVar(value="Classification")
        self.forward_method = tk.StringVar(value="Probability preview")
        self._labeled_combo(setup, "Source", self.forward_source, ["Synthetic score stream", "CSV score column preview"])
        self._labeled_combo(setup, "Task hint", self.forward_task, ["Classification", "Regression", "Gate / Binary"])
        self._labeled_combo(setup, "Prediction mode", self.forward_method, ["Probability preview", "Label preview", "Regression preview"])
        ttk.Label(setup, text="Model files are not loaded in the public demo.", style="Muted.TLabel", wraplength=290).pack(anchor="w", pady=(10, 0))

        self.direction_mode = tk.StringVar(value="Long + Short")
        self.buy_threshold = tk.StringVar(value="0.60")
        self.sell_threshold = tk.StringVar(value="0.40")
        self.min_confidence = tk.StringVar(value="0.10")
        self._labeled_combo(decision, "Direction", self.direction_mode, ["Long + Short", "Long only", "Short only"])
        self._labeled_entry(decision, "Buy threshold", self.buy_threshold)
        self._labeled_entry(decision, "Sell threshold", self.sell_threshold)
        self._labeled_entry(decision, "Minimum confidence", self.min_confidence)

        self.initial_balance = tk.StringVar(value="10000")
        self.risk_profile = tk.StringVar(value="Conservative demo")
        self.cost_assumption = tk.StringVar(value="Included")
        self._labeled_entry(risk, "Initial balance", self.initial_balance)
        self._labeled_combo(risk, "Risk profile", self.risk_profile, ["Conservative demo", "Balanced demo", "Stress demo"])
        self._labeled_combo(risk, "Cost assumption", self.cost_assumption, ["Included", "Excluded"])
        ttk.Button(risk, text="Run mock forward test", style="Primary.TButton", command=self._run_mock_forward).pack(fill="x", pady=(12, 3))
        ttk.Button(risk, text="Export demo report", command=self._export_forward_report).pack(fill="x", pady=3)

        results = ttk.Frame(tab)
        results.grid(row=0, column=1, sticky="nsew")
        results.columnconfigure(0, weight=1)
        results.rowconfigure(0, weight=1)
        self.forward_nb = ttk.Notebook(results)
        self.forward_nb.grid(row=0, column=0, sticky="nsew")

        charts = ttk.Frame(self.forward_nb, padding=8)
        metrics = ttk.Frame(self.forward_nb, padding=8)
        trades = ttk.Frame(self.forward_nb, padding=8)
        log = ttk.Frame(self.forward_nb, padding=8)
        validation = ttk.Frame(self.forward_nb, padding=8)
        self.forward_nb.add(charts, text="Charts")
        self.forward_nb.add(metrics, text="Metrics")
        self.forward_nb.add(trades, text="Trades / Predictions")
        self.forward_nb.add(log, text="Log")
        self.forward_nb.add(validation, text="Validation / Schema")

        self.forward_canvas = tk.Canvas(charts, bg="#111b2b", highlightthickness=0)
        self.forward_canvas.pack(fill="both", expand=True)
        self.forward_canvas.bind("<Configure>", lambda _e: self._draw_forward_charts())

        self.metrics_tree = ttk.Treeview(metrics, columns=("metric", "value"), show="headings")
        self.metrics_tree.pack(fill="both", expand=True)
        self.metrics_tree.heading("metric", text="Metric")
        self.metrics_tree.heading("value", text="Synthetic value")
        self.metrics_tree.column("metric", width=320, anchor="w")
        self.metrics_tree.column("value", width=180, anchor="center")

        columns = ("row", "time", "score", "signal", "equity", "review")
        self.trades_tree = ttk.Treeview(trades, columns=columns, show="headings")
        self.trades_tree.pack(fill="both", expand=True)
        for col, title, width in (
            ("row", "Row", 70), ("time", "Demo time", 160), ("score", "Score", 100),
            ("signal", "Signal", 100), ("equity", "Equity", 130), ("review", "Review", 150),
        ):
            self.trades_tree.heading(col, text=title)
            self.trades_tree.column(col, width=width, anchor="center")

        self.log_text = tk.Text(log, bg="#111b2b", fg=self.colors["text"], insertbackground=self.colors["text"], relief="flat", padx=12, pady=12)
        self.log_text.pack(fill="both", expand=True)
        self.log_text.configure(state="disabled")

        schema_tree = ttk.Treeview(validation, columns=("field", "role", "status"), show="headings")
        schema_tree.pack(fill="both", expand=True)
        for col, title, width in (("field", "Public demo field", 260), ("role", "Role", 420), ("status", "Status", 140)):
            schema_tree.heading(col, text=title)
            schema_tree.column(col, width=width, anchor="w" if col != "status" else "center")
        for row in (
            ("timestamp", "Display ordering only", "Synthetic"),
            ("public_score", "Mock score for UI visualization", "Synthetic"),
            ("demo_signal", "Generic long / flat / short state", "Synthetic"),
            ("demo_equity", "Illustrative chart series", "Synthetic"),
            ("private_features", "Not included", "Excluded"),
            ("production_target", "Not included", "Excluded"),
        ):
            schema_tree.insert("", "end", values=row)

    # ------------------------------------------------------------------
    # Architecture tab
    # ------------------------------------------------------------------
    def _build_architecture_tab(self) -> None:
        tab = self.architecture_tab
        tab.columnconfigure(0, weight=1)
        tab.columnconfigure(1, weight=1)
        tab.rowconfigure(1, weight=1)

        ttk.Label(tab, text="Public architecture boundary", style="Title.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        public = ttk.LabelFrame(tab, text="Included in this repository", padding=14)
        public.grid(row=1, column=0, sticky="nsew", padx=(0, 6))
        private = ttk.LabelFrame(tab, text="Kept private", padding=14)
        private.grid(row=1, column=1, sticky="nsew", padx=(6, 0))

        for item in (
            "Desktop navigation and visual hierarchy",
            "Research, ML and forward-test panel structure",
            "Synthetic charts, metrics and tables",
            "Generic time-aware validation terminology",
            "Portfolio documentation and release boundary",
            "Dependency-free Tkinter demo shell",
        ):
            ttk.Label(public, text=f"✓  {item}", style="Panel.TLabel", wraplength=480).pack(anchor="w", pady=5)

        for item in (
            "Trading setup definitions and signal rules",
            "Private feature names and engineering code",
            "Labels, thresholds and reward construction",
            "Model builders, presets and trained artifacts",
            "Backtest / risk formulas used in production",
            "Broker, MetaTrader, Telegram or execution bridges",
            "Private paths, datasets, credentials and logs",
        ):
            ttk.Label(private, text=f"✕  {item}", style="Muted.TLabel", wraplength=480).pack(anchor="w", pady=5)

        flow = ttk.LabelFrame(tab, text="Safe public workflow", padding=14)
        flow.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        ttk.Label(
            flow,
            text=(
                "Dataset Preview  →  Rule / Feature Review  →  Model Family Selection  →  Time-Aware Validation  →  "
                "Synthetic Forward Diagnostics  →  Public Demo Export"
            ),
            style="Panel.TLabel",
            font=("Segoe UI", 11, "bold"),
            wraplength=1050,
        ).pack(anchor="center", pady=10)

    # ------------------------------------------------------------------
    # Reusable controls
    # ------------------------------------------------------------------
    @staticmethod
    def _labeled_entry(parent: tk.Misc, label: str, variable: tk.StringVar) -> ttk.Entry:
        ttk.Label(parent, text=label, style="Panel.TLabel").pack(anchor="w", pady=(7, 2))
        entry = ttk.Entry(parent, textvariable=variable)
        entry.pack(fill="x")
        return entry

    @staticmethod
    def _labeled_combo(parent: tk.Misc, label: str, variable: tk.StringVar, values: Iterable[str]) -> ttk.Combobox:
        ttk.Label(parent, text=label, style="Panel.TLabel").pack(anchor="w", pady=(7, 2))
        combo = ttk.Combobox(parent, textvariable=variable, values=list(values), state="readonly")
        combo.pack(fill="x")
        return combo

    # ------------------------------------------------------------------
    # Demo data and actions
    # ------------------------------------------------------------------
    def _load_embedded_demo(self) -> None:
        self.dataset_name.set("Embedded demo dataset")
        self.dataset_info.set("2,400 synthetic rows · 18 public-safe columns")
        self.status.set("Embedded synthetic dataset loaded")
        self._log("Loaded embedded synthetic dataset. No private data or production schema is present.")
        self.candidates = self._default_candidates()
        self._refresh_candidates()
        self._populate_forward_results(seed=13)

    def _load_csv_headers(self) -> None:
        path = filedialog.askopenfilename(title="Select a CSV for header preview", filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8-sig", newline="") as handle:
                reader = csv.reader(handle)
                header = next(reader, [])
                row_count = sum(1 for _ in reader)
            self.dataset_name.set(Path(path).name)
            self.dataset_info.set(f"{row_count:,} rows · {len(header)} columns · headers only")
            self.status.set("CSV header preview loaded — no model or strategy processing performed")
            self._log(f"Previewed CSV: {Path(path).name} ({len(header)} columns).")
            messagebox.showinfo(
                "Public demo preview",
                "The public demo reads only CSV headers and row count. It does not run proprietary preprocessing or model logic.",
            )
        except (OSError, UnicodeError, csv.Error) as exc:
            messagebox.showerror("CSV preview", str(exc))

    def _choose_output_folder(self) -> None:
        folder = filedialog.askdirectory(title="Choose demo export folder")
        if folder:
            self.output_folder.set(folder)

    def _preview_feature_groups(self) -> None:
        groups = [
            "Market context (generic)",
            "Structure state (generic)",
            "Momentum state (generic)",
            "Volatility context (generic)",
            "Timing context (generic)",
        ]
        messagebox.showinfo("Public-safe feature groups", "\n".join(f"• {g}" for g in groups))
        self.status.set("Public-safe feature groups previewed")

    def _run_mock_discovery(self) -> None:
        self._run_progress_sequence(
            label="Mock rule discovery",
            steps=[15, 35, 58, 78, 100],
            on_complete=self._complete_mock_discovery,
        )

    def _complete_mock_discovery(self) -> None:
        rng = random.Random(22)
        enabled = [tf for tf, var in self.tf_vars.items() if var.get()] or ["M15"]
        names = [
            "Context Cluster A",
            "Momentum Cluster B",
            "Structure Cluster C",
            "Volatility Cluster D",
            "Timing Cluster E",
            "Hybrid Cluster F",
            "Context Cluster G",
            "Confirmation Cluster H",
        ]
        self.candidates = []
        for idx, name in enumerate(names, start=1):
            tf = enabled[(idx - 1) % len(enabled)]
            samples = rng.randint(145, 780)
            quality = f"{rng.uniform(0.58, 0.81):.2f}"
            status = "Review" if idx <= 4 else "Watchlist"
            self.candidates.append(DemoCandidate(idx, name, tf, samples, quality, status))
        self._refresh_candidates()
        self._log("Completed mock discovery with synthetic candidate labels.")
        self.status.set("Mock discovery complete — synthetic candidates generated")

    def _run_mock_training(self, family: str) -> None:
        self._run_progress_sequence(
            label=f"Mock {family} job",
            steps=[12, 28, 46, 67, 85, 100],
            on_complete=lambda: self._complete_mock_training(family),
        )

    def _complete_mock_training(self, family: str) -> None:
        self._log(f"{family}: completed synthetic validation preview.")
        self.status.set(f"{family} mock job complete — no estimator was trained")
        if family == "Time-Series":
            self._draw_training_preview(self.ts_canvas, "Time-Series validation preview", seed=31)
        messagebox.showinfo(
            "Mock job complete",
            f"{family} workflow completed in demonstration mode. No estimator, private feature set or model artifact was created.",
        )

    def _run_mock_forward(self) -> None:
        self._run_progress_sequence(
            label="Mock forward test",
            steps=[18, 39, 63, 82, 100],
            on_complete=lambda: self._complete_mock_forward(seed=47),
        )

    def _complete_mock_forward(self, seed: int) -> None:
        self._populate_forward_results(seed=seed)
        self.forward_nb.select(0)
        self._log("Mock forward test complete. Results are illustrative and not trading performance.")
        self.status.set("Mock forward test complete — synthetic diagnostics refreshed")

    def _run_progress_sequence(self, label: str, steps: list[int], on_complete: Callable[[], None]) -> None:
        self._cancel_after_callbacks()
        self.progress.set(0)
        self.status.set(f"{label} started")
        self._log(f"{label} started in public demo mode.")

        def advance(index: int) -> None:
            self.progress.set(steps[index])
            self.status.set(f"{label}: {steps[index]}%")
            if index + 1 < len(steps):
                callback_id = self.root.after(160, advance, index + 1)
                self._active_after_ids.append(callback_id)
            else:
                self.progress.set(0)
                on_complete()

        advance(0)

    def _cancel_after_callbacks(self) -> None:
        for callback_id in self._active_after_ids:
            try:
                self.root.after_cancel(callback_id)
            except tk.TclError:
                pass
        self._active_after_ids.clear()

    # ------------------------------------------------------------------
    # Display helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _default_candidates() -> list[DemoCandidate]:
        return [
            DemoCandidate(1, "Context Cluster A", "H1", 642, "0.76", "Review"),
            DemoCandidate(2, "Structure Cluster B", "M30", 511, "0.72", "Review"),
            DemoCandidate(3, "Momentum Cluster C", "M15", 438, "0.69", "Watchlist"),
            DemoCandidate(4, "Volatility Cluster D", "M15", 306, "0.65", "Watchlist"),
            DemoCandidate(5, "Timing Cluster E", "M5", 224, "0.62", "Exploratory"),
        ]

    def _refresh_candidates(self) -> None:
        for item in self.candidate_tree.get_children():
            self.candidate_tree.delete(item)
        for candidate in self.candidates:
            self.candidate_tree.insert("", "end", values=(
                candidate.rank,
                candidate.setup,
                candidate.timeframe,
                candidate.samples,
                candidate.quality,
                candidate.status,
            ))

    def _populate_forward_results(self, seed: int) -> None:
        rng = random.Random(seed)
        start = 10_000.0
        equity = [start]
        signals: list[int] = []
        scores: list[float] = []
        for i in range(180):
            score = min(0.96, max(0.04, 0.5 + 0.18 * math.sin(i / 10.5) + rng.uniform(-0.12, 0.12)))
            signal = 1 if score >= 0.63 else -1 if score <= 0.37 else 0
            drift = 0.00045 + rng.uniform(-0.0022, 0.0022)
            if signal == 0:
                drift *= 0.18
            equity.append(max(9_300.0, equity[-1] * (1 + drift)))
            signals.append(signal)
            scores.append(score)

        final = equity[-1]
        peak = equity[0]
        max_dd = 0.0
        for value in equity:
            peak = max(peak, value)
            max_dd = min(max_dd, value - peak)
        trades = sum(1 for s in signals if s)
        long_count = signals.count(1)
        short_count = signals.count(-1)

        self.forward_metrics = [
            DemoMetric("Rows reviewed", "180"),
            DemoMetric("Synthetic signals", str(trades)),
            DemoMetric("Long / Short", f"{long_count} / {short_count}"),
            DemoMetric("Illustrative final equity", f"{final:,.2f}"),
            DemoMetric("Illustrative return", f"{(final / start - 1) * 100:.2f}%"),
            DemoMetric("Illustrative max drawdown", f"{max_dd:,.2f}"),
            DemoMetric("Data source", "Synthetic"),
            DemoMetric("Performance claim", "None"),
        ]

        self._equity_series = equity
        self._score_series = scores
        self._signal_series = signals
        self._refresh_metrics()
        self._refresh_trades()
        self._draw_forward_charts()

    def _refresh_metrics(self) -> None:
        for item in self.metrics_tree.get_children():
            self.metrics_tree.delete(item)
        for metric in self.forward_metrics:
            self.metrics_tree.insert("", "end", values=(metric.name, metric.value))

    def _refresh_trades(self) -> None:
        for item in self.trades_tree.get_children():
            self.trades_tree.delete(item)
        for idx in range(0, min(24, len(self._score_series))):
            signal = self._signal_series[idx]
            label = "LONG" if signal == 1 else "SHORT" if signal == -1 else "FLAT"
            review = "Synthetic event" if signal else "No action"
            self.trades_tree.insert("", "end", values=(
                idx + 1,
                f"2026-01-{(idx % 28) + 1:02d} 10:{(idx * 5) % 60:02d}",
                f"{self._score_series[idx]:.3f}",
                label,
                f"{self._equity_series[idx + 1]:,.2f}",
                review,
            ))

    def _draw_forward_charts(self) -> None:
        canvas = self.forward_canvas
        if not hasattr(self, "_equity_series"):
            return
        canvas.delete("all")
        width = max(800, canvas.winfo_width())
        height = max(520, canvas.winfo_height())
        gap = 18
        half_w = (width - gap * 3) / 2
        half_h = (height - gap * 3) / 2
        rects = [
            (gap, gap, gap + half_w, gap + half_h, "Illustrative equity"),
            (gap * 2 + half_w, gap, width - gap, gap + half_h, "Illustrative drawdown"),
            (gap, gap * 2 + half_h, gap + half_w, height - gap, "Synthetic score stream"),
            (gap * 2 + half_w, gap * 2 + half_h, width - gap, height - gap, "Signal mix"),
        ]
        for x1, y1, x2, y2, title in rects:
            canvas.create_rectangle(x1, y1, x2, y2, fill="#121d2e", outline=self.colors["border"])
            canvas.create_text(x1 + 12, y1 + 15, text=title, fill=self.colors["text"], anchor="w", font=("Segoe UI", 10, "bold"))

        self._draw_line_chart(canvas, rects[0], self._equity_series, self.colors["accent"])
        peak = self._equity_series[0]
        dd: list[float] = []
        for value in self._equity_series:
            peak = max(peak, value)
            dd.append(value - peak)
        self._draw_line_chart(canvas, rects[1], dd, self.colors["danger"])
        self._draw_line_chart(canvas, rects[2], self._score_series, self.colors["accent_2"], min_value=0.0, max_value=1.0)
        self._draw_signal_mix(canvas, rects[3], self._signal_series)

    def _draw_training_preview(self, canvas: tk.Canvas, title: str, seed: int = 19) -> None:
        if not canvas.winfo_exists():
            return
        canvas.delete("all")
        width = max(760, canvas.winfo_width())
        height = max(380, canvas.winfo_height())
        canvas.create_text(18, 18, text=title, fill=self.colors["text"], anchor="w", font=("Segoe UI", 11, "bold"))
        canvas.create_text(18, 42, text="Synthetic learning curves — no model training", fill=self.colors["muted"], anchor="w", font=("Segoe UI", 9))
        rng = random.Random(seed)
        train = []
        valid = []
        for epoch in range(30):
            train.append(0.88 * math.exp(-epoch / 13) + 0.10 + rng.uniform(-0.015, 0.015))
            valid.append(0.76 * math.exp(-epoch / 10) + 0.20 + rng.uniform(-0.025, 0.025))
        rect = (18, 62, width - 18, height - 24, "")
        canvas.create_rectangle(rect[0], rect[1], rect[2], rect[3], fill="#121d2e", outline=self.colors["border"])
        self._draw_line_chart(canvas, rect, train, self.colors["accent"], padding_top=12)
        self._draw_line_chart(canvas, rect, valid, self.colors["accent_2"], padding_top=12)
        canvas.create_text(width - 190, 22, text="Train preview", fill=self.colors["accent"], anchor="w")
        canvas.create_text(width - 92, 22, text="Validation", fill=self.colors["accent_2"], anchor="w")

    @staticmethod
    def _draw_line_chart(
        canvas: tk.Canvas,
        rect: tuple[float, float, float, float, str],
        values: list[float],
        color: str,
        *,
        min_value: float | None = None,
        max_value: float | None = None,
        padding_top: float = 34,
    ) -> None:
        x1, y1, x2, y2, _title = rect
        pad_x = 12
        top = y1 + padding_top
        bottom = y2 - 14
        left = x1 + pad_x
        right = x2 - pad_x
        if not values or right <= left or bottom <= top:
            return
        lo = min(values) if min_value is None else min_value
        hi = max(values) if max_value is None else max_value
        if math.isclose(lo, hi):
            hi = lo + 1.0
        points: list[float] = []
        count = len(values)
        for idx, value in enumerate(values):
            x = left + (right - left) * idx / max(1, count - 1)
            y = bottom - (bottom - top) * (value - lo) / (hi - lo)
            points.extend((x, y))
        if len(points) >= 4:
            canvas.create_line(*points, fill=color, width=2, smooth=True)

    def _draw_signal_mix(self, canvas: tk.Canvas, rect: tuple[float, float, float, float, str], signals: list[int]) -> None:
        x1, y1, x2, y2, _title = rect
        counts = [("Long", signals.count(1), self.colors["accent"]), ("Flat", signals.count(0), self.colors["muted"]), ("Short", signals.count(-1), self.colors["danger"])]
        total = max(1, len(signals))
        bar_x1 = x1 + 28
        bar_x2 = x2 - 28
        top = y1 + 52
        row_h = max(34, (y2 - top - 20) / 3)
        for idx, (label, count, color) in enumerate(counts):
            y = top + idx * row_h
            canvas.create_text(bar_x1, y, text=f"{label}: {count}", fill=self.colors["text"], anchor="w")
            canvas.create_rectangle(bar_x1, y + 14, bar_x2, y + 25, fill="#0b1422", outline="")
            fill_x = bar_x1 + (bar_x2 - bar_x1) * count / total
            canvas.create_rectangle(bar_x1, y + 14, fill_x, y + 25, fill=color, outline="")

    @staticmethod
    def _model_summary_text(family: str) -> str:
        return (
            f"{family} public demo panel\n\n"
            "Purpose\n"
            "• Demonstrate task selection, validation mode and operator workflow.\n"
            "• Show where training status, diagnostics and artifacts would appear.\n\n"
            "Public behavior\n"
            "• Buttons run a timed mock workflow only.\n"
            "• Metrics are synthetic and are not evidence of trading performance.\n"
            "• No estimator object, private feature list or model file is produced.\n\n"
            "Private implementation boundary\n"
            "• Data preprocessing and encoding\n"
            "• Label and target construction\n"
            "• Hyperparameter presets and search spaces\n"
            "• Training, validation and serialization code\n"
            "• Production inference and execution integration\n"
        )

    def _log(self, message: str) -> None:
        self.log_lines.append(message)
        self.log_lines = self.log_lines[-250:]
        if hasattr(self, "log_text"):
            self.log_text.configure(state="normal")
            self.log_text.delete("1.0", "end")
            for idx, line in enumerate(self.log_lines, start=1):
                self.log_text.insert("end", f"[{idx:03d}] {line}\n")
            self.log_text.configure(state="disabled")
            self.log_text.see("end")

    # ------------------------------------------------------------------
    # Exports
    # ------------------------------------------------------------------
    def _export_candidate_summary(self) -> None:
        target = filedialog.asksaveasfilename(
            title="Export synthetic candidate summary",
            initialdir=self.output_folder.get(),
            initialfile="demo_candidates.json",
            defaultextension=".json",
            filetypes=[("JSON", "*.json")],
        )
        if not target:
            return
        payload = {
            "artifact": "public_demo_candidates",
            "synthetic": True,
            "performance_claim": False,
            "candidates": [asdict(item) for item in self.candidates],
        }
        self._write_json(target, payload)

    def _export_forward_report(self) -> None:
        target = filedialog.asksaveasfilename(
            title="Export synthetic forward report",
            initialdir=self.output_folder.get(),
            initialfile="demo_forward_report.json",
            defaultextension=".json",
            filetypes=[("JSON", "*.json")],
        )
        if not target:
            return
        payload = {
            "artifact": "public_demo_forward_report",
            "synthetic": True,
            "financial_advice": False,
            "performance_claim": False,
            "metrics": [asdict(metric) for metric in self.forward_metrics],
            "release_boundary": "UI shell only; proprietary implementation excluded",
        }
        self._write_json(target, payload)

    def _write_json(self, target: str, payload: dict[str, object]) -> None:
        try:
            Path(target).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
            self.status.set(f"Demo artifact exported: {Path(target).name}")
            self._log(f"Exported synthetic demo artifact: {Path(target).name}")
            messagebox.showinfo("Export complete", f"Saved public demo artifact:\n{target}")
        except OSError as exc:
            messagebox.showerror("Export failed", str(exc))

    # ------------------------------------------------------------------
    # Dialogs and lifecycle
    # ------------------------------------------------------------------
    def _show_release_boundary(self) -> None:
        messagebox.showinfo(
            "Public release boundary",
            "This repository demonstrates interface design and research workflow only.\n\n"
            "Excluded: proprietary trading logic, feature engineering, target construction, model implementation, "
            "risk formulas, credentials, datasets, execution bridges and production artifacts.",
        )

    def _reset_demo(self) -> None:
        self._cancel_after_callbacks()
        self.progress.set(0)
        self.log_lines.clear()
        if hasattr(self, "log_text"):
            self.log_text.configure(state="normal")
            self.log_text.delete("1.0", "end")
            self.log_text.configure(state="disabled")
        self._load_embedded_demo()
        self.main_notebook.select(0)
        self.status.set("Demo reset complete")

    def _close(self) -> None:
        self._cancel_after_callbacks()
        self.root.destroy()


def main() -> None:
    root = tk.Tk()
    QuantResearchDemo(root)
    root.mainloop()


if __name__ == "__main__":
    main()
