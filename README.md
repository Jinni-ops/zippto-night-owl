# Zippto Night Owl 🌙

## Midnight Delivery Intelligence

India AI Open — Data Analyst (Gen AI)

**Prepared by:** Jaya Sharma

## Business Problem

Determine whether midnight-to-4 AM grocery
delivery generates profitable growth across
four cities.

## Key Findings

- Cleaned delivered orders: 316,981
- Post-launch orders: 173,726
- Night orders: 29,343
- Day contribution/order: INR 97.17
- Night contribution/order: INR -21.52
- Total night contribution: INR -631,513.43
- Free-delivery frequency lift: 14.85%

## Technology Stack

- Python, Pandas and NumPy
- DuckDB SQL
- SciPy statistical analysis
- Streamlit and Plotly
- Google Colab

## Project Files

| File | Description |
|---|---|
| Zippto_Night_Owl_Analysis.ipynb | Analysis notebook |
| app.py | Interactive dashboard |
| queries.sql | Twelve business queries |
| answer_table.csv | Answers with SQL |
| data_quality_audit.csv | Cleaning audit |
| financial_summary.csv | Unit economics |
| experiment_summary.csv | A/B group metrics |
| experiment_statistical_tests.csv | Tests and confidence intervals |
| weekly_experiment.csv | Weekly novelty analysis |
| Zippto_Business_Report.pdf | Report and CFO memo |

## Reproduce the Analysis

Download the official competition dataset and
run the notebook from top to bottom in Google Colab.

The SQL queries operate on analytical tables
prepared in the notebook.

## Run the Dashboard

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Methodology

Night orders are defined as 00:00 to 04:00 IST
from 28 September 2026 onward.

The dashboard uses a minimised derived dataset
without original customer identifiers.

## Recommendation

Redesign late-night delivery as a targeted pilot.
Reassess blanket free delivery and prioritise
city-level profitability.

## AI Assistance

AI-assisted code was executed and checked against
the supplied dataset. Verification methods and
limitations are documented in the business report.
