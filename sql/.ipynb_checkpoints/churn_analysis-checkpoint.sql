/* ==========================================================================
   PROJECT   : Customer Churn Analysis and Business Insights
   FILE      : churn_analysis.sql
   PURPOSE   : End-to-end SQL analysis of telecom customer churn
   AUTHOR    : Senior Data Analyst
   DB ENGINE : Written in ANSI SQL (PostgreSQL / MySQL 8+ / SQL Server compatible)
   ========================================================================== */

/* --------------------------------------------------------------------------
   0. TABLE CREATION & STAGING
   -------------------------------------------------------------------------- */

DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    CustomerID        VARCHAR(20) PRIMARY KEY,
    Gender            VARCHAR(10),
    Age               INT,
    City              VARCHAR(50),
    SignupDate        DATE,
    Tenure            INT,
    ContractType      VARCHAR(30),
    MonthlyCharges    DECIMAL(10,2),
    TotalCharges      DECIMAL(12,2),
    PaymentMethod     VARCHAR(30),
    InternetService   VARCHAR(20),
    TechSupport       VARCHAR(5),
    StreamingTV       VARCHAR(5),
    OnlineSecurity    VARCHAR(5),
    CustomerSegment   VARCHAR(20),
    Churn             VARCHAR(5)
);

-- Lookup table used to demonstrate JOIN capability (City -> Region mapping)
DROP TABLE IF EXISTS city_region_map;

CREATE TABLE city_region_map (
    City   VARCHAR(50) PRIMARY KEY,
    Region VARCHAR(20)
);

INSERT INTO city_region_map (City, Region) VALUES
('Mumbai','West'), ('Pune','West'), ('Ahmedabad','West'), ('Surat','West'),
('Delhi','North'), ('Jaipur','North'), ('Lucknow','North'),
('Bangalore','South'), ('Hyderabad','South'), ('Chennai','South'),
('Kolkata','East'), ('Patna','East'), ('Bhopal','Central'),
('Indore','Central'), ('Nagpur','Central');

-- Data is bulk-loaded via COPY / LOAD DATA INFILE / BI tool from
-- data/telecom_customer_churn.csv in the actual environment.
-- Example (PostgreSQL):
-- COPY customers FROM '/path/telecom_customer_churn.csv' DELIMITER ',' CSV HEADER;


/* --------------------------------------------------------------------------
   1. TOTAL CUSTOMERS
   -------------------------------------------------------------------------- */
SELECT COUNT(*) AS total_customers
FROM customers;


/* --------------------------------------------------------------------------
   2. TOTAL CHURNED CUSTOMERS
   -------------------------------------------------------------------------- */
SELECT COUNT(*) AS total_churned_customers
FROM customers
WHERE Churn = 'Yes';


/* --------------------------------------------------------------------------
   3. OVERALL CHURN RATE (%)
   -------------------------------------------------------------------------- */
SELECT
    ROUND(
        100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS churn_rate_percent
FROM customers;


/* --------------------------------------------------------------------------
   4. REVENUE LOST DUE TO CHURN
   (Monthly recurring revenue that walks out the door with churned customers)
   -------------------------------------------------------------------------- */
SELECT
    ROUND(SUM(CASE WHEN Churn = 'Yes' THEN MonthlyCharges ELSE 0 END), 2) AS monthly_revenue_lost,
    ROUND(SUM(CASE WHEN Churn = 'Yes' THEN TotalCharges ELSE 0 END), 2)   AS lifetime_revenue_lost
FROM customers;


/* --------------------------------------------------------------------------
   5. CHURN BY CONTRACT TYPE  (GROUP BY + CASE WHEN + HAVING)
   -------------------------------------------------------------------------- */
SELECT
    ContractType,
    COUNT(*)                                                   AS total_customers,
    SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END)              AS churned_customers,
    ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END)
          / COUNT(*), 2)                                        AS churn_rate_percent
FROM customers
GROUP BY ContractType
HAVING COUNT(*) > 100          -- filter out statistically insignificant groups
ORDER BY churn_rate_percent DESC;


/* --------------------------------------------------------------------------
   6. CHURN BY CITY (with Region JOIN)
   -------------------------------------------------------------------------- */
SELECT
    c.City,
    r.Region,
    COUNT(*)                                          AS total_customers,
    SUM(CASE WHEN c.Churn = 'Yes' THEN 1 ELSE 0 END)   AS churned_customers,
    ROUND(100.0 * SUM(CASE WHEN c.Churn = 'Yes' THEN 1 ELSE 0 END)
          / COUNT(*), 2)                               AS churn_rate_percent
