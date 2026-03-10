from core.mongo import get_db
from bson import ObjectId

db = get_db()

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
def create_cloth_customer(dataset, data: dict):
    col = get_collection(dataset)
    result = col.insert_one(data)
    return str(result.inserted_id)


# =========================
# READ ALL
# =========================
def get_cloth_customers(dataset, limit=50):
    col = get_collection(dataset)
    customers = list(col.find().limit(limit))
    for c in customers:
        c["_id"] = str(c["_id"])
    return customers


# =========================
# READ ONE
# =========================
def get_cloth_customer_by_id(dataset, customer_id):
    col = get_collection(dataset)
    customer = col.find_one({"CustomerID": customer_id})
    if customer:
        customer["CustomerID"] = str(customer["CustomerID"])
    return customer


# =========================
# UPDATE
# =========================
def update_cloth_customer(dataset, customer_id, update_data: dict):
    col = get_collection(dataset)
    col.update_one(
        {"CustomerID": customer_id},
        {"$set": update_data}
    )

# =========================
# DELETE
# =========================
def delete_cloth_customer(dataset, customer_id):
    col = get_collection(dataset)
    col.delete_one({"CustomerID": customer_id})
    