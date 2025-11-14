#!/usr/bin/env python3
"""Generate synthetic e-commerce CSV datasets with consistent foreign keys."""
from __future__ import annotations
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / 'data'
RANDOM_SEED = 42

MIN_ROWS = 20
MAX_ROWS = 50

FIRST_NAMES = ['Avery','Blake','Cameron','Dakota','Emery','Finley','Gray','Harper','Indigo','Jude','Kai','Logan','Morgan','Nova','Oakley','Parker','Quinn','Rowan','Sawyer','Tatum','Urban','Vale','Wren','Xen','Yara','Zion']
LAST_NAMES = ['Adams','Brooks','Chase','Dalton','Ellis','Foster','Garcia','Hayes','Irving','Jenkins','Keller','Lawson','Miller','Nguyen','Owens','Perez','Quincy','Ramirez','Silva','Turner','Usher','Vaughn','White','Xu','Young','Zimmerman']
PRODUCT_CATEGORIES = {
    'Home': ['Ceramic Vase','Throw Blanket','Wall Art','Table Lamp','Planter'],
    'Kitchen': ['Chef Knife','Cast Iron Skillet','Espresso Cups','Cutting Board','Glass Storage Set'],
    'Outdoors': ['Hammock','Grill Set','Camp Lantern','Travel Mug','Picnic Backpack'],
    'Wellness': ['Yoga Mat','Foam Roller','Essential Oils','Fitness Tracker','Massage Gun'],
    'Office': ['Standing Desk','Monitor Riser','Wireless Charger','Notebook Set','Desk Organizer']
}
ORDER_STATUSES = ['processing','shipped','delivered']
PAYMENT_METHODS = ['card','paypal','bank_transfer','gift_card']


def daterange(days_back: int) -> datetime:
    now = datetime.now()
    return now - timedelta(days=random.randint(0, days_back))


def make_users(count: int = 25):
    users = []
    used_emails = set()
    for user_id in range(1, count + 1):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        email_base = f"{first}.{last}".lower()
        email = email_base + '@example.com'
        suffix = 1
        while email in used_emails:
            suffix += 1
            email = f"{email_base}{suffix}@example.com"
        used_emails.add(email)
        users.append({
            'id': user_id,
            'first_name': first,
            'last_name': last,
            'email': email,
            'signup_date': daterange(365).date().isoformat()
        })
    return users


def make_products():
    products = []
    product_id = 1
    for category, names in PRODUCT_CATEGORIES.items():
        for name in names:
            price = round(random.uniform(15, 400), 2)
            products.append({
                'id': product_id,
                'name': name,
                'category': category,
                'price': price
            })
            product_id += 1
    return products


def make_orders(users, min_orders=20, max_orders=30):
    order_count = random.randint(min_orders, max_orders)
    orders = []
    for order_id in range(1, order_count + 1):
        user = random.choice(users)
        orders.append({
            'id': order_id,
            'user_id': user['id'],
            'order_date': daterange(120).isoformat(timespec='seconds'),
            'status': random.choice(ORDER_STATUSES),
            'total_amount': 0.0,
            'total_items': 0
        })
    return orders


def allocate_item_counts(order_count: int):
    counts = [1] * order_count
    total = order_count
    min_total = max(MIN_ROWS, order_count)
    max_total = MAX_ROWS

    def shuffled_indices():
        idx = list(range(order_count))
        random.shuffle(idx)
        return idx

    while total < min_total:
        progressed = False
        for idx in shuffled_indices():
            if counts[idx] < 3:
                counts[idx] += 1
                total += 1
                progressed = True
                if total >= min_total:
                    break
        if not progressed:
            break

    remaining = max_total - total
    for idx in shuffled_indices():
        if remaining <= 0:
            break
        extra_capacity = min(3 - counts[idx], remaining)
        if extra_capacity <= 0:
            continue
        extra = random.randint(0, extra_capacity)
        counts[idx] += extra
        total += extra
        remaining -= extra
    return counts


def make_order_items(orders, products):
    order_items = []
    item_id = 1
    counts = allocate_item_counts(len(orders))
    for order, item_count in zip(orders, counts):
        chosen_products = random.sample(products, k=item_count)
        order_total = 0.0
        total_quantity = 0
        for product in chosen_products:
            quantity = random.randint(1, 3)
            unit_price = product['price']
            line_total = round(unit_price * quantity, 2)
            order_total += line_total
            total_quantity += quantity
            order_items.append({
                'id': item_id,
                'order_id': order['id'],
                'product_id': product['id'],
                'quantity': quantity,
                'unit_price': unit_price,
                'line_total': line_total
            })
            item_id += 1
        order['total_amount'] = round(order_total, 2)
        order['total_items'] = total_quantity
    return order_items


def make_payments(orders):
    payments = []
    for order in orders:
        payments.append({
            'id': order['id'],
            'order_id': order['id'],
            'amount': order['total_amount'],
            'payment_method': random.choice(PAYMENT_METHODS),
            'payment_date': order['order_date'],
            'status': 'paid'
        })
    return payments


def write_csv(path: Path, rows, fieldnames):
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate():
    random.seed(RANDOM_SEED)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    users = make_users()
    products = make_products()
    orders = make_orders(users)
    order_items = make_order_items(orders, products)
    payments = make_payments(orders)

    write_csv(DATA_DIR / 'users.csv', users, ['id','first_name','last_name','email','signup_date'])
    write_csv(DATA_DIR / 'products.csv', products, ['id','name','category','price'])
    write_csv(DATA_DIR / 'orders.csv', orders, ['id','user_id','order_date','status','total_amount','total_items'])
    write_csv(DATA_DIR / 'order_items.csv', order_items, ['id','order_id','product_id','quantity','unit_price','line_total'])
    write_csv(DATA_DIR / 'payments.csv', payments, ['id','order_id','amount','payment_method','payment_date','status'])

    for filename, rows in {
        'users.csv': users,
        'products.csv': products,
        'orders.csv': orders,
        'order_items.csv': order_items,
        'payments.csv': payments,
    }.items():
        print(f"{filename}: {len(rows)} rows")
    print('Synthetic CSVs generated in', DATA_DIR)


if __name__ == '__main__':
    generate()
