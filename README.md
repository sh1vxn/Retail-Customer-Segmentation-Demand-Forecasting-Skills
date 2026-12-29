# 🛍️ Retail Customer Segmentation & Demand Forecasting

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/KMeans-scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![Prophet](https://img.shields.io/badge/Forecasting-Prophet-0b5fff)
![Plotly](https://img.shields.io/badge/Dashboard-Plotly-3F4F75?logo=plotly&logoColor=white)

> **In one sentence:** this project takes raw transactions from an online retailer and answers two business questions: **"Who are our customers, and which ones matter most?"** (RFM + K-Means segmentation) and **"How much will we sell in the coming weeks?"** (Prophet forecast).

![Dashboard](docs/images/dashboard.png)

👉 **Interactive version:** download [`dashboard.html`](dashboard.html) and open it in a browser, or [preview it online](https://htmlpreview.github.io/?https://github.com/sh1vxn/Retail-Customer-Segmentation-Demand-Forecasting-Skills/blob/main/dashboard.html). It has hover tooltips and a forecast zoom selector.

---

## 📌 Contents
1. [Business questions](#-business-questions)
2. [Key findings](#-key-findings)
3. [Customer segments](#-customer-segments-rfm--k-means)
4. [Demand forecast](#-demand-forecast-prophet)
5. [How the pipeline works](#-how-the-pipeline-works)
6. [Run it yourself](#-run-it-yourself)
7. [Repository contents](#-repository-contents)
8. [Known issues & next steps](#-known-issues--next-steps)

---

## 🎯 Business questions

| Question | Technique | Output |
|---|---|---|
| Which customers are most valuable, and which are slipping away? | **RFM** features + **K-Means** (k = 4) | 4 customer segments |
| How much will we sell next? | **Prophet** time-series model on weekly sales | 8-week forecast with confidence interval |
| What sells, where, and when? | Exploratory analysis | Top products, countries, weekday and monthly patterns |

---

## 🔎 Key findings

All numbers come from the notebook's own output (cleaned sample: **79,296 transaction lines**, 1,923 customers).

| KPI | Value |
|---|---|
| Total sales | **$1,470,990** |
| Unique customers | **1,923** |
| Invoices | **3,992** |
| Best-selling product | *Regency Cakestand 3 Tier* (~$38k) |
| Top market | **United Kingdom**, about 80% of revenue; Germany, Eire, Netherlands and France follow far behind |
| Busiest weekday | **Thursday** (Sunday is lowest and **no sales are recorded on Saturday**) |
| Monthly trend | Sales fall each month from Dec 2010 to Mar 2011 (March is a partial month) |

<details>
<summary>📈 See the exploratory charts</summary>

| | |
|---|---|
| ![Top products](docs/images/top_products.png) | ![Top countries](docs/images/top_countries.png) |
| ![Top customers](docs/images/top_customers.png) | ![Monthly sales](docs/images/monthly_sales.png) |
| ![Weekday](docs/images/sales_by_day.png) | ![RFM distributions](docs/images/rfm_distributions.png) |

</details>

---

## 👥 Customer segments (RFM + K-Means)

**RFM** describes each customer with three numbers: **R**ecency (days since last purchase), **F**requency (number of invoices) and **M**onetary value (total spend). They are standardised and grouped with **K-Means (k = 4, chosen with the elbow method)**.

| Segment | Customers | Avg. days since last buy | Avg. invoices | Avg. spend | Share of revenue | Suggested action |
|---|---:|---:|---:|---:|---:|---|
| 👑 **Champions / VIP** | 15 | 14 | 21.4 | $14,345 | 15% | Personal account management, early access |
| 💙 **Loyal high-value** | 194 | 17 | 5.9 | $2,365 | 31% | Loyalty rewards, upsell |
| 🌱 **Recent / occasional** | 1,118 | 27 | 1.6 | $512 | 39% | Nurture to a second and third purchase |
| ⚠️ **Lost / at-risk** | 596 | 89 | 1.2 | $378 | 15% | Win-back campaign |

**Insight:** 15 customers (under 1% of the base) generate about as much revenue as the 596 lost customers combined, so keeping the top accounts happy matters a lot.

> The segment names above are assigned from each cluster's profile. The notebook's own label mapping differs and looks wrong; see [Known issues](#-known-issues--next-steps).

![Elbow](docs/images/elbow.png)

---

## 📉 Demand forecast (Prophet)

Sales are aggregated **per week** (15 weeks of history) and fed to Prophet, which predicts the next **8 weeks** with a confidence band.

| Accuracy metric | Value |
|---|---:|
| MAE | $19,686 |
| RMSE | $21,002 |
| MAPE | 20.74% |

**What the forecast says:** weekly sales trend downward, from about **$112k** in the first week to about **$71k** by early May 2011.

> ⚠️ Read the accuracy numbers with care. They are measured on weeks the model has already seen, and with only 15 weeks of history they are optimistic. Treat the forecast as a baseline, not a reliable prediction. Details are in [Known issues](#-known-issues--next-steps).

![Forecast components](docs/images/forecast_components.png)

---

## ⚙️ How the pipeline works

```mermaid
flowchart LR
    A[OnlineRetail.csv<br/>Kaggle] --> B[Clean<br/>drop missing IDs, duplicates,<br/>returns, outliers]
    B --> C[Cleaned_OnlineRetail.csv]
    C --> D[EDA<br/>products, countries, time]
    C --> E[RFM features]
    E --> F[StandardScaler + K-Means k=4]
    F --> G[Customer_Segments.csv]
    C --> H[Weekly sales]
    H --> I[Prophet]
    I --> J[Sales_Forecast.csv]
    G --> K[Dashboard]
    J --> K
    D --> K
```

**Cleaning steps:** rows without a `CustomerID` are removed (about a third of the data), duplicates are dropped, only positive quantities are kept, `TotalSale = Quantity x UnitPrice` is created, dates are parsed, and the top 1% of quantity and price values are trimmed.

---

## 🚀 Run it yourself

The raw dataset is **not included** because of its size. Download **Online Retail** from Kaggle and save it as `OnlineRetail.csv`.

```bash
git clone https://github.com/sh1vxn/Retail-Customer-Segmentation-Demand-Forecasting-Skills.git
cd Retail-Customer-Segmentation-Demand-Forecasting-Skills
pip install -r requirements.txt
jupyter notebook "Retail Customer Segmentation & Demand Forecasting Skills.ipynb"
```

The notebook was written in **Google Colab**, so change the `/content/...` paths at the top to your local file locations. Running it writes `Cleaned_OnlineRetail.csv`, `Customer_Segments.csv`, `Monthly_Sales.csv`, `Top_Products.csv`, `Top_Countries.csv` and `Sales_Forecast.csv`.

**Rebuild the dashboard** (uses the values from the notebook output, no raw data needed):

```bash
python scripts/build_dashboard.py     # writes docs/images/dashboard.png and dashboard.html
```

---

## 📂 Repository contents

```text
├── Retail Customer Segmentation & Demand Forecasting Skills.ipynb   # full analysis
├── dashboard.html            # interactive Plotly dashboard
├── docs/
│   ├── images/               # charts extracted from the notebook + dashboard.png
│   └── forecast_data.json    # forecast values used by the dashboard
├── scripts/build_dashboard.py
├── requirements.txt
└── README.md
```

---

## 🧭 Known issues & next steps

I checked the notebook while writing this README. These are the points to fix before relying on the results:

| # | Issue | Why it matters | Fix |
|---|---|---|---|
| 1 | **Segment labels are mismatched.** The notebook calls cluster 3 (recent, frequent, $2.4k spend) "Lost Customers" and cluster 1 (89 days inactive) "Regular Buyers". | Marketing would target the wrong people. | Remap the labels from the cluster profile table (done in this README and dashboard). |
| 2 | **The forecast accuracy is in-sample.** The model is fitted on all weeks, then scored on the last 8 of those same weeks. | MAPE 20.7% is too optimistic. | Fit on `train` only, forecast the held-out weeks, and use Prophet cross-validation. |
| 3 | **Very little history (15 weeks).** | Prophet cannot learn yearly or monthly seasonality from 4 months. | Use the full 2010-2011 dataset (the sample is about 125k of ~540k rows). |
| 4 | **The final model is plain Prophet.** The tuned model (yearly + monthly seasonality) is overwritten by `Prophet()` with defaults. | The forecast is just a straight downward line. The 12-month plot even goes below zero. | Keep one model definition and clip forecasts at 0. |
| 5 | **Trimming the top 1% of quantity and price** removes real bulk buyers. | VIP spend is probably understated. | Analyse wholesale buyers separately. |
| 6 | Hard-coded Colab paths, `freq='M'` deprecation warning, and `palette` without `hue` warnings. | The notebook is not portable. | Use relative paths, `'ME'`, and `hue=`. |

**Next steps:** fix the label mapping, add a proper hold-out evaluation, test other models (ARIMA, XGBoost with lag features), add churn or CLV prediction per segment, and deploy the dashboard with Streamlit.
