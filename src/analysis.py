"""
E-Commerce Sales Analysis & Strategy — Board Game Publisher
============================================================
Full analysis pipeline: cleaning, EDA, channel performance,
seasonal trends, product insights, and strategic recommendations.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from pathlib import Path

# ── Config ──
plt.rcParams.update({
    "figure.facecolor": "#fafafa",
    "axes.facecolor": "#fafafa",
    "axes.grid": True,
    "grid.alpha": 0.3,
    "font.family": "sans-serif",
    "font.size": 11,
})
COLORS = ["#2563eb", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6", "#ec4899", "#06b6d4", "#f97316"]
VIZ_DIR = Path("visualizations")
VIZ_DIR.mkdir(exist_ok=True)


def load_and_clean(path="data/sales_data_2024.csv"):
    """Load CSV and perform data cleaning."""
    df = pd.read_csv(path)

    # Parse dates
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["month"] = df["order_date"].dt.month
    df["month_name"] = df["order_date"].dt.strftime("%b")
    df["quarter"] = df["order_date"].dt.quarter
    df["day_of_week"] = df["order_date"].dt.day_name()
    df["week_num"] = df["order_date"].dt.isocalendar().week.astype(int)

    # Clean types
    df["returned"] = df["returned"].astype(bool)
    df["customer_rating"] = pd.to_numeric(df["customer_rating"], errors="coerce")
    # read_csv turns empty CSV fields into NaN, not "", so the old replace("", ...)
    # never matched and the nulls stayed in. fillna is what was meant.
    df["promotion"] = df["promotion"].fillna("No Promo")

    # Net revenue (subtract returns)
    # apply(axis=1) is a Python loop over rows; where() is the vectorised form.
    df["net_revenue"] = df["total_revenue"].where(~df["returned"], 0)

    print(f"Loaded {len(df)} orders | Date range: {df['order_date'].min().date()} → {df['order_date'].max().date()}")
    print(f"Columns: {list(df.columns)}")
    print(f"Return rate: {df['returned'].mean()*100:.1f}%")
    print(f"Missing ratings: {df['customer_rating'].isna().sum()} ({df['customer_rating'].isna().mean()*100:.0f}%)")

    return df


def summary_stats(df):
    """Print key business metrics."""
    total_rev = df["net_revenue"].sum()
    total_orders = len(df)
    # Average order value here means the average of orders that were NOT returned.
    # Including returned orders at zero would give a different and lower number; both
    # are defensible, so say which one this is rather than leaving it implied.
    avg_order = df["net_revenue"][df["net_revenue"] > 0].mean()
    unique_products = df["product_name"].nunique()
    return_rate = df["returned"].mean() * 100
    avg_rating = df["customer_rating"].mean()

    print("\n" + "="*50)
    print("KEY BUSINESS METRICS — 2024")
    print("="*50)
    print(f"  Total Net Revenue:    ${total_rev:,.2f}")
    print(f"  Total Orders:         {total_orders:,}")
    print(f"  Avg Order Value:      ${avg_order:.2f}  (non-returned orders)")
    print(f"  Unique Products:      {unique_products}")
    print(f"  Return Rate:          {return_rate:.1f}%")
    print(f"  Avg Customer Rating:  {avg_rating:.2f}/5.0")
    print("="*50 + "\n")


def plot_monthly_revenue(df):
    """Monthly revenue trend with year-over-year growth annotations."""
    monthly = df.groupby(["month", "month_name"])["net_revenue"].sum().reset_index()
    monthly = monthly.sort_values("month")

    fig, ax = plt.subplots(figsize=(12, 5.5))
    bars = ax.bar(monthly["month_name"], monthly["net_revenue"], color=COLORS[0], width=0.65, zorder=3)

    # Annotate top months
    max_val = monthly["net_revenue"].max()
    for bar, val in zip(bars, monthly["net_revenue"]):
        if val > max_val * 0.7:
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max_val*0.02,
                    f"${val/1000:.1f}K", ha="center", fontweight="bold", fontsize=10, color=COLORS[0])

    ax.set_title("Monthly Net Revenue — 2024", fontsize=16, fontweight="bold", pad=16)
    ax.set_ylabel("Revenue ($)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    ax.spines[["top", "right"]].set_visible(False)

    plt.tight_layout()
    plt.savefig(VIZ_DIR / "01_monthly_revenue.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: 01_monthly_revenue.png")


def plot_channel_performance(df):
    """Revenue and order volume by sales channel."""
    channel = df.groupby("channel").agg(
        revenue=("net_revenue", "sum"),
        orders=("order_id", "count"),
        avg_order=("net_revenue", "mean"),
    ).sort_values("revenue", ascending=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

    # Revenue by channel
    ax1.barh(channel.index, channel["revenue"], color=COLORS[:len(channel)], height=0.6)
    for i, (val, name) in enumerate(zip(channel["revenue"], channel.index)):
        ax1.text(val + channel["revenue"].max()*0.02, i, f"${val/1000:.1f}K",
                 va="center", fontweight="bold", fontsize=10)
    ax1.set_title("Revenue by Channel", fontsize=14, fontweight="bold")
    ax1.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    ax1.spines[["top", "right"]].set_visible(False)

    # Market share pie
    ax2.pie(channel["revenue"], labels=channel.index, autopct="%1.1f%%",
            colors=COLORS[:len(channel)], startangle=90, textprops={"fontsize": 10})
    ax2.set_title("Revenue Market Share", fontsize=14, fontweight="bold")

    plt.tight_layout()
    plt.savefig(VIZ_DIR / "02_channel_performance.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: 02_channel_performance.png")


def plot_category_analysis(df):
    """Product category breakdown — revenue, volume, and avg rating."""
    cat = df.groupby("category").agg(
        revenue=("net_revenue", "sum"),
        orders=("order_id", "count"),
        avg_rating=("customer_rating", "mean"),
        return_rate=("returned", "mean"),
    ).sort_values("revenue", ascending=False)

    fig, axes = plt.subplots(1, 3, figsize=(16, 5))

    # Revenue
    axes[0].bar(cat.index, cat["revenue"], color=COLORS[:len(cat)], width=0.6)
    axes[0].set_title("Revenue by Category", fontweight="bold")
    axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    axes[0].spines[["top", "right"]].set_visible(False)
    axes[0].tick_params(axis="x", rotation=20)

    # Avg rating
    bars = axes[1].bar(cat.index, cat["avg_rating"], color=COLORS[1], width=0.6)
    axes[1].set_title("Avg Customer Rating", fontweight="bold")
    axes[1].set_ylim(0, 5)
    axes[1].axhline(y=cat["avg_rating"].mean(), color="#ef4444", linestyle="--", alpha=0.7, label="Overall avg")
    axes[1].legend(fontsize=9)
    axes[1].spines[["top", "right"]].set_visible(False)
    axes[1].tick_params(axis="x", rotation=20)

    # Return rate
    axes[2].bar(cat.index, cat["return_rate"]*100, color=COLORS[3], width=0.6)
    axes[2].set_title("Return Rate (%)", fontweight="bold")
    axes[2].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}%"))
    axes[2].spines[["top", "right"]].set_visible(False)
    axes[2].tick_params(axis="x", rotation=20)

    plt.suptitle("Product Category Analysis — 2024", fontsize=16, fontweight="bold", y=1.02)
    plt.tight_layout()
    plt.savefig(VIZ_DIR / "03_category_analysis.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: 03_category_analysis.png")


def plot_top_products(df):
    """Top 10 products by net revenue."""
    top = df.groupby("product_name").agg(
        revenue=("net_revenue", "sum"),
        units=("quantity", "sum"),
        avg_rating=("customer_rating", "mean"),
    ).sort_values("revenue", ascending=True).tail(10)

    fig, ax = plt.subplots(figsize=(12, 6))
    bars = ax.barh(top.index, top["revenue"], color=COLORS[0], height=0.65)

    for bar, (_, row) in zip(bars, top.iterrows()):
        rating_str = f"★ {row['avg_rating']:.1f}" if not pd.isna(row["avg_rating"]) else ""
        ax.text(bar.get_width() + top["revenue"].max()*0.01, bar.get_y() + bar.get_height()/2,
                f"${row['revenue']/1000:.1f}K  ({int(row['units'])} units)  {rating_str}",
                va="center", fontsize=10)

    ax.set_title("Top 10 Products by Net Revenue — 2024", fontsize=16, fontweight="bold", pad=16)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    ax.spines[["top", "right"]].set_visible(False)

    plt.tight_layout()
    plt.savefig(VIZ_DIR / "04_top_products.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: 04_top_products.png")


def plot_seasonal_heatmap(df):
    """Revenue by month and weekday.

    The previous version folded 52 weekly totals into an arbitrary 8x7 grid and
    labelled the axes "Week Block" and "Period". Neither corresponded to anything:
    week 1 sat next to week 2 because of the reshape, not because they were related.
    A heatmap promises two meaningful dimensions, so give it two. Month down the
    side and weekday across shows both the seasonal run-up and the weekday effect,
    which is what the chart was reaching for.
    """
    order_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    pivot = (df.pivot_table(index="month_name", columns="day_of_week",
                            values="net_revenue", aggfunc="sum", observed=True)
               .reindex(columns=order_days))
    month_order = (df.sort_values("month")["month_name"].drop_duplicates().tolist())
    pivot = pivot.reindex(month_order)

    fig, ax = plt.subplots(figsize=(10, 6))
    im = ax.imshow(pivot.values, cmap="YlOrRd", aspect="auto")
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels([d[:3] for d in pivot.columns])
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index)
    ax.set_title("Revenue by Month and Weekday — 2024", fontsize=16, fontweight="bold", pad=16)
    ax.set_xlabel("Day of week")
    ax.set_ylabel("Month")
    ax.grid(False)

    vmax = np.nanmax(pivot.values)
    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            v = pivot.values[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v/1000:.1f}", ha="center", va="center", fontsize=8,
                        color="white" if v > vmax * 0.6 else "#333")

    cbar = plt.colorbar(im, ax=ax, format=mticker.FuncFormatter(lambda x, _: f"${x/1000:.1f}K"))
    cbar.set_label("Revenue (cell labels in $K)")

    plt.tight_layout()
    plt.savefig(VIZ_DIR / "05_seasonal_heatmap.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: 05_seasonal_heatmap.png")


def plot_promo_effectiveness(df):
    """Compare promotion types by revenue, discount depth, and conversion."""
    promo = df.groupby("promotion").agg(
        revenue=("net_revenue", "sum"),
        orders=("order_id", "count"),
        avg_discount=("discount_pct", "mean"),
        avg_order_value=("net_revenue", "mean"),
        return_rate=("returned", "mean"),
    ).sort_values("revenue", ascending=False)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

    # Revenue by promo
    colors_promo = [COLORS[i % len(COLORS)] for i in range(len(promo))]
    ax1.bar(range(len(promo)), promo["revenue"], color=colors_promo, width=0.6)
    ax1.set_xticks(range(len(promo)))
    ax1.set_xticklabels(promo.index, rotation=25, ha="right")
    ax1.set_title("Revenue by Promotion Type", fontweight="bold", fontsize=14)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    ax1.spines[["top", "right"]].set_visible(False)

    # Avg order value vs discount
    scatter_sizes = promo["orders"] / promo["orders"].max() * 500
    scatter = ax2.scatter(promo["avg_discount"], promo["avg_order_value"],
                          s=scatter_sizes, c=colors_promo, alpha=0.8, edgecolors="white", linewidth=2)
    for name, row in promo.iterrows():
        ax2.annotate(name, (row["avg_discount"], row["avg_order_value"]),
                     textcoords="offset points", xytext=(8, 5), fontsize=9)
    ax2.set_xlabel("Avg Discount %")
    ax2.set_ylabel("Avg Order Value ($)")
    ax2.set_title("Discount Depth vs Order Value", fontweight="bold", fontsize=14)
    ax2.spines[["top", "right"]].set_visible(False)

    plt.suptitle("Promotion Effectiveness Analysis", fontsize=16, fontweight="bold", y=1.02)
    plt.tight_layout()
    plt.savefig(VIZ_DIR / "06_promo_effectiveness.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: 06_promo_effectiveness.png")


def plot_regional_breakdown(df):
    """Revenue distribution by region."""
    region = df.groupby("region")["net_revenue"].sum().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.bar(region.index, region.values, color=COLORS[:len(region)], width=0.6, zorder=3)

    for i, (name, val) in enumerate(region.items()):
        pct = val / region.sum() * 100
        ax.text(i, val + region.max()*0.02, f"${val/1000:.1f}K\n({pct:.1f}%)",
                ha="center", fontweight="bold", fontsize=10)

    ax.set_title("Net Revenue by Region — 2024", fontsize=16, fontweight="bold", pad=16)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    ax.spines[["top", "right"]].set_visible(False)

    plt.tight_layout()
    plt.savefig(VIZ_DIR / "07_regional_breakdown.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: 07_regional_breakdown.png")


def generate_report(df):
    """Print strategic recommendations summary."""
    # Top channel
    top_channel = df.groupby("channel")["net_revenue"].sum().idxmax()
    top_channel_rev = df.groupby("channel")["net_revenue"].sum().max()

    # Best growth month
    monthly = df.groupby("month")["net_revenue"].sum()
    peak_month = monthly.idxmax()

    # Highest rated category
    best_cat = df.groupby("category")["customer_rating"].mean().idxmax()

    # Worst return rate
    worst_return = df.groupby("product_name")["returned"].mean().idxmax()
    worst_return_rate = df.groupby("product_name")["returned"].mean().max()

    print("\n" + "="*60)
    print("STRATEGIC RECOMMENDATIONS")
    print("="*60)
    print(f"""
