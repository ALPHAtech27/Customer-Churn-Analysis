# Project Report: Customer Churn Analysis and Business Insights

**Prepared by:** Senior Data Analyst
**Client (Simulated):** Telecom Operator — Consumer Broadband & Mobile Division
**Engagement Type:** Churn Diagnostic & Retention Strategy Analytics

---

## 1. Executive Summary

This engagement analyzed 12,000 telecom customer records to diagnose the
drivers of customer churn and quantify its financial impact. The analysis
found an overall churn rate of **30.9%**, translating to approximately
**₹2.84 lakh in monthly recurring revenue** and **₹96.8 lakh in lifetime
customer value** currently at risk. Contract structure, service add-on
adoption, and customer tenure emerged as the three strongest predictors of
churn. Six prioritized recommendations are provided in Section 6, with the
highest-leverage action being a structured migration of month-to-month
customers to annual contracts.

---

## 2. Business Context & Objective

Telecom is a subscription-driven business where customer retention directly
determines profitability — acquiring a new customer costs significantly more
than retaining an existing one. Leadership requested a churn diagnostic to
answer:

1. How many customers are we losing, and what is it costing us?
2. Which customer segments, contract types, and cities are highest-risk?
3. Which services or behaviors correlate with lower churn?
4. What should the business do about it — concretely?

---

## 3. Data & Methodology

### 3.1 Data Source
A 12,050-record telecom customer dataset was used, covering demographic
attributes (age, gender, city), account attributes (tenure, contract type,
payment method), service usage (internet type, tech support, streaming TV,
online security), billing (monthly/total charges), and the churn outcome flag.

### 3.2 Data Quality & Cleaning
The raw extract contained realistic data-quality issues typical of production
CRM/billing exports:

- **Missing values** in `Age`, `TotalCharges`, `TechSupport`, `OnlineSecurity` (~1% each)
- **50 duplicate customer records**
- **Inconsistent text casing** in the `Gender` field

Cleaning approach:
- Duplicates removed on `CustomerID` (keep first occurrence)
- `Age` imputed with median; `TotalCharges` imputed using `MonthlyCharges × Tenure` (business-logic imputation rather than blind mean-fill)
- Categorical service fields imputed with mode
- Text fields standardized to consistent casing

Post-cleaning: **12,000 clean records, zero missing values.**

### 3.3 Feature Engineering
Three new analytical dimensions were created to support segmentation:

| Feature | Logic |
|---|---|
| `RevenueCategory` | Low (<₹40) / Medium (₹40–80) / High (>₹80) monthly charges |
| `TenureGroup` | 0–1 Year / 1–2 Years / 2–4 Years / 4+ Years |
| `AgeGroup` | 18–24 / 25–34 / 35–44 / 45–54 / 55–64 / 65+ |

### 3.4 Analytical Toolchain
- **SQL** — churn rate, revenue-loss aggregation, segment/city/contract breakdowns, customer risk-scoring, and revenue ranking, using CTEs, window functions (`RANK`, `DENSE_RANK`, running totals), joins, and `CASE WHEN` logic
- **Python** — data cleaning, feature engineering, exploratory analysis, and all visualizations (Pandas, NumPy, Matplotlib, Seaborn)
- **Power BI** — three-page executive dashboard (spec in `dashboard/Dashboard_Design.md`)

---

## 4. Key Findings

### 4.1 Headline Metrics

| Metric | Value |
|---|---|
| Total customers | 12,000 |
| Churned customers | 3,704 |
| Overall churn rate | 30.9% |
| Monthly revenue lost | ₹2,84,244 |
| Lifetime revenue lost | ₹96,75,584 |
| % of monthly revenue at risk | ~29% |

### 4.2 Contract Type Is the Single Strongest Driver

| Contract Type | Churn Rate |
|---|---|
| Month-to-Month | 38.4% |
| One Year | 23.2% |
| Two Year | 18.7% |

Month-to-month customers churn at roughly **2x the rate** of two-year
contract customers — the clearest, most actionable signal in the dataset.

### 4.3 Segment Analysis

| Segment | Churn Rate |
|---|---|
| Basic | 32.5% |
| Premium | 30.7% |
| Standard | 29.9% |

The Basic segment churns the most, consistent with price-sensitive customers
having the least switching friction and the fewest bundled services.

### 4.4 Service Add-Ons Reduce Churn

| Service | Churn Rate (No) | Churn Rate (Yes) |
|---|---|---|
| Tech Support | 32.8% | 27.0% |
| Online Security | 31.7% | 28.9% |

Both services show a meaningful churn reduction when adopted — these are not
just upsell revenue, they are retention tools.

### 4.5 Tenure Risk

New customers (0–1 year tenure) churn at a materially higher rate than
tenured customers, confirming that the **first-year onboarding experience**
is the highest-leverage retention window.

### 4.6 Geographic Concentration

Churn is broadly distributed across cities (30–32% range) rather than
concentrated in one outlier market, indicating the drivers are structural
(contract/service-based) rather than regional.

---

## 5. Revenue Impact Analysis

Churned customers represent **~29% of total monthly recurring revenue**.
Segment-level revenue-loss analysis shows the Basic segment contributes the
largest share of lost monthly revenue despite having the lowest average
ticket size — a volume effect worth addressing through retention rather than
price increases.

---

## 6. Business Recommendations

| Priority | Recommendation | Expected Impact |
|---|---|---|
| 1 | Migrate month-to-month customers to annual contracts (loyalty pricing / free add-on incentive) | Largest single lever — could reduce blended churn by several points |
| 2 | Bundle Tech Support + Online Security free for first 3 months for new sign-ups | Reduces early-tenure churn, the highest-risk window |
| 3 | Targeted win-back campaign for the Basic segment | Recovers highest-volume revenue-at-risk pool |
| 4 | Incentivize migration to auto-pay (bank transfer / credit card) | Reduces friction-driven churn tied to manual payment |
| 5 | Deploy the SQL-based churn risk score to flag high-risk active customers | Enables proactive retention outreach before churn occurs |
| 6 | Standardize onboarding journey for first 90 days | Addresses the tenure-driven churn spike directly |

---

## 7. Limitations & Next Steps

- This dataset is synthetically generated to realistic industry parameters for
  demonstration purposes; production deployment would validate against actual
  CRM/billing data.
- A logical next step is building a predictive churn model (e.g., logistic
  regression or gradient boosting) on top of this feature set to move from
  descriptive to predictive analytics, feeding real-time risk scores into the
  Power BI dashboard.
- A/B testing of the proposed retention offers is recommended before full
  rollout.

---

## 8. Appendix

- Full SQL queries: `sql/churn_analysis.sql`
- Full analysis notebook: `notebooks/Customer_Churn_Analysis.ipynb`
- All charts: `images/`
- Power BI build specification: `dashboard/Dashboard_Design.md`
