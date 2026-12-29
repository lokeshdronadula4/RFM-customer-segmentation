# RFM-customer-segmentation
Customer Segmentation using RFM Analysis — Python, Pandas
# 🛒 Customer Segmentation Using RFM Analysis

A complete end-to-end data science project that segments customers based on their purchasing behavior using the **RFM (Recency, Frequency, Monetary)** framework.

---

## 📌 Project Overview

| Metric | Description |
|--------|-------------|
| **Recency (R)** | How recently a customer made a purchase |
| **Frequency (F)** | How often they made purchases |
| **Monetary (M)** | How much money they spent in total |

Each customer is scored 1–4 on each metric, combined into an RFM score, and then grouped into meaningful **customer segments** with tailored marketing strategies.

---

## 📁 Project Structure

```
rfm_customer_segmentation/
│
├── data/
│   └── online_retail.csv          # Raw dataset (UCI Online Retail)
│
├── src/
│   ├── data_loader.py             # Download & load dataset
│   ├── rfm_analysis.py            # Core RFM computation logic
│   ├── segmentation.py            # Segment labeling & marketing strategies
│   └── visualizations.py         # Charts and plots
│
├── notebooks/
│   └── rfm_analysis.ipynb         # Full Jupyter notebook walkthrough
│
├── outputs/
│   └── rfm_segments.csv           # Final segmented customer data
│
├── visuals/
│   └── *.png                      # Generated charts
│
├── main.py                        # Run full pipeline end-to-end
├── requirements.txt               # Python dependencies
└── README.md                      # You are here
```

---

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/rfm_customer_segmentation.git
cd rfm_customer_segmentation
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Full Pipeline
```bash
python main.py
```

### 4. (Optional) Open the Notebook
```bash
jupyter notebook notebooks/rfm_analysis.ipynb
```

---

## 📊 Dataset

**Source:** [UCI Machine Learning Repository – Online Retail Dataset](https://archive.ics.uci.edu/ml/datasets/online+retail)

- Transactions from a UK-based online retailer (2010–2011)
- ~541,000 rows | 8 columns
- Includes: InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID, Country

---

## 🏷️ Customer Segments & Marketing Strategies

| Segment | Description | Marketing Strategy |
|---------|-------------|-------------------|
| 🏆 Champions | Bought recently, buy often, spend the most | Reward them. Ask for reviews. Early access to new products. |
| 💛 Loyal Customers | Buy regularly, good spenders | Offer loyalty programs. Upsell higher-value products. |
| 🌟 Potential Loyalists | Recent customers with average frequency | Offer membership or loyalty programs to convert them. |
| 🆕 New Customers | Bought recently but not often | Provide onboarding support and welcome discounts. |
| ⚠️ At Risk | Were good customers but haven't bought recently | Send personalized win-back emails. Offer discounts. |
| 😴 Hibernating | Low recency, frequency, and monetary value | Offer a big discount. Run re-engagement campaigns. |
| 🔥 About to Sleep | Below-average recency, frequency, monetary | Share helpful resources. Recommend popular products. |

---

## 📈 Sample Output Visuals

- RFM Score Distribution
- Customer Segment Distribution (pie chart)
- Monetary Value by Segment (box plot)
- Recency vs Frequency scatter plot

---

## 🛠️ Tools & Libraries

- **Python 3.8+**
- **Pandas** – data manipulation
- **NumPy** – numerical operations
- **Matplotlib / Seaborn** – visualizations
- **Plotly** – interactive charts
- **Jupyter Notebook** – exploratory analysis

---

## 📤 How to Upload to GitHub (Step-by-Step)

See the [GitHub Upload Guide](#-how-to-upload-to-github) section below in this README, or follow these steps:

1. Create a new repository on [github.com](https://github.com/new)
2. Initialize git locally: `git init`
3. Add files: `git add .`
4. Commit: `git commit -m "Initial commit: RFM Customer Segmentation"`
5. Link remote: `git remote add origin https://github.com/YOUR_USERNAME/rfm_customer_segmentation.git`
6. Push: `git push -u origin main`

---

## 📚 References

- [RFM Analysis Explained](https://en.wikipedia.org/wiki/RFM_(market_research))
- [UCI Online Retail Dataset](https://archive.ics.uci.edu/ml/datasets/online+retail)

---

## 🧑‍💻 Author

Made with ❤️ for learning Customer Analytics & Feature Engineering.
