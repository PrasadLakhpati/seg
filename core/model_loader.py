import joblib

def load_model(dataset):
    if dataset == "Cloth":
        model = joblib.load("models/cloth/model.pkl")
        scaler = joblib.load("models/cloth/scaler.pkl")
    else:
        model = joblib.load("models/grocery/model.pkl")
        scaler = joblib.load("models/grocery/scaler.pkl")

    return model, scaler