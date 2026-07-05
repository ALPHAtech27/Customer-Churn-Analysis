# Customer Churn Analysis and Business Insights

**An end-to-end telecom analytics project** — SQL, Python, and Power BI —
built to the standard of a real consulting engagement (Tredence / Fractal /
Mu Sigma / Tiger Analytics / EXL / Accenture Data Analyst style deliverable).

---

## Business Problem

A telecom operator is losing customers at an unsustainable rate. Leadership
needs to know: **who is churning, why, how much revenue it's costing, and
what to do about it** — backed by data, not guesswork.

## Objective

Analyze customer churn data to:
1. Quantify the churn rate and its revenue impact
2. Identify the strongest drivers of churn (contract type, tenure, services, payment method, segment, geography)
3. Deliver an executive-ready Power BI dashboard
4. Provide concrete, prioritized business recommendations

## Tech Stack

| Layer | Tools |
|---|---|
| Data generation | Python (NumPy, Pandas) |
| Data storage / querying | SQL (ANSI SQL — CTEs, Window Functions, Joins, CASE WHEN) |
| Data cleaning & EDA | Python (Pandas, NumPy) |
| Visualization | Matplotlib, Seaborn |
| Business Intelligence | Power BI (DAX, Power Query) |
| Version control | Git / GitHub |

---

## Project Structure

```
Customer-Churn-Analysis/
│
├── data/
│   ├── telecom_customer_churn.csv           # Raw generated dataset (12,050 records)
│   └── telecom_customer_churn_cleaned.csv   # Cleaned + feature-engineered dataset
│
├── sql/
│   └── churn_analysis.sql                   # Full SQL analysis (CTEs, window fns, joins)
│
├── scripts/
│   ├── generate_dataset.py                  # Synthetic dataset generator
│   ├── churn_eda.py                         # Cleaning + EDA + chart generation (script form)
│   ├── build_notebook.py                    # Builds the Jupyter notebook programmatically
│   └── build_dashboard_mockups.py           # Generates Power BI mockup PNGs
│
├── notebooks/
│   └── Customer_Churn_Analysis.ipynb        # Full analysis notebook (cleaning → EDA → insights)
│
├── images/                                  # All exported charts (PNG)
│
├── dashboard/
│   ├── Dashboard_Design.md                  # Power BI build spec (DAX, pages, visuals)
│   ├── page1_executive_summary.png          # Dashboard mockup
│   ├── page2_customer_insights.png          # Dashboard mockup
│   └── page3_revenue_insights.png           # Dashboard mockup
│
├── presentation/
│   └── Project_Report.md                    # Full written report (findings + recommendations)
│   └── Resume_Project_Description.md        # Resume-ready bullet points
│
├── README.md
└── requirements.txt
```

---

## Dataset Overview

**12,050 synthetic-but-realistic telecom customer records** (12,000 after
deduplication), engineered to mirror real-world churn drivers and data-quality
issues found in production telecom data.

| Column | Description |
|---|---|
| CustomerID | Unique customer identifier |
| Gender | Male / Female |
| Age | Customer age (18–75) |
| City | Customer's city (15 major Indian cities) |
| SignupDate | Date the customer joined |
| Tenure | Months as a customer (0–72) |
| ContractType | Month-to-Month / One Year / Two Year |
| MonthlyCharges | Monthly billing amount |
| TotalCharges | Cumulative lifetime billing |
| PaymentMethod | Electronic Check / Mailed Check / Bank Transfer / Credit Card |
| InternetService | DSL / Fiber Optic / No Internet |
| TechSupport | Yes / No |
| StreamingTV | Yes / No |
| OnlineSecurity | Yes / No |
| CustomerSegment | Premium / Standard / Basic |
| Churn | Yes / No (target variable) |

The generator (`scripts/generate_dataset.py`) injects **missing values,
duplicate rows, and inconsistent text casing** on purpose — so the project
includes a genuine data-cleaning exercise rather than starting from a
pre-cleaned file.

---

## How to Reproduce

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate the dataset
python scripts/generate_dataset.py

# 3. Run cleaning + EDA + chart generation
python scripts/churn_eda.py

# 4. (Optional) Rebuild the Jupyter notebook from source
python scripts/build_notebook.py
jupyter notebook notebooks/Customer_Churn_Analysis.ipynb

# 5. Load sql/churn_analysis.sql into PostgreSQL / MySQL / SQL Server
#    against the cleaned CSV for the SQL analysis layer

# 6. Import data/telecom_customer_churn_cleaned.csv into Power BI Desktop
#    and follow dashboard/Dashboard_Design.md to build the 3-page dashboard
```

---

## Key Findings (Headline)

- **Overall churn rate: ~31%** — above the healthy telecom benchmark of 15–20%
- **Month-to-Month customers churn ~2x more** than annual/biennial contract customers
- **Customers without Tech Support or Online Security** show significantly higher churn
- **New customers (<12 months tenure)** are the highest-risk group
- **~₹2.8L in monthly recurring revenue** is currently at risk from churned accounts
- Full findings and recommendations: see [`presentation/Project_Report.md`](presentation/Project_Report.md)

---

## Business Recommendations (Summary)

1. Migrate month-to-month customers to annual contracts via loyalty incentives
2. Bundle Tech Support & Online Security free for the first 3 months for new sign-ups
3. Launch a targeted win-back campaign for the Basic segment
4. Drive auto-pay adoption to reduce payment-friction churn
5. Focus retention resources on the highest-churn cities
6. Deploy a churn early-warning score (prototyped in `sql/churn_analysis.sql`) for proactive outreach

---

## Author

**Senior Data Analyst — Consulting Project Simulation**
Built to demonstrate SQL, Python, and Power BI proficiency in a realistic
business-analytics workflow suitable for Data Analyst / Business Analyst /
Analytics Consultant roles.
