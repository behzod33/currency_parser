"""Настройки: пути, адреса сайтов и какие валюты выгружать в Excel."""

from pathlib import Path

# Корень проекта. Пути считаются от него, поэтому код работает и из папки notebooks.
ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "DATA"  # вся история курсов: один parquet-файл на источник
EXCEL_DIR = ROOT / "ARCHIVE_DATA"  # Excel-файлы с курсами отдельных валют

EXCEL_SINCE = "2001-01-01"  # с какой даты выгружать курсы в Excel

BATCH_SIZE = 30  # сколько дней скачивать между сохранениями
MAX_WORKERS = 10  # сколько страниц скачивать одновременно
TIMEOUT = 30  # секунд на один запрос
RETRIES = 3  # попыток скачать одну страницу

# Из корпоративной сети сертификаты cbr.ru и nbt.tj не проходят проверку, поэтому SSL выключен.
# Чтобы включить проверку, укажите путь к корпоративному сертификату, например "C:/certs/ca.pem".
VERIFY_SSL = False

SOURCES = {
    "cbr": {
        "name": "ЦБ РФ",
        "url": "https://www.cbr.ru/currency_base/daily/?UniDbQuery.Posted=True&UniDbQuery.To={date}",
        "first_date": "1992-07-01",
        "columns": ["Дата", "Код ISO", "Название ISO", "Единица", "Валюта", "Курс"],
        # валюта на сайте: (название столбца в Excel, имя файла)
        "excel": {
            "Сомони": ("Сомони в рублях", "tjk_somoni_cbr.xlsx"),
            "Доллар США": ("Доллар США в рублях", "usa_dollar_cbr.xlsx"),
        },
    },
    "nbt": {
        "name": "НБ Таджикистана",
        "url": "https://nbt.tj/ru/kurs/kurs.php?date={date}",
        "first_date": "2001-01-01",
        "columns": ["Дата", "Код ISO", "Единица", "Валюта", "Курс"],
        "excel": {
            "Российский рубль": ("Российский рубль в сомони", "rus_ruble_nbt.xlsx"),
            "Доллар США": ("Доллар США в сомони", "usa_dollar_nbt.xlsx"),
        },
    },
}


def data_file(source):
    """Путь к parquet-файлу с историей курсов источника ("cbr" или "nbt")."""
    return DATA_DIR / f"currency_rates_{source}.parquet"
