"""Курсы валют ЦБ РФ ("cbr") и Национального банка Таджикистана ("nbt")."""

from .config import SOURCES
from .download import update_rates
from .excel import currency_rate, export_to_excel
from .storage import load_rates
