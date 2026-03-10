import numpy as np
from core.model_loader import load_model
from core.mongo import get_db
from datetime import datetime

def predict_segment(dataset, features):
    model, scaler = load_model(dataset)
    scaled = scaler.transform([features])
    cluster = model.predict(scaled)[0]
    return int(cluster)

db = get_db()

def log_prediction(dataset, segment):
    db.predictions.insert_one({
        "dataset": dataset,
        "segment": segment,
        "time": datetime.utcnow()
    })

