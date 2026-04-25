import os
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split


RAW_PATH = "data/raw/cian_rent_raw.csv"
OUT_DIR = "data/processed"

TEST_SIZE = 0.2
VAL_SIZE = 0.2
RANDOM_STATE = 42


df = pd.read_csv(RAW_PATH)

print("RAW SHAPE:", df.shape)


# CLEANING

df = df.drop_duplicates()
df = df[df["price"].notna()]

df["price"] = pd.to_numeric(df["price"], errors="coerce")
df["rooms"] = pd.to_numeric(df["rooms"], errors="coerce")
df["area"] = pd.to_numeric(df["area"], errors="coerce")
df["floor"] = pd.to_numeric(df["floor"], errors="coerce")
df["floors_total"] = pd.to_numeric(df["floors_total"], errors="coerce")


# METRO SPLIT

def split_metro(x):
    if pd.isna(x):
        return None, None

    parts = str(x).split("|")

    metro_station = parts[0].strip() if len(parts) > 0 else None

    metro_time = None
    if len(parts) > 1:
        import re
        m = re.search(r"(\d+)", parts[1])
        if m:
            metro_time = int(m.group(1))

    return metro_station, metro_time


df["metro_station"], df["metro_time"] = zip(*df["metro"].apply(split_metro))


# OUTLIERS

q1 = df["price"].quantile(0.01)
q99 = df["price"].quantile(0.99)
df = df[(df["price"] >= q1) & (df["price"] <= q99)]

df = df[(df["area"] >= 10) & (df["area"] <= 300)]


# FEATURE ENGINEERING

df["floor_ratio"] = df["floor"] / df["floors_total"]
df["target"] = np.log1p(df["price"])


# ROOM CATEGORIZATION

def categorize_rooms(x):
    if x <= 1:
        return "studio/1"
    elif x == 2:
        return "2"
    elif x == 3:
        return "3"
    else:
        return "4+"

df["rooms_cat"] = df["rooms"].apply(categorize_rooms)


# DROP RAW TEXT

df = df.drop(columns=["text_raw"], errors="ignore")


# ONE-HOT ENCODING

cat_cols = ["rooms_cat", "metro_station"]

df = pd.get_dummies(df, columns=cat_cols, drop_first=True)


# строки с NaN
df = df.dropna()


# SPLIT

train_df, test_df = train_test_split(
    df,
    test_size=TEST_SIZE,
    random_state=RANDOM_STATE
)

train_df, val_df = train_test_split(
    train_df,
    test_size=VAL_SIZE,
    random_state=RANDOM_STATE
)


# SAVE

train_df.to_csv(os.path.join(OUT_DIR, "train.csv"), index=False)
val_df.to_csv(os.path.join(OUT_DIR, "val.csv"), index=False)
test_df.to_csv(os.path.join(OUT_DIR, "test.csv"), index=False)
df.to_csv(os.path.join(OUT_DIR, "full_clean.csv"), index=False)


# FEATURE INFO

with open(os.path.join(OUT_DIR, "feature_info.txt"), "w") as f:
    f.write(f"Rows: {len(df)}\n")
    f.write(f"Features count: {df.shape[1]}\n\n")
    f.write("Columns:\n")
    for col in df.columns:
        f.write(f"- {col}\n")


print("Train:", train_df.shape)
print("Val:", val_df.shape)
print("Test:", test_df.shape)