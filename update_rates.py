"""Докачать новые курсы и обновить Excel-файлы.

    python update_rates.py         # оба источника
    python update_rates.py cbr     # только ЦБ РФ
    python update_rates.py nbt     # только НБ Таджикистана
"""

import sys

from currency_parser import SOURCES, export_to_excel, update_rates

sources = sys.argv[1:] or list(SOURCES)

for source in sources:
    if source not in SOURCES:
        sys.exit(f"Неизвестный источник {source!r}. Доступны: {', '.join(SOURCES)}")

for source in sources:
    update_rates(source)
    export_to_excel(source)
