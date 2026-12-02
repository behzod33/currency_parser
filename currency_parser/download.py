"""Скачивание курсов с сайтов ЦБ РФ и НБТ."""

import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import pandas as pd
import requests
import urllib3

from . import config
from .parsing import parse_page
from .storage import load_rates, save_rates

if config.VERIFY_SSL is False:
    # Без этого каждый запрос печатает предупреждение о выключенной проверке SSL.
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def download_day(source, day):
    """Курсы за один день. При ошибке возвращает пустой список: день скачается при следующем запуске."""
    url = config.SOURCES[source]["url"].format(date=day.strftime("%d.%m.%Y"))

    for attempt in range(1, config.RETRIES + 1):
        try:
            response = requests.get(url, verify=config.VERIFY_SSL, timeout=config.TIMEOUT)
            response.raise_for_status()
            return parse_page(source, response.text, day)
        except requests.RequestException as error:
            if attempt == config.RETRIES:
                print(f"  ✗ {source} {day}: {error}")
                return []
            time.sleep(attempt)  # пауза перед повтором: 1 с, потом 2 с


def download_days(source, days):
    """Скачивает несколько дней одновременно и возвращает все курсы одним списком."""
    with ThreadPoolExecutor(max_workers=config.MAX_WORKERS) as executor:
        results = executor.map(lambda day: download_day(source, day), days)

    records = []
    for day_records in results:
        records.extend(day_records)
    return records


def update_rates(source, start=None, end=None):
    """Докачивает дни, которых ещё нет в файле.

    По умолчанию качает со следующего дня после последней сохранённой даты по сегодня.
    Сохраняет каждые BATCH_SIZE дней, поэтому прерванную загрузку можно просто запустить снова.
    """
    saved_days = set(load_rates(source)["Дата"].dt.date)

    if start is None:
        if saved_days:
            start = max(saved_days) + timedelta(days=1)
        else:
            start = config.SOURCES[source]["first_date"]
    if end is None:
        end = date.today()

    days = [d.date() for d in pd.date_range(start, end) if d.date() not in saved_days]
    print(f"{config.SOURCES[source]['name']}: нужно скачать дней: {len(days)}")

    for i in range(0, len(days), config.BATCH_SIZE):
        batch = days[i : i + config.BATCH_SIZE]
        records = download_days(source, batch)
        if records:
            save_rates(source, pd.DataFrame(records))
        print(f"  {batch[0]} — {batch[-1]}: скачано курсов: {len(records)}")
