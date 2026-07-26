# GitHub Integration Plan

The safest placement is a new `demo/` directory inside the existing documentation-oriented repository.

## Recommended tree

```text
quant-research-workstation/
├── README.md
├── LICENSE
├── images/
│   └── public-demo.png
└── demo/
    ├── app.py
    ├── README.md
    ├── requirements.txt
    ├── run_demo.bat
    ├── run_demo.sh
    └── docs/
        ├── PUBLIC_RELEASE_BOUNDARY.md
        ├── SECURITY_CHECKLIST.md
        ├── SOURCE_AUDIT_SUMMARY.md
        └── GITHUB_INTEGRATION.md
```

## Local integration commands

Run from a local clone of the repository:

```bash
mkdir -p demo images
cp -R quant-research-workstation-public-demo/app.py demo/
cp -R quant-research-workstation-public-demo/README.md demo/
cp -R quant-research-workstation-public-demo/requirements.txt demo/
cp -R quant-research-workstation-public-demo/run_demo.* demo/
cp -R quant-research-workstation-public-demo/docs demo/
cp quant-research-workstation-public-demo/screenshots/public-demo.png images/public-demo.png

git add demo images/public-demo.png
git diff --cached
git commit -m "Add portfolio-safe public workstation demo"
git push
```

## README section to add

```markdown
## Runnable Public Demo

A dependency-free Tkinter demo is available in [`demo/`](demo/). It reproduces the public panel hierarchy and research workflow using synthetic data and mock actions. Proprietary strategy logic, feature engineering, model implementations, datasets and execution integrations are intentionally excluded.

![Quant Research Workstation public demo](images/public-demo.png)
```

## Important history rule

Do not copy the private source into this repository and delete it in a later commit. Git history would retain the original content. Add only the reviewed public-demo directory.
