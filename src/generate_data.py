"""Generate realistic e-commerce sales data for a board game publisher."""

import csv
import random
from datetime import datetime, timedelta

random.seed(42)

# Product catalog
PRODUCTS = [
    ("Dungeon Dash", "Strategy", 34.99, 2.1),
    ("Pixel Quest", "Family", 24.99, 3.2),
    ("Cosmic Blitz", "Party", 19.99, 4.0),
    ("Realm Builders", "Strategy", 44.99, 1.5),
    ("Trivia Tornado", "Party", 14.99, 3.8),
    ("Chess Evolved", "Strategy", 29.99, 2.0),
    ("Kiddo Kingdom", "Children", 17.99, 2.8),
    ("Monster Madness", "Family", 22.99, 2.5),
    ("Code Breakers", "Strategy", 27.99, 1.8),
    ("Speed Stacks", "Party", 12.99, 4.5),
    ("Ocean Explorer", "Children", 19.99, 2.2),
    ("Battle Bots Arena", "Strategy", 39.99, 1.3),
]

CHANNELS = ["Amazon", "Shopify Direct", "Walmart", "Target", "Board Game Geek Store"]
CHANNEL_WEIGHTS = [0.38, 0.22, 0.18, 0.14, 0.08]

REGIONS = ["Northeast", "Southeast", "Midwest", "West", "Southwest"]
REGION_WEIGHTS = [0.25, 0.20, 0.22, 0.20, 0.13]

PROMO_TYPES = [None, None, None, "Holiday Sale", "Bundle Deal", "Flash Sale", "Clearance", "New Release"]


def seasonal_multiplier(date):
    """Higher sales in Nov-Dec, lower in Jan-Feb."""
    month = date.month
    multipliers = {
        1: 0.6, 2: 0.55, 3: 0.75, 4: 0.8, 5: 0.85, 6: 0.9,
        7: 0.85, 8: 0.9, 9: 0.95, 10: 1.1, 11: 1.6, 12: 2.0,
    }
    return multipliers.get(month, 1.0)


def generate_orders(num_orders=5000):
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2024, 12, 31)
    delta = (end_date - start_date).days

    orders = []
    order_id = 10001

    for _ in range(num_orders):
        # Weighted random date (more orders in Q4)
        day_offset = random.randint(0, delta)
        order_date = start_date + timedelta(days=day_offset)

        # Seasonal filter — regenerate if random check fails
        if random.random() > seasonal_multiplier(order_date) / 2.0:
            day_offset = random.randint(0, delta)
            order_date = start_date + timedelta(days=day_offset)

        product_name, category, base_price, popularity = random.choices(
            PRODUCTS, weights=[p[3] for p in PRODUCTS], k=1
        )[0]

        channel = random.choices(CHANNELS, weights=CHANNEL_WEIGHTS, k=1)[0]
        region = random.choices(REGIONS, weights=REGION_WEIGHTS, k=1)[0]

        # Quantity (mostly 1, sometimes 2-3)
        quantity = random.choices([1, 2, 3, 4], weights=[0.7, 0.2, 0.08, 0.02], k=1)[0]

        # Discount
        promo = random.choice(PROMO_TYPES)
        if promo == "Holiday Sale":
            discount_pct = random.choice([15, 20, 25])
        elif promo == "Bundle Deal":
            discount_pct = random.choice([10, 15])
            quantity = max(quantity, 2)
        elif promo == "Flash Sale":
            discount_pct = random.choice([20, 30])
        elif promo == "Clearance":
            discount_pct = random.choice([30, 40, 50])
        elif promo == "New Release":
            discount_pct = 0
        else:
            discount_pct = 0

        unit_price = round(base_price * (1 - discount_pct / 100), 2)
        total = round(unit_price * quantity, 2)

        # Shipping cost
        if channel == "Shopify Direct":
            shipping = round(random.choice([0, 4.99, 6.99, 0, 0]), 2)
        else:
            shipping = 0.0

        # Return flag (~5% return rate)
        returned = random.random() < 0.05

        # Customer rating (only ~60% leave ratings)
        rating = None
        if random.random() < 0.6 and not returned:
            rating = random.choices([1, 2, 3, 4, 5], weights=[0.03, 0.05, 0.12, 0.35, 0.45], k=1)[0]

        orders.append({
            "order_id": f"ORD-{order_id}",
            "order_date": order_date.strftime("%Y-%m-%d"),
            "product_name": product_name,
            "category": category,
            "channel": channel,
            "region": region,
            "quantity": quantity,
            "unit_price": unit_price,
            "discount_pct": discount_pct,
            "total_revenue": total,
            "shipping_cost": shipping,
            "promotion": promo or "",
            "returned": returned,
            "customer_rating": rating if rating else "",
        })
        order_id += 1

    return orders


def main():
    orders = generate_orders(5000)

    with open("data/sales_data_2024.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=orders[0].keys())
        writer.writeheader()
        writer.writerows(orders)

    print(f"Generated {len(orders)} orders → data/sales_data_2024.csv")


if __name__ == "__main__":
    main()
