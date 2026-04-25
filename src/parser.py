import os
import re
import time
import random
import pandas as pd

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


REGION_ID = 1 # 1 - Москва
PAGES = 20 # сколько страниц парсить
START_PAGE = 100

SAVE_DIR = "data/raw"
SAVE_FILE = "cian_rent_raw.csv"

WAIT_TIMEOUT = 20
PAGE_LOAD_SLEEP = 4

SLEEP_MIN = 1
SLEEP_MAX = 5

HEADLESS = False # Тру если без окна браузера

SAVE_PATH = os.path.join(SAVE_DIR, SAVE_FILE)


# SELENIUM DRIVER

def get_driver():
    options = Options()

    if HEADLESS:
        options.add_argument("--headless=new")

    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-infobars")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=options)
    return driver


# URL

def build_url(page):
    return (
        f"https://www.cian.ru/cat.php?"
        f"deal_type=rent&engine_version=2&offer_type=flat"
        f"&p={page}&region={REGION_ID}&type=4"
    )


# EXTRACTORS

def extract_price(text):
    for line in text.split("\n"):
        if "₽/мес" in line:
            digits = re.findall(r"\d+", line)
            if digits:
                return int("".join(digits))

    return None


def extract_rooms(text):
    m = re.search(r'(\d+)-комн', text)
    return int(m.group(1)) if m else None


def extract_area(text):
    m = re.search(r'([\d.,]+)\s*м²', text)
    if m:
        return float(m.group(1).replace(",", "."))
    return None


def extract_floor(text):
    m = re.search(r'(\d+)/(\d+)\s*этаж', text)

    if m:
        return int(m.group(1)), int(m.group(2))

    return None, None


def extract_metro(text):
    lines = text.split("\n")

    for i, line in enumerate(lines):
        if "минут" in line:
            if i > 0:
                station = lines[i - 1].strip()
                time_to_metro = line.strip()
                return f"{station} | {time_to_metro}"

    return None


# PARSE PAGE

def parse_page(driver):
    rows = []

    cards = driver.find_elements(By.TAG_NAME, "article")

    print(f"Найдено карточек: {len(cards)}")

    for card in cards:
        try:
            text = card.text.strip()

            if not text:
                continue

            # ссылка
            try:
                url = card.find_element(By.TAG_NAME, "a").get_attribute("href")
            except:
                url = None

            floor, floors_total = extract_floor(text)

            row = {
                "price": extract_price(text),
                "rooms": extract_rooms(text),
                "area": extract_area(text),
                "floor": floor,
                "floors_total": floors_total,
                "metro": extract_metro(text),
                "url": url,
                "text_raw": text
            }

            # пропуск если цены нет
            if row["price"] is not None:
                rows.append(row)

        except:
            continue

    return rows


# SAVE CSV

def save_rows(rows):
    if not rows:
        return

    df = pd.DataFrame(rows)

    file_exists = os.path.exists(SAVE_PATH)

    df.to_csv(
        SAVE_PATH,
        mode="a",
        header=not file_exists,
        index=False,
        encoding="utf-8-sig"
    )


# MAIN

def main():
    os.makedirs(SAVE_DIR, exist_ok=True)

    driver = get_driver()

    for page in range(START_PAGE, START_PAGE + PAGES):
        print(f"\nPage {page}")

        url = build_url(page)
        driver.get(url)

        try:
            WebDriverWait(driver, WAIT_TIMEOUT).until(
                EC.presence_of_element_located((By.TAG_NAME, "article"))
            )

        except:
            print("Карточки не загрузились")
            continue

        time.sleep(PAGE_LOAD_SLEEP)

        rows = parse_page(driver)

        print(f"Собрано строк: {len(rows)}")

        save_rows(rows)

        sleep_time = random.uniform(SLEEP_MIN, SLEEP_MAX)
        time.sleep(sleep_time)

    driver.quit()

    print("CSV сохранен:", SAVE_PATH)


if __name__ == "__main__":
    main()