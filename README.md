# E-Commerce Sales Analysis & Strategy

End-to-end data analysis of 5,000+ e-commerce orders for a board game publisher — identifying revenue trends, channel performance, product insights, and actionable growth strategies using **Python**, **Pandas**, and **Matplotlib**.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat&logo=pandas&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-11557c?style=flat)

## Key Findings

- **$144.8K** net revenue across 5,000 orders with **4.14/5.0** avg customer rating
- **Amazon** dominates at 37% market share, but **Shopify Direct** offers best margin opportunity
- **Q4 holiday surge** — December revenue ($19.3K) is **2.3x** February ($8.5K)
- **Party games** drive highest volume; **Strategy games** drive highest revenue per unit
- **Trivia Tornado** flagged for 7.1% return rate — needs quality/description review

## Visualizations

### Monthly Revenue Trend
![Monthly Revenue](visualizations/01_monthly_revenue.png)

### Channel Performance & Market Share
![Channel Performance](visualizations/02_channel_performance.png)

### Product Category Analysis
![Category Analysis](visualizations/03_category_analysis.png)

### Top Products by Revenue
![Top Products](visualizations/04_top_products.png)

### Seasonal Heatmap
![Seasonal Heatmap](visualizations/05_seasonal_heatmap.png)

### Promotion Effectiveness
![Promo Effectiveness](visualizations/06_promo_effectiveness.png)

### Regional Breakdown
![Regional](visualizations/07_regional_breakdown.png)

## Strategic Recommendations

1. **Channel** — Increase Shopify Direct investment (better margins, owns customer data); explore social commerce channels
2. **Seasonal** — Pre-stock inventory by October for Q4 rush; run flash sales in Jan-Feb to offset dip
3. **Product** — Expand Family category (highest satisfaction); investigate high-return products; consider premium editions of top sellers
4. **Pricing** — Bundle slow movers with top sellers in Q4; test loyalty discounts for repeat Shopify customers
5. **Regional** — Southwest is underserved — target with regional ad spend

## Project Structure

```
├── data/
│   ├── sales_data_2024.csv         # Raw dataset (5,000 orders)
│   └── sales_data_cleaned.csv      # Cleaned + enriched dataset
├── src/
│   ├── generate_data.py            # Data generation script
│   └── analysis.py                 # Full analysis pipeline
├── visualizations/                 # All generated charts
│   ├── 01_monthly_revenue.png
│   ├── 02_channel_performance.png
│   ├── 03_category_analysis.png
│   ├── 04_top_products.png
│   ├── 05_seasonal_heatmap.png
│   ├── 06_promo_effectiveness.png
│   └── 07_regional_breakdown.png
├── requirements.txt
└── README.md
```

## Getting Started

```bash
git clone https://github.com/yourusername/ecommerce-sales-analysis.git
cd ecommerce-sales-analysis
pip install -r requirements.txt

# Generate fresh data (optional)
python src/generate_data.py

# Run full analysis
python src/analysis.py
```

## Tech Stack

- **Python 3.10+**
- **Pandas** — data manipulation and aggregation
- **Matplotlib** — visualization
- **NumPy** — numerical operations

## License

MIT
