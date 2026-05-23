import os
import joblib
import numpy as np
import pandas as pd

MODEL_PATH = "../models/gbr_model.pkl"

loaded = joblib.load(MODEL_PATH)

model = loaded["model"]
feature_columns = loaded["features"]


def prepare_input(data: dict):
    df = pd.DataFrame([data])

    # bool -> int
    bool_cols = df.select_dtypes(include="bool").columns
    df[bool_cols] = df[bool_cols].astype(int)

    # one-hot
    df = pd.get_dummies(df)

    # align columns
    df = df.reindex(columns=feature_columns, fill_value=0)

    return df


def predict_price(data: dict):
    X = prepare_input(data)

    pred_log = model.predict(X)[0]

    # reverse log1p
    price = np.expm1(pred_log)

    return round(price, 2)