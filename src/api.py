from fastapi import FastAPI
from pydantic import BaseModel

import joblib
import pandas as pd
import numpy as np


MODEL_PATH = "../models/gbr_model.pkl"

saved = joblib.load(MODEL_PATH)

model = saved["model"]
features = saved["features"]

app = FastAPI()


class FlatInput(BaseModel):
    rooms: float
    area: float
    floor: int
    floors_total: int
    metro_time: int
    metro_station: str


@app.get("/")
def root():
    return {"message": "Rental Price Prediction API"}


@app.post("/predict")
def predict(data: FlatInput):

    floor_ratio = data.floor / data.floors_total

    row = {
        "rooms": data.rooms,
        "area": data.area,
        "floor": data.floor,
        "floors_total": data.floors_total,
        "metro_time": data.metro_time,
        "floor_ratio": floor_ratio
    }

    # все фичи
    X = pd.DataFrame(
        np.zeros((1, len(features)), dtype=float),
        columns=features
    )

    # заполняем числовые
    for key, value in row.items():
        if key in X.columns:
            X.at[0, key] = value

    # метро
    metro_col = f"metro_station_{data.metro_station}"

    if metro_col in X.columns:
        X.at[0, metro_col] = 1

    # predict
    pred_log = model.predict(X)[0]

    pred_price = np.expm1(pred_log)

    return {
        "predicted_price": round(float(pred_price), 2)
    }