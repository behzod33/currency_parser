# Currency Parser — техническое руководство

Краткое описание проекта — в [README.md](README.md).

Курсы валют ЦБ РФ (`cbr`, с 1992 года) и Национального банка Таджикистана (`nbt`, с 2001 года).

## Установка

```bash
pip install -r requirements.txt
```

## Обновить курсы

```bash
python update_rates.py         # оба источника
python update_rates.py cbr     # только ЦБ РФ
python update_rates.py nbt     # только НБ Таджикистана
```

Скрипт докачивает дни после последней сохранённой даты и заново сохраняет Excel-файлы.
Если загрузка прервалась, запустите скрипт ещё раз: уже скачанные дни не качаются повторно.

То же самое, а также просмотр данных и графики есть в ноутбуках `notebooks/currency_cbr_parser.ipynb`
и `notebooks/currency_nbt_parser.ipynb`.

## Где лежат данные

| Файл | Что внутри |
|---|---|
| `DATA/currency_rates_cbr.parquet` | все курсы ЦБ РФ по всем валютам |
| `DATA/currency_rates_nbt.parquet` | все курсы НБТ по всем валютам |
| `ARCHIVE_DATA/tjk_somoni_cbr.xlsx` | сомони в рублях |
| `ARCHIVE_DATA/usa_dollar_cbr.xlsx` | доллар США в рублях |
| `ARCHIVE_DATA/rus_ruble_nbt.xlsx` | российский рубль в сомони |
| `ARCHIVE_DATA/usa_dollar_nbt.xlsx` | доллар США в сомони |

В Excel курс указан за 1 единицу валюты, начиная с 2001-01-01.

## Код

```
update_rates.py            запуск обновления
currency_parser/
    config.py              настройки: пути, адреса сайтов, валюты для Excel
    parsing.py             разбор HTML-страниц
    download.py            скачивание и докачка новых дней
    storage.py             чтение и запись parquet
    excel.py               курс одной валюты и выгрузка в Excel
tests/                     тесты без интернета: python -m pytest
```

Чтобы выгружать в Excel ещё одну валюту, добавьте её в `"excel"` нужного источника в `config.py`.

Проверка SSL выключена (`VERIFY_SSL` в `config.py`): из корпоративной сети сертификаты cbr.ru и nbt.tj
её не проходят.
