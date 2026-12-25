# Zippto Night Owl — Profitability & Strategic Review

Night delivery, 28 September to 22 November 2026 (8 weeks), 4 cities. All amounts in ₹.

**Live dashboard:** https://zippto-night-owl-ar2pswjpjvqfappzbsmcg3q.streamlit.app/

## 1. Executive Summary

**Night delivery loses money as run today. End free night delivery, but do not expect that alone to fix it.**

| Night contribution per order | Day contribution per order | Night loss, 8 weeks | Night-order lift from free delivery |
|---|---|---|---|
| **−₹21.52** | **₹97.17** | **₹631,513** | **+14.85%** |

- Each night order carries ₹58 of rider cost and, on average, ₹70.23 of store cost.
- A store needs about 47 orders a night to break even at the current fee mix. It gets 33.
- Free delivery increased night orders but cut night margin before store cost by 31.0% per assigned user. The order lift fell from +31.9% in weeks 1–2 to +9.4% in weeks 3–8.
- Even if every user paid the ₹25 fee, a scenario estimate shows the four cities still losing ₹368,266 over 8 weeks.

**Decision requested:** end free night delivery; keep Bengaluru nights at ₹25 under review; **as an untested proposal**, run a 4-week test with fewer night stores in Mumbai, Gurugram and Hyderabad, and pause any of those cities that still loses money.

## 2. CFO Decision Memo

**Problem.** Zippto launched midnight-to-4 AM delivery and waived the night fee for a random half of users. Finance believes nights burn cash; Growth believes they build a habit.

**Financial findings.** Nights are 16.89% of orders and lose money. Night orders are smaller (₹475.08 against ₹575.30), cost more to deliver and must pay for the night store.

**Cities.** All four lose money per night order. Hyderabad is worst (−₹52.14), then Gurugram (−₹50.65), Mumbai (−₹9.41) and Bengaluru (−₹1.77).

**Experiment.** Free delivery raised night orders per assigned user by 14.85% (95% CI 10.0% to 19.7%). It showed no clear effect on how many users tried night ordering. Total contribution per user before store cost was ₹7.47 lower, but that result is weak after correcting for multiple tests.

**Recommended actions**
1. End free night delivery and charge ₹25.
2. Keep Bengaluru nights, and confirm with actual results that they turn profitable.
3. *Untested proposal:* in Mumbai, Gurugram and Hyderabad, test fewer night stores for 4 weeks.
4. Pause a city if its nights still lose money per store-night at the end of the test.

**Risks.** The ₹25 outcome is modelled, not observed. Users who lose a free offer may behave worse than users who never had it. Closing stores may lose orders and lengthen deliveries.

**Reconsider if** observed night contribution at ₹25 differs materially from the scenario, or a longer randomised test shows free delivery raising total contribution per user.

## 3. The 12 Business Questions

Basis: cleaned, delivered orders. Night is 00:00–04:00 IST; day is all other hours. “Since launch” starts 28 September 2026, 00:00 IST. GMV is order value before refunds.

| # | Question | Answer | Method |
|---|---|---|---|
| 1 | Delivered orders, all 16 weeks | **316,981 orders** | Count after cleaning |
| 2 | Net GMV by city since launch | 1. Bengaluru ₹32,123,771.74; 2. Mumbai ₹29,164,027.49; 3. Gurugram ₹17,017,372.66; 4. Hyderabad ₹16,815,852.52 | GMV minus refunds |
| 3 | Night share of orders | **16.89%** | Night ÷ all orders since launch |
| 4 | Average order value | Night ₹475.08; day ₹575.30 | Mean GMV per order |
| 5 | On-time | Night 80.31%; day 66.58% | Delivered within the promised minutes |
| 6 | Contribution margin per order | Night −₹21.52; day ₹97.17 | Section 4; includes all store-nights |
| 7 | Worst city per night order | **Hyderabad, −₹52.14** | City night contribution ÷ city night orders |
| 8 | Night repeat rate | **85.72%** | Night customers with 2 or more night orders |
| 9 | Refund rate | Night 2.719%; day 1.810% | Refunded GMV ÷ GMV, dated to the original order |
| 10 | Duplicate rows removed | **3,702 rows** | Extra rows per order ID |
| 11 | Raw rows stamped in UTC | **102,224 rows** | Timestamps ending in “Z” |
| 12 | Night orders per assigned user | Free 0.7467; control 0.6501; lift 14.85% | All assigned users, including those with no orders |

**Why night on-time is higher although night delivery is slower.** Night orders are promised in 15 minutes and day orders in 10. Actual delivery averages 12.51 minutes at night and 9.12 by day. Night is 3.39 minutes slower but has 5 more minutes to meet its promise. The on-time figures do not show faster service.

## 4. Unit Economics

Contribution = 22% × (GMV − discount) + delivery fee − rider cost − packaging − night store cost.

The night store cost is ₹2,300 per night-enabled store per night: 16 stores × 56 nights = 896 store-nights, or ₹2,060,800, spread over 29,343 night orders. No store-night was empty.

