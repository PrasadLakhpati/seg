from core.mongo import get_db
from bson import ObjectId

db = get_db()

# -----------------------------
# Grocery Customers
# -----------------------------
def get_grocery_customer(customer_id):
    return db.grocery_customers.find_one({"ID": customer_id})

def create_grocery_customer(data):
    db.grocery_customers.insert_one(data)

def update_grocery_customer(customer_id, updates):
    db.grocery_customers.update_one(
        {"_id": customer_id},
        {"$set": updates}
    )

def delete_grocery_customer(customer_id):
    db.grocery_customers.delete_one({"_id": customer_id})

# -----------------------------
# Cloth Customers (aggregate)
# -----------------------------
def get_cloth_transactions(customer_id):
    return list(db.cloth_transactions.find({"CustomerID": customer_id}))


# =========================
# COLLECTION SELECTOR
# =========================
def get_collection(dataset: str):
    if dataset == "grocery":
        return db.grocery_customers
    elif dataset == "cloth":
        return db.cloth_transactions
    else:
        raise ValueError("Invalid dataset")


# =========================
# CREATE
# =========================
def create_customer(dataset, data: dict):
    col = get_collection(dataset)
    result = col.insert_one(data)
    return str(result.inserted_id)


# =========================
# READ ALL
# =========================
def get_customers(dataset, limit=50):
    col = get_collection(dataset)
    customers = list(col.find().limit(limit))
    for c in customers:
        c["_id"] = str(c["_id"])
    return customers


# =========================
# READ ONE
# =========================
def get_customer_by_id(dataset, customer_id):
    col = get_collection(dataset)
    customer = col.find_one({"ID": customer_id})
    if customer:
        customer["ID"] = str(customer["ID"])
    return customer


# =========================
# UPDATE
# =========================
def update_customer(dataset, customer_id, update_data: dict):
    col = get_collection(dataset)
    col.update_one(
        {"ID": customer_id},
        {"$set": update_data}
    )

# =========================
# DELETE
# =========================
def delete_customer(dataset, customer_id):
    col = get_collection(dataset)
    col.delete_one({"ID": customer_id})


def get_all_cloth_transactions():
    collection = db["cloth_transactions"]
    data = list(collection.find({}, {"_id": 0}))
    return data

def get_all_grocery_customers():
    collection = db["grocery_customers"]
    data = list(collection.find({}, {"_id": 0}))
    return data
  