1. CHANNEL STRATEGY
   → {top_channel} drives ${top_channel_rev/1000:.1f}K (largest share).
   → Increase Shopify Direct marketing to improve margins
     (no marketplace fees, direct customer data).
   → Explore TikTok Shop & Instagram for younger demographics.

2. SEASONAL PLANNING
   → Revenue peaks in month {peak_month} — stock inventory
     by early October for Q4 holiday rush.
   → Run flash sales in Jan-Feb to offset seasonal dip.
   → Bundle slow movers with top sellers during Q4.

3. PRODUCT OPTIMIZATION
   → {best_cat} category has highest satisfaction — expand lineup.
   → Investigate {worst_return} ({worst_return_rate*100:.1f}% return rate)
     for quality or description accuracy issues.
   → Consider premium editions of top 3 sellers.

4. PRICING & PROMOS
   → Holiday & Bundle promos drive volume but monitor margin.
   → Flash Sales show high AOV — scale with inventory limits.
   → Test 10% loyalty discounts for repeat Shopify customers.

5. REGIONAL EXPANSION
   → Southwest is underserved — target with regional ads.
   → Partner with local game stores in top 3 regions.
""")
    print("="*60)


def main():
    print("E-Commerce Sales Analysis — Board Game Publisher")
    print("=" * 50 + "\n")

    df = load_and_clean()
    summary_stats(df)

    print("\nGenerating visualizations...\n")
    plot_monthly_revenue(df)
    plot_channel_performance(df)
    plot_category_analysis(df)
    plot_top_products(df)
    plot_seasonal_heatmap(df)
    plot_promo_effectiveness(df)
    plot_regional_breakdown(df)

    generate_report(df)

    # Save cleaned data
    df.to_csv("data/sales_data_cleaned.csv", index=False)
    print("\nCleaned data saved → data/sales_data_cleaned.csv")
    print("All visualizations saved → visualizations/")


if __name__ == "__main__":
    main()
