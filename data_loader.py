"""
data_loader.py
--------------
Downloads and loads the UCI Online Retail Dataset.
If the file already exists locally, it loads from disk.
"""

import os
import pandas as pd
import requests
import zipfile
import io

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DATA_FILE = os.path.join(DATA_DIR, "online_retail.csv")
EXCEL_FILE = os.path.join(DATA_DIR, "online_retail.xlsx")

UCI_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/00352/Online%20Retail.xlsx"


def download_dataset():
    """Download the UCI Online Retail dataset if not already present."""
    os.makedirs(DATA_DIR, exist_ok=True)

    if os.path.exists(DATA_FILE):
        print(f"✅ Dataset already exists at: {DATA_FILE}")
        return DATA_FILE

    print("📥 Downloading UCI Online Retail Dataset...")
    print("   Source: UCI Machine Learning Repository")

    try:
        response = requests.get(UCI_URL, timeout=60)
        response.raise_for_status()

        # Save Excel temporarily
        with open(EXCEL_FILE, "wb") as f:
            f.write(response.content)
        print("✅ Download complete. Converting to CSV...")

        df = pd.read_excel(EXCEL_FILE, engine="openpyxl")
        df.to_csv(DATA_FILE, index=False)
        print(f"✅ Saved to: {DATA_FILE}")
        return DATA_FILE

    except Exception as e:
        print(f"⚠️  Could not download from UCI. Generating synthetic dataset...")
        print(f"   Reason: {e}")
        return generate_synthetic_dataset()


def generate_synthetic_dataset():
    """
    Generate a realistic synthetic dataset that mirrors the UCI Online Retail format.
    Used as fallback if the real dataset cannot be downloaded.
    """
    import numpy as np
    from datetime import datetime, timedelta
    import random

    print("🔧 Generating synthetic Online Retail dataset (5,000 customers)...")
    np.random.seed(42)
    random.seed(42)

    n_customers = 500
    n_transactions = 20000

    start_date = datetime(2010, 12, 1)
    end_date = datetime(2011, 12, 9)
    date_range = (end_date - start_date).days

    products = [
        ("85123A", "WHITE HANGING HEART T-LIGHT HOLDER", 2.55),
        ("71053",  "WHITE METAL LANTERN", 3.39),
        ("84406B", "CREAM CUPID HEARTS COAT HANGER", 2.75),
        ("84029G", "KNITTED UNION FLAG HOT WATER BOTTLE", 3.39),
        ("84029E", "RED WOOLLY HOTTIE WHITE HEART.", 3.39),
        ("22752",  "SET 7 BABUSHKA NESTING BOXES", 7.65),
        ("21730",  "GLASS STAR FROSTED T-LIGHT HOLDER", 4.25),
        ("22633",  "HAND WARMER UNION JACK", 1.85),
        ("22632",  "HAND WARMER RED POLKA DOT", 1.85),
        ("47566",  "PARTY BUNTING", 4.95),
    ]

    records = []
    invoice_num = 536365

    for _ in range(n_transactions):
        customer_id = random.randint(12346, 12346 + n_customers)
        invoice_date = start_date + timedelta(days=random.randint(0, date_range))
        product = random.choice(products)
        quantity = random.randint(1, 12)

        records.append({
            "InvoiceNo":   str(invoice_num),
            "StockCode":   product[0],
            "Description": product[1],
            "Quantity":    quantity,
            "InvoiceDate": invoice_date.strftime("%m/%d/%Y %H:%M"),
            "UnitPrice":   product[2],
            "CustomerID":  float(customer_id),
            "Country":     "United Kingdom",
        })
        invoice_num += 1

    df = pd.DataFrame(records)
    os.makedirs(DATA_DIR, exist_ok=True)
    df.to_csv(DATA_FILE, index=False)
    print(f"✅ Synthetic dataset saved to: {DATA_FILE}")
    print(f"   Shape: {df.shape}")
    return DATA_FILE


def load_data(filepath=None):
    """
    Load the Online Retail dataset.
    
    Returns
    -------
    pd.DataFrame : Raw transaction data
    """
    if filepath is None:
        filepath = DATA_FILE

    if not os.path.exists(filepath):
        filepath = download_dataset()

    print(f"\n📂 Loading dataset from: {filepath}")
    df = pd.read_csv(filepath, encoding="unicode_escape", low_memory=False)

    print(f"   Shape: {df.shape}")
    print(f"   Columns: {list(df.columns)}")
    return df


def preprocess_data(df):
    """
    Clean and preprocess the raw transaction data.

    Steps:
    - Drop rows with missing CustomerID
    - Remove cancelled transactions (InvoiceNo starting with 'C')
    - Remove rows with Quantity <= 0 or UnitPrice <= 0
    - Parse InvoiceDate as datetime
    - Add TotalPrice column (Quantity × UnitPrice)

    Returns
    -------
    pd.DataFrame : Cleaned data
    """
    print("\n🧹 Preprocessing data...")
    original_shape = df.shape

    # Drop missing CustomerIDs
    df = df.dropna(subset=["CustomerID"])
    df["CustomerID"] = df["CustomerID"].astype(int).astype(str)

    # Remove cancellations
    df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]

    # Remove invalid quantities and prices
    df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]

    # Parse dates
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

    # Feature: TotalPrice
    df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]

    print(f"   Original shape : {original_shape}")
    print(f"   Cleaned shape  : {df.shape}")
    print(f"   Rows removed   : {original_shape[0] - df.shape[0]:,}")
    print(f"   Date range     : {df['InvoiceDate'].min().date()} → {df['InvoiceDate'].max().date()}")
    print(f"   Unique customers: {df['CustomerID'].nunique():,}")

    return df
