"""
build_dashboard_mockups.py
---------------------------
Generates static PNG mockups of the 3 Power BI dashboard pages
(Executive Summary, Customer Insights, Revenue Insights) using the
actual analysis results, so the design can be reviewed/handed off
to a BI developer before building the live .pbix file.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

df = pd.read_csv("data/telecom_customer_churn_cleaned.csv")

NAVY = "#1D3557"
TEAL = "#2A9D8F"
RED = "#E63946"
GRAY = "#F1FAEE"
GOLD = "#E9C46A"
DARKGRAY = "#333333"

def kpi_card(ax, x, y, w, h, label, value, color):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.02",
                          linewidth=0, facecolor=color)
    ax.add_patch(box)
    ax.text(x + w/2, y + h*0.62, value, ha="center", va="center",
             fontsize=17, fontweight="bold", color="white")
    ax.text(x + w/2, y + h*0.25, label, ha="center", va="center",
             fontsize=10, color="white")

# ==================================================================
# PAGE 1: EXECUTIVE SUMMARY
# ==================================================================
total_customers = df.shape[0]
churned = df["ChurnFlag"].sum()
churn_rate = df["ChurnFlag"].mean() * 100
active = total_customers - churned
revenue_lost = df.loc[df["Churn"] == "Yes", "MonthlyCharges"].sum()

fig, ax = plt.subplots(figsize=(13, 7.5))
ax.set_xlim(0, 13)
ax.set_ylim(0, 7.5)
ax.axis("off")
ax.add_patch(mpatches.Rectangle((0, 0), 13, 7.5, facecolor="#FAFAFA", zorder=-1))
ax.text(0.3, 7.15, "Customer Churn Analysis — Executive Summary", fontsize=18,
        fontweight="bold", color=NAVY)
ax.text(0.3, 6.75, "Telecom Business | Filters: Region | Segment | Contract Type | Date",
        fontsize=10, color="gray")

kpi_card(ax, 0.3, 5.5, 2.9, 1.0, "TOTAL CUSTOMERS", f"{total_customers:,}", NAVY)
kpi_card(ax, 3.4, 5.5, 2.9, 1.0, "ACTIVE CUSTOMERS", f"{active:,}", TEAL)
kpi_card(ax, 6.5, 5.5, 2.9, 1.0, "CHURN RATE", f"{churn_rate:.1f}%", RED)
kpi_card(ax, 9.6, 5.5, 3.0, 1.0, "MONTHLY REVENUE LOST", f"₹{revenue_lost:,.0f}", GOLD)

# Donut chart - churn split
ax_donut = fig.add_axes([0.04, 0.10, 0.28, 0.45])
sizes = [active, churned]
ax_donut.pie(sizes, labels=["Active", "Churned"], colors=[TEAL, RED],
             autopct="%1.1f%%", startangle=90,
             wedgeprops=dict(width=0.4, edgecolor="white"))
ax_donut.set_title("Customer Base Split", fontsize=11, fontweight="bold", color=NAVY)

# Bar - churn by contract
ax_bar = fig.add_axes([0.37, 0.10, 0.28, 0.45])
contract_churn = (df.groupby("ContractType")["ChurnFlag"].mean() * 100).sort_values()
ax_bar.barh(contract_churn.index, contract_churn.values, color=NAVY)
ax_bar.set_title("Churn Rate by Contract Type (%)", fontsize=11, fontweight="bold", color=NAVY)
ax_bar.tick_params(labelsize=9)

# Trend line - monthly revenue
ax_trend = fig.add_axes([0.69, 0.10, 0.28, 0.45])
df["SignupDate"] = pd.to_datetime(df["SignupDate"])
trend = df.set_index("SignupDate").resample("QE")["MonthlyCharges"].sum()
ax_trend.plot(trend.index, trend.values, color=TEAL, linewidth=2)
ax_trend.fill_between(trend.index, trend.values, color=TEAL, alpha=0.15)
ax_trend.set_title("Quarterly Revenue Trend", fontsize=11, fontweight="bold", color=NAVY)
ax_trend.tick_params(labelsize=8, rotation=30)

plt.savefig("dashboard/page2_customer_insights.png", dpi=130, bbox_inches="tight")
plt.close()

# ==================================================================
# PAGE 2: CUSTOMER INSIGHTS
# ==================================================================
fig = plt.figure(figsize=(13, 7.5))
fig.patch.set_facecolor("#FAFAFA")
fig.text(0.02, 0.96, "Customer Churn Analysis — Customer Insights", fontsize=18,
         fontweight="bold", color=NAVY)
fig.text(0.02, 0.925, "Drill-through: Segment -> City -> Age Group", fontsize=10, color="gray")

ax1 = fig.add_axes([0.05, 0.12, 0.27, 0.72])
seg_churn = (df.groupby("CustomerSegment")["ChurnFlag"].mean() * 100).sort_values(ascending=False)
ax1.bar(seg_churn.index, seg_churn.values, color=[RED, GOLD, TEAL])
ax1.set_title("Churn Rate by Segment (%)", fontsize=11, fontweight="bold", color=NAVY)
ax1.tick_params(labelsize=9)

ax2 = fig.add_axes([0.38, 0.12, 0.30, 0.72])
city_churn = (df.groupby("City")["ChurnFlag"].mean() * 100).sort_values(ascending=False).head(8)
ax2.barh(city_churn.index[::-1], city_churn.values[::-1], color=NAVY)
ax2.set_title("Top 8 Cities by Churn Rate (%)", fontsize=11, fontweight="bold", color=NAVY)
ax2.tick_params(labelsize=8)

ax3 = fig.add_axes([0.73, 0.12, 0.24, 0.72])
age_order = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]
age_churn = (df.groupby("AgeGroup")["ChurnFlag"].mean() * 100).reindex(age_order)
ax3.plot(age_churn.index, age_churn.values, marker="o", color=RED, linewidth=2)
ax3.set_title("Churn Rate by Age Group (%)", fontsize=11, fontweight="bold", color=NAVY)
ax3.tick_params(labelsize=8, rotation=30)

plt.savefig("dashboard/page2_customer_insights.png", dpi=130, bbox_inches="tight")
plt.close()

# ==================================================================
# PAGE 3: REVENUE INSIGHTS
# ==================================================================
fig = plt.figure(figsize=(13, 7.5))
fig.patch.set_facecolor("#FAFAFA")
fig.text(0.02, 0.96, "Customer Churn Analysis — Revenue Insights", fontsize=18,
         fontweight="bold", color=NAVY)
fig.text(0.02, 0.925, "Revenue Trends | Revenue by Contract Type | Revenue at Risk", fontsize=10, color="gray")

ax1 = fig.add_axes([0.05, 0.12, 0.42, 0.72])
trend_m = df.set_index("SignupDate").resample("ME")["MonthlyCharges"].sum()
ax1.plot(trend_m.index, trend_m.values, color=TEAL, linewidth=1.8)
ax1.fill_between(trend_m.index, trend_m.values, color=TEAL, alpha=0.15)
ax1.set_title("Monthly Revenue Trend (New Signups)", fontsize=11, fontweight="bold", color=NAVY)
ax1.tick_params(labelsize=8, rotation=30)

ax2 = fig.add_axes([0.52, 0.12, 0.20, 0.72])
rev_contract = df.groupby("ContractType")["TotalCharges"].sum().sort_values(ascending=False)
ax2.bar(rev_contract.index, rev_contract.values, color=[NAVY, TEAL, GOLD])
ax2.set_title("Revenue by\nContract Type", fontsize=11, fontweight="bold", color=NAVY)
ax2.tick_params(labelsize=8, rotation=20)

ax3 = fig.add_axes([0.77, 0.12, 0.20, 0.72])
risk = df[df["Churn"] == "Yes"].groupby("CustomerSegment")["MonthlyCharges"].sum().sort_values(ascending=False)
ax3.pie(risk.values, labels=risk.index, colors=[RED, GOLD, TEAL], autopct="%1.0f%%",
        wedgeprops=dict(width=0.4, edgecolor="white"))
ax3.set_title("Revenue at Risk\nby Segment", fontsize=11, fontweight="bold", color=NAVY)

plt.savefig("dashboard/page3_revenue_insights.png", dpi=130, bbox_inches="tight")
plt.close()

print("Dashboard mockups saved to dashboard/")
