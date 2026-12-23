"""Russian-only UI strings (Layer 1)."""

from __future__ import annotations

DEFAULT_LANG = "ru"

STRINGS: dict[str, str] = {
    "app_name": "TG-DSC Analyzer",
    "app_tagline": "ТГ / ДТГ / ДСК (ДТА): импорт NETZSCH, базовая линия, интегрирование, деконволюция.",
    "nav_home": "Главная",
    "nav_import": "Импорт",
    "nav_plots": "Графики",
    "nav_baseline": "Базовая линия",
    "nav_integrate": "Интегрирование",
    "nav_fit": "Деконволюция",
    "nav_sessions": "Сессии и экспорт",
    "nav_docs": "Документация",
    "need_sample": "Сначала загрузите хотя бы один файл NETZSCH на странице «Импорт».",
    "active_sample": "Активный образец",
    "preview": "Предпросмотр",
    "apply": "Применить",
    "clear_preview": "Сбросить предпросмотр",
    "preview_caption": "Показан предпросмотр. Кривые ещё не записаны — нажмите «Применить».",
    "applied_caption": "Показаны применённые кривые.",
    "coarse_warning": (
        "Шаг по температуре крупный (медиана ΔT = {dt:.2f} °C > 2 °C). "
        "Точки оставлены как в файле, без интерполяции. "
        "Онсет, энтальпия и подгонка на такой сетке менее надёжны."
    ),
    "export_graph": "Экспорт графика",
    "export_format": "Формат",
    "export_width_in": "Ширина, дюйм",
    "export_height_in": "Высота, дюйм",
    "export_dpi": "Разрешение, dpi",
    "export_prepare": "Подготовить файл",
    "export_download": "Скачать график",
    "export_ready": "Файл готов ({n} байт).",
    "export_failed": "Не удалось экспортировать график: {err}",
    "trace_tg": "ТГ",
    "trace_dtg": "ДТГ",
    "trace_dsc": "ДСК/ДТА",
    "trace_baseline": "Базовая линия",
    "trace_corrected": "После вычитания",
    "trace_preview": "Предпросмотр",
    "trace_fit": "Сумма пиков",
    "plot_x_temp": "Температура, °C",
    "plot_x_time": "Время, мин",
    "cancel_fit": "Запросить остановку подгонки",
    "fit_cancelled": "Подгонка остановлена.",
}


def t(key: str, **fmt: object) -> str:
    text = STRINGS.get(key, key)
    if fmt:
        return text.format(**fmt)
    return text
