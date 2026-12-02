"""Разбор HTML-страниц с курсами валют."""

from bs4 import BeautifulSoup


def parse_page(source, html, day):
    """Возвращает список курсов со страницы за день day."""
    soup = BeautifulSoup(html, "html.parser")

    if source == "cbr":
        rows = soup.select("table.data tr")
        parse_row = parse_cbr_row
    else:
        rows = soup.select("tr.sortTRnbt")
        parse_row = parse_nbt_row

    records = []
    for row in rows:
        cells = [td.get_text(strip=True) for td in row.find_all("td")]
        if not cells:  # строка заголовка: в ней <th>, а не <td>
            continue
        try:
            records.append(parse_row(cells, day))
        except ValueError:
            print(f"  {source} {day}: пропущена непонятная строка {cells}")
    return records


def parse_cbr_row(cells, day):
    # Цифр. код | Букв. код | Единиц | Валюта | Курс
    code, letters, units, currency, rate = cells
    return {
        "Дата": day,
        "Код ISO": code,
        "Название ISO": letters,
        "Единица": to_int(units),
        "Валюта": currency,
        "Курс": to_float(rate),
    }


def parse_nbt_row(cells, day):
    # № | Цифр. код | Единиц | Валюта | Курс
    _, code, units, currency, rate = cells
    return {
        "Дата": day,
        "Код ISO": code,
        "Единица": to_int(units),
        "Валюта": currency,
        "Курс": to_float(rate),
    }


def to_int(text):
    # На старых страницах ячейка «Единиц» бывает пустой, это значит 1.
    return int(text) if text else 1


def to_float(text):
    # ЦБ пишет «58,9901», НБТ пишет «9.2350».
    return float(text.replace(" ", "").replace(",", "."))
