import os
import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# PATHS

TRAIN_PATH = "data/processed/train.csv"
VAL_PATH = "data/processed/val.csv"
TEST_PATH = "data/processed/test.csv"

MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "gbr_model.pkl")

TARGET = "target"

DROP_COLS = [
    "price",
    "price_per_m2",
    "metro",
    "url"
]

# LOAD DATA

train_df = pd.read_csv(TRAIN_PATH)
val_df = pd.read_csv(VAL_PATH)
test_df = pd.read_csv(TEST_PATH)

print("TRAIN:", train_df.shape)
print("VAL:", val_df.shape)
print("TEST:", test_df.shape)

# PREPROCESSING

def prepare(df):
    df = df.copy()

    # remove leakage / useless columns
    df = df.drop(columns=DROP_COLS, errors="ignore")

    # target
    y = df[TARGET]
    X = df.drop(columns=[TARGET])

    # bool -> int
    bool_cols = X.select_dtypes(include="bool").columns
    X[bool_cols] = X[bool_cols].astype(int)

    # fill numeric NaN
    num_cols = X.select_dtypes(include=["float64", "int64"]).columns
    X[num_cols] = X[num_cols].fillna(X[num_cols].median())

    # one-hot for object columns
    cat_cols = X.select_dtypes(include="object").columns

    if len(cat_cols) > 0:
        X = pd.get_dummies(
            X,
            columns=cat_cols,
            drop_first=True
        )

    return X, y


X_train, y_train = prepare(train_df)
X_val, y_val = prepare(val_df)
X_test, y_test = prepare(test_df)

# align columns
X_val = X_val.reindex(columns=X_train.columns, fill_value=0)
X_test = X_test.reindex(columns=X_train.columns, fill_value=0)

print("\nFEATURES:", X_train.shape[1])

# MODEL

model = GradientBoostingRegressor(
    n_estimators=200,
    learning_rate=0.05,
    max_depth=5,
    random_state=42
)

print("\nTraining model...")

model.fit(X_train, y_train)

print("Training finished!")

# EVALUATION

def evaluate(model, X, y):
    preds = model.predict(X)

    mae = mean_absolute_error(y, preds)
    rmse = np.sqrt(mean_squared_error(y, preds))
    r2 = r2_score(y, preds)

    return mae, rmse, r2


# validation
mae, rmse, r2 = evaluate(model, X_val, y_val)

print("\nVALIDATION")
print("MAE :", round(np.exp(mae) - 1, 3))
print("RMSE:", round(np.exp(rmse) - 1, 3))
print("R2  :", round(r2, 3))

# test
mae, rmse, r2 = evaluate(model, X_test, y_test)

print("\nTEST")
print("MAE :", round(np.exp(mae) - 1, 3))
print("RMSE:", round(np.exp(rmse) - 1, 3))
print("R2  :", round(r2, 3))

# SAVE MODEL

os.makedirs(MODEL_DIR, exist_ok=True)

joblib.dump(
    {
        "model": model,
        "features": X_train.columns.tolist()
    },
    MODEL_PATH
)

print(f"\nModel saved to: {MODEL_PATH}")