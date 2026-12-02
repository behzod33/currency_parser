"""Чтение и запись parquet-файла с историей курсов."""

import os

import pandas as pd

from . import config


def fix_types(df, source):
    """Приводит столбцы к одним и тем же типам, чтобы старые и новые данные склеивались."""
    df = df[config.SOURCES[source]["columns"]].copy()
    df["Дата"] = pd.to_datetime(df["Дата"]).astype("datetime64[ns]")
    df["Единица"] = df["Единица"].astype("int16")
    df["Курс"] = df["Курс"].astype("float64")  # float32 портит курс: 42.0901 превращается в 42.090099
    for column in ["Код ISO", "Название ISO", "Валюта"]:
        if column in df.columns:
            df[column] = df[column].astype(str)
    return df


def load_rates(source):
    """Все сохранённые курсы источника. Если файла ещё нет, возвращает пустую таблицу."""
    path = config.data_file(source)
    if path.exists():
        df = pd.read_parquet(path)
    else:
        df = pd.DataFrame(columns=config.SOURCES[source]["columns"])
    return fix_types(df, source)


def save_rates(source, new_rates):
    """Добавляет новые курсы в файл. Если курс за этот день уже был, остаётся новый."""
    rates = pd.concat([load_rates(source), fix_types(new_rates, source)], ignore_index=True)
    rates = rates.drop_duplicates(subset=["Дата", "Код ISO"], keep="last")
    rates = rates.sort_values(["Дата", "Код ISO"], ignore_index=True)

    # Сначала пишем во временный файл и только потом подменяем основной.
    # Если запись прервётся, накопленная история не испортится.
    path = config.data_file(source)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(path.name + ".tmp")
    rates.to_parquet(tmp_path, index=False)
    os.replace(tmp_path, path)
    return rates
