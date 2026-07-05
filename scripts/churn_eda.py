"""
churn_eda.py
------------
Data cleaning, feature engineering, EDA, and visualization for the
Customer Churn Analysis and Business Insights project.

Run: python3 churn_eda.py
Outputs: PNG charts saved to ../images/
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_style("whitegrid")
plt.rcParams["figure.dpi"] = 110

DATA_PATH = "data/telecom_customer_churn.csv"
IMG_DIR = "images/"
# ==============================================================
# 1. LOAD DATA
# ==============================================================
df = pd.read_csv(DATA_PATH)
print("Raw shape:", df.shape)

# ==============================================================
# 2. DATA CLEANING
# ==============================================================

# 2.1 Standardize text casing
df["Gender"] = df["Gender"].str.title()

# 2.2 Remove duplicate rows
before = df.shape[0]
df = df.drop_duplicates(subset="CustomerID", keep="first")
print(f"Removed {before - df.shape[0]} duplicate rows")

# 2.3 Handle missing values
# Age -> fill with median
df["Age"] = df["Age"].fillna(df["Age"].median())

# TotalCharges -> fill with MonthlyCharges * Tenure (business logic imputation)
df["TotalCharges"] = df["TotalCharges"].fillna(df["MonthlyCharges"] * df["Tenure"])

# TechSupport / OnlineSecurity -> fill with mode ("No" is realistic default)
for col in ["TechSupport", "OnlineSecurity"]:
    df[col] = df[col].fillna(df[col].mode()[0])

print("Missing values after cleaning:\n", df.isnull().sum().sum())

# 2.4 Correct data types
df["Age"] = df["Age"].astype(int)
df["SignupDate"] = pd.to_datetime(df["SignupDate"])

# ==============================================================
# 3. FEATURE ENGINEERING
# ==============================================================

# 3.1 Revenue Category
def revenue_category(x):
    if x < 40:
        return "Low"
    elif x < 80:
        return "Medium"
    else:
        return "High"

df["RevenueCategory"] = df["MonthlyCharges"].apply(revenue_category)

# 3.2 Tenure Group
def tenure_group(t):
    if t <= 12:
        return "0-1 Year"
    elif t <= 24:
        return "1-2 Years"
    elif t <= 48:
        return "2-4 Years"
    else:
        return "4+ Years"

df["TenureGroup"] = df["Tenure"].apply(tenure_group)

# 3.3 Age Group
def age_group(a):
    if a < 25:
        return "18-24"
    elif a < 35:
        return "25-34"
    elif a < 45:
        return "35-44"
    elif a < 55:
        return "45-54"
    elif a < 65:
        return "55-64"
    else:
        return "65+"

df["AgeGroup"] = df["Age"].apply(age_group)

# 3.4 Binary churn flag for numeric aggregation / correlation
df["ChurnFlag"] = df["Churn"].map({"Yes": 1, "No": 0})

# Save cleaned dataset
df.to_csv("data/telecom_customer_churn_cleaned.csv", index=False)
print("Cleaned shape:", df.shape)

# ==============================================================
# 4. EXPLORATORY DATA ANALYSIS + BUSINESS QUESTIONS
# ==============================================================

overall_churn_rate = df["ChurnFlag"].mean() * 100
revenue_lost_monthly = df.loc[df["Churn"] == "Yes", "MonthlyCharges"].sum()
revenue_lost_lifetime = df.loc[df["Churn"] == "Yes", "TotalCharges"].sum()

print(f"\nOverall churn rate: {overall_churn_rate:.2f}%")
print(f"Monthly revenue lost to churn: ₹{revenue_lost_monthly:,.2f}")
print(f"Lifetime revenue lost to churn: ₹{revenue_lost_lifetime:,.2f}")

# Q1: Segment with highest churn
seg_churn = df.groupby("CustomerSegment")["ChurnFlag"].mean().sort_values(ascending=False) * 100
print("\nChurn rate by segment:\n", seg_churn)

# Q2: Contract type retention
contract_churn = df.groupby("ContractType")["ChurnFlag"].mean().sort_values() * 100
print("\nChurn rate by contract type:\n", contract_churn)

# Q3: Cities with highest churn
city_churn = df.groupby("City")["ChurnFlag"].mean().sort_values(ascending=False) * 100
print("\nTop 5 churn cities:\n", city_churn.head())

# Q4: Services that reduce churn
service_impact = df.groupby("TechSupport")["ChurnFlag"].mean() * 100
security_impact = df.groupby("OnlineSecurity")["ChurnFlag"].mean() * 100
print("\nChurn by Tech Support:\n", service_impact)
print("\nChurn by Online Security:\n", security_impact)

# ==============================================================
# 5. VISUALIZATIONS
# ==============================================================

# 5.1 Churn Distribution
plt.figure(figsize=(6, 5))
ax = sns.countplot(data=df, x="Churn", hue="Churn", palette=["#2E86AB", "#E63946"], legend=False)
plt.title("Customer Churn Distribution", fontsize=14, fontweight="bold")
plt.xlabel("Churn")
plt.ylabel("Number of Customers")
for p in ax.patches:
    ax.annotate(f'{int(p.get_height())}', (p.get_x() + p.get_width() / 2, p.get_height()),
                ha='center', va='bottom', fontsize=10)
plt.tight_layout()
plt.savefig(IMG_DIR + "01_churn_distribution.png")
plt.close()

# 5.2 Revenue by Segment
plt.figure(figsize=(7, 5))
seg_rev = df.groupby("CustomerSegment")["TotalCharges"].sum().sort_values(ascending=False)
sns.barplot(x=seg_rev.index, y=seg_rev.values, hue=seg_rev.index, palette="viridis", legend=False)
plt.title("Total Revenue by Customer Segment", fontsize=14, fontweight="bold")
plt.ylabel("Total Revenue (₹)")
plt.xlabel("Customer Segment")
plt.tight_layout()
plt.savefig(IMG_DIR + "02_revenue_by_segment.png")
plt.close()

# 5.3 Churn by City
plt.figure(figsize=(10, 6))
city_churn_sorted = city_churn.sort_values(ascending=True)
sns.barplot(x=city_churn_sorted.values, y=city_churn_sorted.index, hue=city_churn_sorted.index,
            palette="rocket", legend=False)
plt.title("Churn Rate by City (%)", fontsize=14, fontweight="bold")
plt.xlabel("Churn Rate (%)")
plt.ylabel("City")
plt.tight_layout()
plt.savefig(IMG_DIR + "03_churn_by_city.png")
plt.close()

# 5.4 Churn by Contract Type
plt.figure(figsize=(7, 5))
sns.barplot(x=contract_churn.index, y=contract_churn.values, hue=contract_churn.index,
            palette="mako", legend=False)
plt.title("Churn Rate by Contract Type (%)", fontsize=14, fontweight="bold")
plt.ylabel("Churn Rate (%)")
plt.xlabel("Contract Type")
plt.tight_layout()
plt.savefig(IMG_DIR + "04_churn_by_contract_type.png")
plt.close()

# 5.5 Monthly Revenue Trend
monthly_trend = df.set_index("SignupDate").resample("ME")["MonthlyCharges"].sum()
plt.figure(figsize=(11, 5))
monthly_trend.plot(color="#2A9D8F", linewidth=2)
plt.title("Monthly Revenue Trend (New Signups)", fontsize=14, fontweight="bold")
plt.ylabel("Revenue (₹)")
plt.xlabel("Signup Month")
plt.tight_layout()
plt.savefig(IMG_DIR + "05_monthly_revenue_trend.png")
plt.close()

# 5.6 Customer Age Distribution
plt.figure(figsize=(8, 5))
sns.histplot(df["Age"], bins=20, kde=True, color="#457B9D")
plt.title("Customer Age Distribution", fontsize=14, fontweight="bold")
plt.xlabel("Age")
plt.ylabel("Number of Customers")
plt.tight_layout()
plt.savefig(IMG_DIR + "06_age_distribution.png")
plt.close()

# 5.7 Correlation Heatmap
plt.figure(figsize=(8, 6))
numeric_df = df[["Age", "Tenure", "MonthlyCharges", "TotalCharges", "ChurnFlag"]]
corr = numeric_df.corr()
sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f", linewidths=0.5)
plt.title("Correlation Heatmap - Numeric Features", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(IMG_DIR + "07_correlation_heatmap.png")
plt.close()

# 5.8 Revenue Loss Analysis (by segment)
plt.figure(figsize=(8, 5))
loss_by_segment = df[df["Churn"] == "Yes"].groupby("CustomerSegment")["MonthlyCharges"].sum().sort_values(ascending=False)
sns.barplot(x=loss_by_segment.index, y=loss_by_segment.values, hue=loss_by_segment.index,
            palette="flare", legend=False)
plt.title("Monthly Revenue Lost by Segment (Churned Customers)", fontsize=13, fontweight="bold")
plt.ylabel("Revenue Lost (₹)")
plt.xlabel("Customer Segment")
plt.tight_layout()
plt.savefig(IMG_DIR + "08_revenue_loss_analysis.png")
plt.close()

# Bonus: Churn by Tenure Group
plt.figure(figsize=(8, 5))
tenure_churn = df.groupby("TenureGroup")["ChurnFlag"].mean().reindex(
    ["0-1 Year", "1-2 Years", "2-4 Years", "4+ Years"]) * 100
sns.barplot(x=tenure_churn.index, y=tenure_churn.values, hue=tenure_churn.index,
            palette="crest", legend=False)
plt.title("Churn Rate by Tenure Group (%)", fontsize=14, fontweight="bold")
plt.ylabel("Churn Rate (%)")
plt.xlabel("Tenure Group")
plt.tight_layout()
plt.savefig(IMG_DIR + "09_churn_by_tenure_group.png")
plt.close()

print("\nAll charts saved to:", IMG_DIR)
print("EDA script completed successfully.")
