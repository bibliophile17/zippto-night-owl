# Zippto Night Owl: are late-night orders making or losing money?

Zippto, a 10-minute grocery app, launched midnight-to-4 AM delivery in 4 cities and waived the night delivery fee for a random half of users. The CFO thinks nights burn cash; Growth says they build a habit. This project tests both claims on 16 weeks of order data (launch: 28 September 2026).

- **Live dashboard:** https://zippto-night-owl-ar2pswjpjvqfappzbsmcg3q.streamlit.app/
- **Repository:** _add GitHub URL_
- [Final report](FINAL_REPORT.md) · [CFO memo](CFO_MEMO.md) · [Technical appendix](REPORT.md)

## Key findings (since launch)

| Measure | Night | Day |
|---|---|---|
| Contribution margin per order | −₹21.52 | ₹97.17 |
| Average order value (GMV) | ₹475.08 | ₹575.30 |
| On-time (against each order's promise) | 80.31% | 66.58% |
| Refund rate | 2.719% | 1.810% |

- Nights are 16.89% of orders and lost ₹631,513 in 8 weeks. A store needs about 47 orders a night to break even at the current fee mix; it gets 33.
- Free delivery raised night orders per user by 14.85% (95% CI +10.0% to +19.7%), but lowered night margin. The lift fell from +31.9% in weeks 1–2 to +9.4% in weeks 3–8.
- A habit effect is not shown: of users ordering at night in weeks 1–2, 53% (free) and 54% (control) did so in weeks 7–8.

**Recommendation:** end free night delivery, keep Bengaluru nights at ₹25 and review after 4 weeks. **Untested proposal:** run fewer night stores for 4 weeks in Mumbai, Gurugram and Hyderabad, and pause a city if its nights still lose money. Bengaluru loses ₹1.77 per night order today; its profit at ₹25 is an estimate, not an observed result.

## Data and method

The dataset has 340,249 raw order rows. Cleaning removes 3,702 duplicate rows, converts 102,224 UTC timestamps to IST, standardises city names, links refunds to their orders and removes test and cancelled orders, leaving **316,981 delivered orders**.

- **Night** means 00:00–04:00 IST.
- **Contribution margin** = 22% × (GMV − discount) + delivery fee − rider cost − packaging − night store cost (₹2,300 per store per night).
- **Experiment:** per-user comparison of all 42,000 assigned users, with confidence intervals, covariate adjustment, Holm correction and a weekly novelty check.

## Limitations

- Refunds are excluded from margin, following the cost sheet. Deducting them in full makes night margin −₹34.44.
- Night orders promise 15 minutes and day orders 10, so on-time rates do not compare delivery speed.
- The all-day margin loss from free delivery is weak evidence (p = 0.020; Holm p = 0.061, over outcomes chosen after seeing results).
- The ₹25 scenario assumes all users would behave like the control group. This is untested.
- Eight weeks cannot show long-term retention. How much demand would move if stores closed is unknown.
- Users share riders and stores, so the groups may affect each other.
- The 4-week forecast is no more accurate than repeating the last week.

## Run locally (Windows, Python 3.12)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The dashboard works from the committed `data/orders_clean.parquet`. Its GMV is before refunds (question 2 uses net GMV), and its repeat rates cover the current selection. With one experiment group selected, margin is shown before store cost.

## Reproduce the results

Download the [dataset](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) and put `orders.csv` in `data/raw/` (not committed). Then:

```powershell
.\.venv\Scripts\python.exe build.py data\raw\orders.csv
.\.venv\Scripts\python.exe supplementary.py data\raw\orders.csv
.\.venv\Scripts\python.exe report.py
.\.venv\Scripts\python.exe -m pytest -q tests
```

`REPORT.md` and `CFO_MEMO.md` are generated: edit `report.py` or `own_checks.md`, not the outputs.

## Deployment

The dashboard runs on Streamlit Community Cloud (branch `main`, file `app.py`, Python 3.12): https://zippto-night-owl-ar2pswjpjvqfappzbsmcg3q.streamlit.app/

## Project layout

| Path | Contents |
|---|---|
| `sql/` | Cleaning, the 12 questions, unit economics |
| `build.py` | Runs the SQL; writes the cleaned data |
| `supplementary.py` | Delivery times and night/day margin bridge |
| `experiment.py`, `extras.py` | Experiment; fee scenario and forecast |
| `report.py` | Generates the report and memo |
| `app.py` | Streamlit dashboard |
| `tests/` | Pipeline and dashboard tests |

## AI use

Claude (AI) wrote the code and draft text and audited it. See the AI judgment section of the [technical appendix](REPORT.md) and [my own checks](own_checks.md).