FROM customers c
JOIN city_region_map r
    ON c.City = r.City
GROUP BY c.City, r.Region
HAVING COUNT(*) > 50
ORDER BY churn_rate_percent DESC;


/* --------------------------------------------------------------------------
   7. CHURN BY CUSTOMER SEGMENT
   -------------------------------------------------------------------------- */
SELECT
    CustomerSegment,
    COUNT(*)                                          AS total_customers,
    SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END)     AS churned_customers,
    ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END)
          / COUNT(*), 2)                               AS churn_rate_percent,
    ROUND(SUM(CASE WHEN Churn = 'Yes' THEN MonthlyCharges ELSE 0 END), 2) AS revenue_lost
FROM customers
GROUP BY CustomerSegment
ORDER BY churn_rate_percent DESC;


/* --------------------------------------------------------------------------
   8. TOP REVENUE-GENERATING CUSTOMER GROUPS (CTE + Window Function)
   Ranks segment/contract combinations by total revenue contribution
   -------------------------------------------------------------------------- */
WITH revenue_by_group AS (
    SELECT
        CustomerSegment,
        ContractType,
        COUNT(*)                       AS customer_count,
        ROUND(SUM(TotalCharges), 2)    AS total_revenue
    FROM customers
    GROUP BY CustomerSegment, ContractType
)
SELECT
    CustomerSegment,
    ContractType,
    customer_count,
    total_revenue,
    RANK() OVER (ORDER BY total_revenue DESC) AS revenue_rank
FROM revenue_by_group
ORDER BY revenue_rank;


/* --------------------------------------------------------------------------
   9. MONTHLY REVENUE TRENDS (Window Function - running total)
   -------------------------------------------------------------------------- */
WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', SignupDate)::DATE AS signup_month,
        ROUND(SUM(MonthlyCharges), 2)         AS revenue
    FROM customers
    GROUP BY DATE_TRUNC('month', SignupDate)
)
SELECT
    signup_month,
    revenue,
    ROUND(SUM(revenue) OVER (ORDER BY signup_month), 2)              AS cumulative_revenue,
    ROUND(AVG(revenue) OVER (ORDER BY signup_month
                              ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS rolling_3mo_avg
FROM monthly_revenue
ORDER BY signup_month;


/* --------------------------------------------------------------------------
   10. CUSTOMER LIFETIME VALUE RANKING WITHIN SEGMENT (Window Function)
   -------------------------------------------------------------------------- */
SELECT
    CustomerID,
    CustomerSegment,
    TotalCharges,
    DENSE_RANK() OVER (
        PARTITION BY CustomerSegment
        ORDER BY TotalCharges DESC
    ) AS ltv_rank_in_segment
FROM customers
WHERE Churn = 'No';


/* --------------------------------------------------------------------------
   11. HIGH-RISK CUSTOMERS (CASE WHEN risk scoring, no ML needed)
   Flags active customers who resemble churn profile for retention outreach
   -------------------------------------------------------------------------- */
SELECT
    CustomerID,
    ContractType,
    Tenure,
    MonthlyCharges,
    TechSupport,
    OnlineSecurity,
    CASE
        WHEN ContractType = 'Month-to-Month' AND Tenure < 6 AND TechSupport = 'No'
            THEN 'High Risk'
        WHEN ContractType = 'Month-to-Month' AND (Tenure < 12 OR OnlineSecurity = 'No')
            THEN 'Medium Risk'
        ELSE 'Low Risk'
    END AS churn_risk_level
FROM customers
WHERE Churn = 'No'
ORDER BY churn_risk_level;


/* --------------------------------------------------------------------------
   12. IMPACT OF ADD-ON SERVICES ON CHURN (Tech Support / Online Security)
   -------------------------------------------------------------------------- */
SELECT
    TechSupport,
    OnlineSecurity,
    COUNT(*)                                          AS total_customers,
    ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END)
          / COUNT(*), 2)                               AS churn_rate_percent
FROM customers
GROUP BY TechSupport, OnlineSecurity
ORDER BY churn_rate_percent DESC;


/* --------------------------------------------------------------------------
   13. PAYMENT METHOD vs CHURN
   -------------------------------------------------------------------------- */
SELECT
    PaymentMethod,
    COUNT(*)                                          AS total_customers,
    SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END)     AS churned_customers,
    ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END)
          / COUNT(*), 2)                               AS churn_rate_percent
FROM customers
GROUP BY PaymentMethod
ORDER BY churn_rate_percent DESC;

/* ========================================================================== 
   END OF FILE
   ========================================================================== */
