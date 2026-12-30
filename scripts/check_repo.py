#!/usr/bin/env python3
"""Repository checks: fail loudly when the data or the documentation drifts."""
import csv, hashlib, json, os, re, sys

FAILS = []
def check(name, condition, detail=""):
    if condition:
        print(f"ok   {name}")
    else:
        FAILS.append(f"{name}: {detail}")
        print(f"FAIL {name}: {detail}")

def rows(path):
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        return list(csv.DictReader(f))

def header(path):
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        return next(csv.reader(f))


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def p(*a): return os.path.join(ROOT, *a)

check("dbt project", os.path.exists(p("dbt", "dbt_project.yml")))
check("dbt profile example", os.path.exists(p("dbt", "profiles.yml.example")),
      "a fresh clone cannot build without it")
models = [f for _, _, fs in os.walk(p("dbt", "models")) for f in fs if f.endswith(".sql")]
check("dbt models present", len(models) >= 25, f"found {len(models)}")
singular = [f for f in os.listdir(p("dbt", "tests")) if f.endswith(".sql")]
check("seven singular tests", len(singular) == 7, f"found {len(singular)}")
notebooks = [f for f in os.listdir(p("notebooks")) if f.endswith(".ipynb")]
check("five notebooks", len(notebooks) == 5, f"found {len(notebooks)}")
check("streamlit app", os.path.exists(p("streamlit_app", "app.py")))
check("static dashboard", os.path.exists(p("index.html")))
html = open(p("index.html"), encoding="utf-8").read()
charts = html.count("Plotly.newPlot") + html.count("Plotly.react")
check("dashboard has charts", charts >= 10, f"{charts} charts")
for doc in ("docs/ARCHITECTURE.svg", "docs/DATA_SOURCE.md", "docs/DATA_QUALITY_CHECKS.md", "docs/RUNBOOK.md"):
    check(f"doc {doc}", os.path.exists(p(doc)))
readme = open(p("README.md"), encoding="utf-8").read()
check("readme links the data source", "docs/DATA_SOURCE.md" in readme)
check("readme states the licence", "CC BY-NC-SA 4.0" in readme)
sys.exit(1 if FAILS else 0)
