import pandas as pd
from core.mongo import get_db

db = get_db()

# =========================
# Grocery CSV Import
# =========================
def import_grocery():
    # print("Importing Grocery dataset...")

    # df = pd.read_csv("data/grocery.csv")

    # # Convert date column
    # df["Dt_Customer"] = pd.to_datetime(df["Dt_Customer"], errors="coerce")

    # # Convert to dict records
    # records = df.to_dict("records")

    # # Remove existing data (optional)
    # db.grocery_customers.delete_many({})

    # db.grocery_customers.insert_many(records)
    # print(f"Inserted {len(records)} grocery customers")

    print("Importing Grocery dataset...")

    df = pd.read_csv("data/grocery.csv")

    # Convert date column
    df["Dt_Customer"] = pd.to_datetime(df["Dt_Customer"], errors="coerce")
    df['Age'] = 2026 - df['Year_Birth']

    spend_cols = [
        'MntWines', 'MntFruits', 'MntMeatProducts',
        'MntFishProducts', 'MntSweetProducts', 'MntGoldProds'
    ]
    df['Total_Spending'] = df[spend_cols].sum(axis=1)

    df.dropna(inplace=True)

    records = df.to_dict("records")

    db.grocery_customers.delete_many({})
    db.grocery_customers.insert_many(records)

    print(f"Inserted {len(records)} grocery customers")


# =========================
# Cloth Excel Import
# =========================
def import_cloth():
    print("Importing Cloth dataset...")

    df = pd.read_excel("data/cloth.xlsx")

    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")

    df.rename(columns={
            'InvoiceNo': 'InvoiceID',
            'Description': 'ProductName'    
        }, inplace=True)

    df.dropna(inplace=True)
    df = df[df['Quantity'] > 0].copy()

    records = df.to_dict("records")

    db.cloth_transactions.delete_many({})
    db.cloth_transactions.insert_many(records)

    print(f"Inserted {len(records)} cloth transactions")


# =========================
# RUN
# =========================
if __name__ == "__main__":
    import_grocery()
    import_cloth()
    print("✅ Data import completed")