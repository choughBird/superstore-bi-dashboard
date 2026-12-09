# 📊 Superstore Sales & Profit Dashboard (BIDM Assignment 3)

Interactive Business Intelligence dashboard built with **Streamlit**, **Plotly** and **Pandas**, using the [Kaggle Sample Superstore](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) dataset (9,994 rows, 2014–2017).

🔗 **Live app:** https://superstore-bi-dashboard-48hrptehv7d7gkrocwwior.streamlit.app/

![Dashboard screenshot](screenshot.png)

## What it does
- **4 sidebar filters** (Year, Region, Category, Segment) with empty-state handling
- **5 KPI cards** (Sales, Profit, Margin, Orders, Avg Ship Days) with change vs the previous year
- **3 interactive Plotly charts**
  - Trend: monthly sales (bars) + profit margin % (line)
  - Comparison: sales by sub-category, coloured by margin %
  - Relationship: average discount vs profit margin, with an OLS trendline
- **Automated insights** that change with the filters
- **Drill-down table** and **CSV download** of the filtered data

## Key insights
1. **Overall:** $2,297,201 sales and $286,397 profit (**12.5%** margin) across **5,009** orders.
2. **Top profit driver:** Copiers earned the most profit (**$55,618**, 37.2% margin).
3. **Biggest loss:** Tables lost **$17,725** (-8.6% margin).

## Business recommendations
1. **Cap discounts at 30%.** Order lines discounted 30% or more are 14% of all lines but lost **$135,376** (margin about -37%), while the rest earned **$421,773** (margin about +22%). Require manager approval above 30%.
2. **Reprice or stop discounting Tables and Bookcases.** Tables lose money overall (-$17,725) and Bookcases too (-$3,473). Tables sold at 30%+ discount lost $30,698, while Tables sold with smaller discounts made $12,973. Furniture earns only a 2.5% margin versus about 17% for Office Supplies and Technology.
3. **Review the Central region first.** Its margin is only 7.9%, compared with 14.9% in West and 13.5% in East. Check its discount policy and product mix, and put more promotion behind high-margin items such as Copiers and Paper.

## OLAP operations used
| Operation | Where |
| --- | --- |
| Slice / Dice | Sidebar filters |
| Roll-up | Orders aggregated to months and sub-categories |
| Drill-down | "Drill-down: view filtered rows" table |

## Project structure
```
app.py                  Streamlit dashboard
requirements.txt        Dependencies
.streamlit/config.toml  Dark theme
.gitignore
data/Sample - Superstore.csv
```

## Run locally
```bash
python -m venv .venv
pip install -r requirements.txt
streamlit run app.py
```
