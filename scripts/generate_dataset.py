"""
generate_dataset.py
--------------------
Generates a realistic, industry-style Telecom Customer Churn dataset
for the "Customer Churn Analysis and Business Insights" project.

Output: data/telecom_customer_churn.csv  (10,000+ records)

Author: Senior Data Analyst (Consulting Project Simulation)
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

N = 12000  # total customer records (>10,000 as required)

# ------------------------------------------------------------------
# 1. Reference lists (realistic categorical domains)
# ------------------------------------------------------------------
genders = ["Male", "Female"]

cities = [
    "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai",
    "Pune", "Kolkata", "Ahmedabad", "Jaipur", "Lucknow",
    "Bhopal", "Indore", "Surat", "Nagpur", "Patna"
]

contract_types = ["Month-to-Month", "One Year", "Two Year"]
contract_probs = [0.55, 0.27, 0.18]  # month-to-month customers churn more (realistic)

payment_methods = [
    "Electronic Check", "Mailed Check",
    "Bank Transfer (Auto)", "Credit Card (Auto)"
]
payment_probs = [0.35, 0.20, 0.22, 0.23]

internet_services = ["DSL", "Fiber Optic", "No Internet"]
internet_probs = [0.34, 0.45, 0.21]

yes_no = ["Yes", "No"]

customer_segments = ["Premium", "Standard", "Basic"]
segment_probs = [0.22, 0.48, 0.30]

# ------------------------------------------------------------------
# 2. Base fields
# ------------------------------------------------------------------
customer_id = [f"CUST{100000 + i}" for i in range(N)]
gender = np.random.choice(genders, N)
age = np.random.randint(18, 76, N)
city = np.random.choice(cities, N)
tenure = np.random.randint(0, 73, N)  # months, 0-72
contract_type = np.random.choice(contract_types, N, p=contract_probs)
payment_method = np.random.choice(payment_methods, N, p=payment_probs)
internet_service = np.random.choice(internet_services, N, p=internet_probs)
customer_segment = np.random.choice(customer_segments, N, p=segment_probs)

# Services - correlated slightly with segment (premium customers buy more add-ons)
def service_flag(base_prob, seg, boost=0.15):
    probs = np.where(seg == "Premium", np.minimum(base_prob + boost, 0.95),
             np.where(seg == "Standard", base_prob, np.maximum(base_prob - boost, 0.05)))
    return np.array([np.random.choice(yes_no, p=[p, 1 - p]) for p in probs])

tech_support = service_flag(0.35, customer_segment)
streaming_tv = service_flag(0.40, customer_segment)
online_security = service_flag(0.30, customer_segment)

# ------------------------------------------------------------------
# 3. Monthly & Total Charges (segment + service driven pricing)
# ------------------------------------------------------------------
base_price = {
    "Basic": 25, "Standard": 55, "Premium": 90
}
internet_addon = {
    "DSL": 10, "Fiber Optic": 25, "No Internet": 0
}

monthly_charges = []
for i in range(N):
    price = base_price[customer_segment[i]] + internet_addon[internet_service[i]]
    price += 8 if tech_support[i] == "Yes" else 0
    price += 10 if streaming_tv[i] == "Yes" else 0
    price += 6 if online_security[i] == "Yes" else 0
    price += np.random.normal(0, 5)  # noise
    monthly_charges.append(round(max(price, 15), 2))

monthly_charges = np.array(monthly_charges)
total_charges = np.round(monthly_charges * tenure + np.random.normal(0, 20, N), 2)
total_charges = np.maximum(total_charges, monthly_charges)  # at least one month billed

# ------------------------------------------------------------------
# 4. Churn logic (realistic, business-driven probability model)
#    Higher churn risk for: month-to-month, high monthly charges,
#    low tenure, electronic check, no tech support / online security
# ------------------------------------------------------------------
churn_score = np.full(N, 0.03)  # small base churn probability

churn_score += np.where(contract_type == "Month-to-Month", 0.20, 0)
churn_score += np.where(contract_type == "One Year", 0.04, 0)
churn_score += np.where(contract_type == "Two Year", 0.00, 0)

churn_score += np.where(tenure < 6, 0.16, np.where(tenure < 12, 0.08, 0))
churn_score += np.where(payment_method == "Electronic Check", 0.08, 0)
churn_score += np.where(tech_support == "No", 0.05, 0)
churn_score += np.where(online_security == "No", 0.04, 0)
churn_score += np.where(internet_service == "Fiber Optic", 0.05, 0)  # pricier -> more churn
churn_score += np.where(monthly_charges > 80, 0.05, 0)
churn_score += np.where(customer_segment == "Basic", 0.03, 0)

# normalize + noise
churn_prob = np.clip(churn_score + np.random.normal(0, 0.03, N), 0.02, 0.85)
churn = np.array(["Yes" if np.random.rand() < p else "No" for p in churn_prob])

# ------------------------------------------------------------------
# 5. Sign-up date (for monthly revenue trend analysis)
# ------------------------------------------------------------------
start_date = datetime(2020, 1, 1)
end_date = datetime(2024, 12, 31)
delta_days = (end_date - start_date).days
signup_date = [start_date + timedelta(days=int(np.random.randint(0, delta_days))) for _ in range(N)]

# ------------------------------------------------------------------
# 6. Assemble DataFrame
# ------------------------------------------------------------------
df = pd.DataFrame({
    "CustomerID": customer_id,
    "Gender": gender,
    "Age": age,
    "City": city,
    "SignupDate": [d.strftime("%Y-%m-%d") for d in signup_date],
    "Tenure": tenure,
    "ContractType": contract_type,
    "MonthlyCharges": monthly_charges,
    "TotalCharges": total_charges,
    "PaymentMethod": payment_method,
    "InternetService": internet_service,
    "TechSupport": tech_support,
    "StreamingTV": streaming_tv,
    "OnlineSecurity": online_security,
    "CustomerSegment": customer_segment,
    "Churn": churn
})

# ------------------------------------------------------------------
# 7. Inject realistic data-quality issues (for cleaning exercise)
# ------------------------------------------------------------------
# Missing values
for col in ["TotalCharges", "TechSupport", "OnlineSecurity", "Age"]:
    idx = np.random.choice(df.index, size=int(0.01 * N), replace=False)
    df.loc[idx, col] = np.nan

# Duplicate rows
dup_rows = df.sample(50, random_state=1)
df = pd.concat([df, dup_rows], ignore_index=True)

# Inconsistent text casing (real-world messiness)
idx_case = np.random.choice(df.index, size=200, replace=False)
df.loc[idx_case, "Gender"] = df.loc[idx_case, "Gender"].str.upper()

# Shuffle rows
df = df.sample(frac=1, random_state=7).reset_index(drop=True)

# ------------------------------------------------------------------
# 8. Save
# ------------------------------------------------------------------
output_path = "data/telecom_customer_churn.csv"
df.to_csv(output_path, index=False)

print(f"Dataset generated: {df.shape[0]} rows, {df.shape[1]} columns")
print(f"Saved to: {output_path}")
print(df.head())
