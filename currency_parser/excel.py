"""Курс отдельной валюты по датам и выгрузка в Excel."""

from . import config
from .storage import load_rates


def currency_rate(rates, currency, column, since=config.EXCEL_SINCE):
    """Курс за 1 единицу валюты по датам: таблица с индексом «Дата» и одним столбцом column."""
    rows = rates[(rates["Валюта"] == currency) & (rates["Дата"] >= since)]
    rows = rows.drop_duplicates(subset="Дата", keep="last").set_index("Дата").sort_index()

    # На сайте курс указан за «Единица» штук валюты: например, 91.42 рубля за 10 сомони.
    rate = (rows["Курс"] / rows["Единица"]).rename(column)
    rate = fix_unit_errors(rate)
    return rate.round(4).to_frame()


def fix_unit_errors(rate):
    """Исправляет дни, когда источник указал неверную «Единицу».

    Например, НБТ 04.05.2011: единица 10, а курс указан за 1 рубль, и курс получается в 10 раз меньше.
    Настоящий курс за день в 10 раз не меняется, поэтому сравниваем с медианой соседних двух месяцев.
    """
    typical = rate.rolling(61, center=True, min_periods=1).median()
    ratio = rate / typical

    rate = rate.copy()
    rate[ratio > 5] /= 10
    rate[ratio < 0.2] *= 10

    wrong_days = rate.index[(ratio > 5) | (ratio < 0.2)]
    if len(wrong_days) > 0:
        print(f"  {rate.name}: исправлена единица на датах {list(wrong_days.date)}")
    return rate


def export_to_excel(source):
    """Сохраняет в Excel курсы валют, перечисленных в config.SOURCES[source]["excel"]."""
    rates = load_rates(source)
    config.EXCEL_DIR.mkdir(parents=True, exist_ok=True)

    for currency, (column, filename) in config.SOURCES[source]["excel"].items():
        table = currency_rate(rates, currency, column)
        path = config.EXCEL_DIR / filename
        table.to_excel(path)
        print(f"  {path.name}: {len(table)} дней, {table.index[0].date()} — {table.index[-1].date()}")
