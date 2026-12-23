# TG-DSC Analyzer

Анализ кривых ТГ/ДТГ/ДСК (ДТА) из ASCII-экспорта NETZSCH STA 449F3: импорт, базовая линия, интегрирование пиков и ступеней, деконволюция стадий, сессии и экспорт.

Интерфейс только на русском. Слои: `utils → core → db → services → ui`.

## Установка и запуск

```bash
./install.sh    # venv + зависимости
./run.sh        # Streamlit → http://localhost:8501
```

Windows: `install.bat` / `run.bat`.

Тесты:

```bash
./venv/bin/python -m pytest tests/ -q
```

Секреты не требуются. Локальные данные: `data/`, экспорт: `exports/` (в git не попадают).

## Agent / architecture kit

See [docs/jumpstart/](docs/jumpstart/) — deploy checklist and Streamlit playbooks.

Решения продукта: [docs/DECISIONS.md](docs/DECISIONS.md). Руководство пользователя: [docs/USER_GUIDE_ru.md](docs/USER_GUIDE_ru.md).