| Average per order since launch | Night | Day |
|---|---|---|
| Net revenue | ₹113.71 | ₹138.99 |
| Rider cost | ₹58.00 | ₹34.81 |
| Packaging | ₹7.00 | ₹7.00 |
| Store cost | ₹70.23 | ₹0.00 |
| **Contribution margin** | **−₹21.52** | **₹97.17** |

**Bridge from day to night** (`supplementary.py`): ₹97.17 day margin, less ₹25.28 lower net revenue, ₹23.19 higher rider cost and ₹70.23 store cost, gives −₹21.52. Packaging is the same. The rounded parts add to ₹118.70 against a ₹118.69 gap. Store cost per night order is ₹2,060,800 ÷ 29,343.

The store charge is the largest part of the gap, followed by lower net revenue and higher rider cost. Before store cost, a night order contributes ₹48.71. That is positive, but too little to cover the store at current volume.

By hour band, night margin is −₹21.49 (00–02) and −₹21.60 (02–04). Day bands range from ₹90.02 to ₹98.88.

| Margin per order by city | 00–02 | 02–04 | 06–12 | 12–17 | 17–22 | 22–24 |
|---|---|---|---|---|---|---|
| Bengaluru | −₹1.9 | −₹1.3 | ₹97.7 | ₹99.5 | ₹97.0 | ₹88.9 |
| Mumbai | −₹9.3 | −₹9.7 | ₹97.6 | ₹98.4 | ₹97.7 | ₹90.4 |
| Gurugram | −₹51.0 | −₹49.8 | ₹98.1 | ₹99.3 | ₹98.0 | ₹90.3 |
| Hyderabad | −₹52.5 | −₹51.3 | ₹96.9 | ₹98.1 | ₹98.0 | ₹91.4 |

## 5. Experiment Evaluation

**Design.** 21,098 users received free night delivery; 20,902 control users paid ₹25. Results are per assigned user over 8 weeks. The group split (p = 0.339) and city mix (p = 0.492) are consistent with random assignment, and pre-launch orders and spend match. Signup tenure differs by about 3 days (p = 0.009); adjusting for tenure and pre-launch orders barely changes the results.

| Outcome per assigned user | Free | Control | Relative change (95% CI) | p | Holm p |
|---|---|---|---|---|---|
| Ordered at night at least once | 21.53% | 21.18% | +1.7% (−2.1% to +5.4%) | 0.377 | 0.550 |
| Night orders | 0.7467 | 0.6501 | +14.85% (+10.0% to +19.7%) | <0.001 | <0.001 |
| Day orders | 3.4539 | 3.4213 | +1.0% (−0.8% to +2.7%) | 0.275 | 0.550 |
| Night contribution before store cost | ₹27.82 | ₹40.30 | −31.0% (−34.4% to −27.6%) | <0.001 | <0.001 |
| All-day contribution before store cost | ₹364.37 | ₹371.84 | −2.0% (−3.7% to −0.3%) | 0.020 | 0.061 |

- **Conversion** differs by +0.35 percentage points (95% CI −0.43 to +1.14 points). A small gain or loss cannot be ruled out.
- **Order value** per night order was ₹475.54 free and ₹474.54 control (p = 0.708).
- **Margin per night order** before store cost was ₹37.26 free and ₹61.99 control. This and order value compare only people who ordered, which the offer can influence, so read them as description.
- **Holm p** adjusts for testing five outcomes. The five were chosen after seeing results. The night margin loss holds up; the all-day loss does not pass a 0.05 threshold.

### The lift declined

| Week | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Lift | +36.6% | +27.2% | +12.0% | +14.4% | +10.2% | +12.5% | +7.5% | 0.0% |

Week 8's interval is −7.5% to +7.4%, so it cannot show that the effect is gone. Pooled lift is +31.9% in weeks 1–2, +9.4% (95% CI +4.5% to +14.2%) in weeks 3–8 and +3.7% (95% CI −2.4% to +9.7%) in weeks 7–8. The decline across 8 weeks is clear (p < 0.001); within weeks 3–8 it is borderline (p = 0.050).

**Habit is not proven.** Night customers did return: 85.72% ordered at night at least twice. That alone does not show that free delivery, or night service, created a habit. Of users ordering at night in weeks 1–2, 53% (free) and 54% (control) did so again in weeks 7–8. These are descriptive comparisons, and eight weeks cannot measure long-term retention.

**Other limits.** Both groups share riders and stores, which may let one affect the other. Store cost is excluded from the comparison because both groups use the same stores. Refunds are not included in the experiment margins.

## 6. City-Level Recommendations

Actual results: every city loses money per night order (table below). Net GMV rankings in Question 2 cover all hours and say nothing about night profitability.

**Scenario, not observed:** every user behaves like the ₹25 control group.

| City | Orders per store-night (break-even) | Profit per store-night (95% CI) | 8-week total | Demand 2 stores must keep |
|---|---|---|---|---|
| Bengaluru | 42.4 (37.2) | ₹324 (₹241 to ₹410) | ₹72,585 | 44% |
| Mumbai | 36.5 (37.1) | −₹41 (−₹136 to ₹55) | −₹9,080 | 51% |
| Gurugram | 21.4 (37.7) | −₹993 (−₹1,056 to −₹928) | −₹222,490 | 88% |
| Hyderabad | 21.6 (36.3) | −₹934 (−₹1,009 to −₹858) | −₹209,280 | 84% |

