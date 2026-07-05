# Power BI Dashboard Design Specification
## Customer Churn Analysis and Business Insights

This document is the build spec a BI developer would use to construct the live
`.pbix` file. Static mockups (generated from the actual cleaned dataset) are
included in this folder as a visual reference for stakeholders before build:

- `page1_executive_summary.png`
- `page2_customer_insights.png`
- `page3_revenue_insights.png`

---

## Data Model

**Source:** `data/telecom_customer_churn_cleaned.csv` (imported via Power Query)
**Supplementary table:** `city_region_map` (City → Region) joined on `City` (Many-to-One)

Recommended Power Query transformations on load:
- Change data types (`Tenure`, `MonthlyCharges`, `TotalCharges` → decimal; `SignupDate` → date)
- Trim/clean `Gender` text casing
- Create calculated column `ChurnFlag = IF([Churn]="Yes",1,0)`

### Key DAX Measures

```DAX
Total Customers        = COUNTROWS(customers)
Churned Customers      = CALCULATE([Total Customers], customers[Churn]="Yes")
Active Customers       = [Total Customers] - [Churned Customers]
Churn Rate %           = DIVIDE([Churned Customers], [Total Customers], 0)
Monthly Revenue        = SUM(customers[MonthlyCharges])
Revenue Lost (Monthly) = CALCULATE([Monthly Revenue], customers[Churn]="Yes")
Revenue at Risk %      = DIVIDE([Revenue Lost (Monthly)], [Monthly Revenue], 0)
Lifetime Revenue Lost  = CALCULATE(SUM(customers[TotalCharges]), customers[Churn]="Yes")
Avg Tenure (Churned)   = CALCULATE(AVERAGE(customers[Tenure]), customers[Churn]="Yes")
YoY Revenue Growth %   =
    VAR CurrYear = [Monthly Revenue]
    VAR PrevYear = CALCULATE([Monthly Revenue], SAMEPERIODLASTYEAR('Date'[Date]))
    RETURN DIVIDE(CurrYear - PrevYear, PrevYear, 0)
```

---

## Page 1 — Executive Summary

**Purpose:** One-glance health check for leadership (CXO / VP level).

| Visual | Type | Fields |
|---|---|---|
| Total Customers | KPI card | `[Total Customers]` |
| Active Customers | KPI card | `[Active Customers]` |
| Churn Rate | KPI card (conditional color: red if >25%) | `[Churn Rate %]` |
| Revenue Lost | KPI card | `[Revenue Lost (Monthly)]` |
| Customer Base Split | Donut chart | Active vs Churned |
| Churn Rate by Contract Type | Horizontal bar | `ContractType` × `[Churn Rate %]` |
| Quarterly Revenue Trend | Area/line chart | `SignupDate` (Qtr) × `[Monthly Revenue]` |
| Global filters (slicers) | Slicer panel | Region, CustomerSegment, ContractType, Date range |

**Design notes:** Navy/teal/red/gold palette for brand consistency; red reserved
strictly for churn/risk to draw the eye. KPI cards pinned top, one drill-through
enabled from each chart to Page 2 or Page 3.

---

## Page 2 — Customer Insights

**Purpose:** Segmentation view for the retention/CRM team.

| Visual | Type | Fields |
|---|---|---|
| Churn by Segment | Column chart | `CustomerSegment` × `[Churn Rate %]` |
| Churn by City | Horizontal bar (Top 8) | `City` × `[Churn Rate %]`, joined to `Region` |
| Churn by Age Group | Line chart | `AgeGroup` × `[Churn Rate %]` |
| Tooltip page | Custom tooltip | Tenure Group breakdown on hover |
| Drill-through | Segment → City → Individual customer risk list | — |

**Design notes:** Enable Power BI "Q&A" natural-language query on this page
(e.g., "which segment has highest churn in Delhi") for self-serve exploration.

---

## Page 3 — Revenue Insights

**Purpose:** Finance/RevOps view of revenue exposure.

| Visual | Type | Fields |
|---|---|---|
| Monthly Revenue Trend | Area chart | `SignupDate` (Month) × `[Monthly Revenue]` |
| Revenue by Contract Type | Column chart | `ContractType` × `SUM(TotalCharges)` |
| Revenue at Risk by Segment | Donut chart | `CustomerSegment` × `[Revenue Lost (Monthly)]` (churned only) |
| Revenue at Risk % KPI | Card with target line (10%) | `[Revenue at Risk %]` |

**Design notes:** Add a "what-if" parameter slider for retention rate
improvement scenarios (e.g., "if churn drops by 5%, revenue recovered = ₹X")
using a Power BI What-If Parameter bound to a DAX measure.

---

## Interactivity & UX Standards

- Consistent color legend across all 3 pages (Active = Teal, Churned = Red, Segment colors fixed)
- Cross-filtering enabled between all visuals on a page
- Bookmark buttons for "Reset Filters" and "Executive View"
- Mobile layout configured for Page 1 (phone view) for on-the-go leadership access
- Row-level security (RLS) role recommended for Regional Managers to see only their region

## Refresh & Governance

- Scheduled refresh: Daily, 6:00 AM IST, from the cleaned data warehouse table
- Data source credentials managed via a Power BI Gateway in production
- Version history maintained in the `dashboard/` folder alongside this spec
