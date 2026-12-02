"""Тесты без интернета. Запуск из корня проекта: python -m pytest"""

from datetime import date

import pandas as pd

from currency_parser import config, currency_rate, download, load_rates
from currency_parser.parsing import parse_page
from currency_parser.storage import save_rates

DAY = date(2026, 9, 30)

CBR_HTML = """
<table class="data">
<tr><th>Цифр. код</th><th>Букв. код</th><th>Единиц</th><th>Валюта</th><th>Курс</th></tr>
<tr><td>036</td><td>AUD</td><td>1</td><td>Австралийский доллар</td><td>58,9901</td></tr>
<tr><td>972</td><td>TJS</td><td>10</td><td>Сомони</td><td>91,4221</td></tr>
<tr><td>плохая</td><td>строка</td></tr>
</table>
"""

NBT_HTML = """
<table>
<tr class="sortTRnbt"><td>10</td><td>840</td><td>
        1
    </td><td>Доллар США</td><td>9.2350</td></tr>
<tr class="sortTRnbt"><td>12</td><td>810</td><td></td><td>Российский рубль</td><td>0.1093</td></tr>
</table>
"""


def test_parse_cbr():
    assert parse_page("cbr", CBR_HTML, DAY) == [
        {"Дата": DAY, "Код ISO": "036", "Название ISO": "AUD", "Единица": 1, "Валюта": "Австралийский доллар", "Курс": 58.9901},
        {"Дата": DAY, "Код ISO": "972", "Название ISO": "TJS", "Единица": 10, "Валюта": "Сомони", "Курс": 91.4221},
    ]


def test_parse_nbt_spaces_and_empty_units():
    records = parse_page("nbt", NBT_HTML, DAY)
    assert [(r["Код ISO"], r["Единица"], r["Курс"]) for r in records] == [("840", 1, 9.235), ("810", 1, 0.1093)]


def usd(day, rate):
    return {"Дата": day, "Код ISO": "840", "Единица": 1, "Валюта": "Доллар США", "Курс": rate}


def test_save_rates_keeps_newest_value_without_float32_loss(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    save_rates("nbt", pd.DataFrame([usd(DAY, 9.0)]))
    save_rates("nbt", pd.DataFrame([usd(DAY, 42.0901)]))

    rates = load_rates("nbt")
    assert len(rates) == 1
    assert rates["Курс"].iloc[0] == 42.0901


def rates_table(currency, units_and_rates):
    return pd.DataFrame({
        "Дата": pd.date_range("2011-01-01", periods=len(units_and_rates)),
        "Валюта": currency,
        "Единица": [units for units, _ in units_and_rates],
        "Курс": [rate for _, rate in units_and_rates],
    })


def test_currency_rate_divides_by_units():
    rates = rates_table("Сомони", [(1, 9.0), (10, 91.0), (10, 92.0)])
    table = currency_rate(rates, "Сомони", "Сомони в рублях")
    assert table["Сомони в рублях"].tolist() == [9.0, 9.1, 9.2]


def test_currency_rate_fixes_wrong_units():
    # 10 рублей = 1.46 сомони, но в один день источник дал курс за 1 рубль при единице 10.
    rates = rates_table("Российский рубль", [(10, 1.46)] * 5 + [(10, 0.147)] + [(10, 1.48)] * 5)
    table = currency_rate(rates, "Российский рубль", "RUB")
    assert table["RUB"].tolist() == [0.146] * 5 + [0.147] + [0.148] * 5


def test_update_rates_downloads_only_missing_days(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    monkeypatch.setattr(config, "BATCH_SIZE", 2)
    requested = []

    def fake_download_day(source, day):
        requested.append(day)
        if day.day == 3:  # имитируем ошибку сети
            return []
        return [usd(day, 9.0)]

    monkeypatch.setattr(download, "download_day", fake_download_day)

    download.update_rates("nbt", start="2026-09-01", end="2026-09-05")
    assert date(2026, 9, 3) not in set(load_rates("nbt")["Дата"].dt.date)

    requested.clear()
    download.update_rates("nbt", start="2026-09-01", end="2026-09-05")
    assert requested == [date(2026, 9, 3)]  # повторно качается только неудачный день

    requested.clear()
    download.update_rates("nbt", end="2026-09-07")
    assert sorted(requested) == [date(2026, 9, 6), date(2026, 9, 7)]  # продолжает после последней даты