The intervals reflect night-to-night variation only, not uncertainty about how users would respond.

| City | Actual margin per night order | Recommendation (store tests are untested proposals) |
|---|---|---|
| Bengaluru | −₹1.77 | Keep at ₹25 and review after 4 weeks; only city with a modelled profit |
| Mumbai | −₹9.41 | Test fewer stores; scenario point estimate is a loss, not clearly different from break-even |
| Gurugram | −₹50.65 | Test fewer stores; pause if still loss-making |
| Hyderabad | −₹52.14 | Worst city; test fewer stores, first in line for a pause |

**Store consolidation is an untested proposal.** The two-store figures are arithmetic. They assume capacity and rider cost are unchanged. No store has been closed, so how much demand would move is unknown. Today only 1 of 16 night stores is profitable.

## 7. Methodology and Data Quality

| Issue found | Rows | Treatment |
|---|---|---|
| Duplicate order IDs | 3,702 extra rows (1,133 fully identical) | Kept one; duplicates agree once city and time are standardised |
| Inconsistent city spellings | 102,359 | Mapped to four cities; all match the store's city |
| UTC timestamps | 102,224 | Converted to IST (+5 h 30 min) before assigning night or day |
| Refunds as negative rows | 10,128 raw; 10,005 unique | Linked to the original order and dated to it; all matched |
| Test orders | 917 | Removed |
| Cancelled orders | 8,793 | Excluded |

340,249 raw rows became 336,547 after de-duplication and 316,981 delivered orders. The row counts for test, cancelled and UTC records are raw counts and overlap with duplicates.

Cleaning and the 12 answers are written in SQL (DuckDB). The experiment and scenario are in Python. Automated tests recheck the answers, margins and dashboard figures. A Streamlit dashboard shows orders, GMV, average order value, margin, repeat rate and on-time by city, hour band, week and experiment group, with drill-down. When one experiment group is selected, it shows margin before store cost.

**Additional analysis.** Night customers averaged 3.45 day orders before launch and 3.44 after; others 3.40 and 3.44. These groups chose their own behaviour. A four-week forecast of night orders was no more accurate than repeating the last week (error 3.9% against 3.7%), so it should not drive decisions.

**Use of AI.** Claude (AI) wrote the code and draft text and audited it. Errors it made and corrected include a dashboard filter that silently reset another, a claim that the lift had faded to zero based on one noisy week, and a refund link that first matched nothing. The author ran the pipeline, tests and dashboard checks on Windows, on the version before the final corrections, but did not independently recalculate the figures by hand; the AI's audit is not a third-party review.

## 8. Risks, Limitations and Sensitivity

**Refunds.** The cost sheet's revenue formula has no refund term, so the headline margin excludes them. Including them makes results worse.

| Treatment of refunds | Night | Day | Bengaluru | Mumbai | Gurugram | Hyderabad |
|---|---|---|---|---|---|---|
| Excluded (headline) | −₹21.52 | ₹97.17 | −₹1.77 | −₹9.41 | −₹50.65 | −₹52.14 |
| Goods margin lost | −₹24.36 | ₹94.88 | −₹4.69 | −₹12.34 | −₹53.49 | −₹54.67 |
| Full refund lost | −₹34.44 | ₹86.76 | −₹15.06 | −₹22.73 | −₹63.53 | −₹63.64 |

City columns are night orders. Hyderabad stays worst, though only just ahead of Gurugram when full refunds are deducted.

**What could change the decision**
- **Customer value beyond 8 weeks** is unmeasured. Night service could matter for retention in ways this data cannot show.
- **Reaction to the fee.** Withdrawing an offer may reduce orders below the control group's level.
- **Store savings.** The case for pausing or consolidating assumes ₹2,300 per store-night is fully avoidable.
- **Service.** Night delivery already averages 12.51 minutes against a 15-minute promise. Fewer stores mean longer distances and could break it.
- **Day business.** The effect of closing night service on daytime orders has not been tested.

## 9. Final Recommendation

**Do not continue free late-night delivery.** Treat keeping night delivery itself as a city-by-city decision.

| When | Action | Measure |
|---|---|---|
| Now | End the free offer; charge ₹25 | Night orders, contribution per order, day orders |
| Before the test | Choose stores to close using order volume and delivery distance; record a baseline | Orders per store-night, delivery minutes |
| Weeks 1–4 | *Untested proposal:* run fewer night stores in Mumbai, Gurugram, Hyderabad | Demand retained, contribution per store-night, on-time |
| Week 4 | Pause a city whose nights still lose money per store-night; continue Bengaluru only if its actual result is profitable | Actual results, not the scenario |

The store test is not randomised: compare each city with its own baseline and with Bengaluru, and treat differences with caution. Bringing free delivery back would need a longer randomised test showing higher total contribution per user.
