# Решения проекта — TG-DSC Analyzer

**Обновлено:** 2026-12-23 · **профиль:** streamlit-app · **версия кита:** 2026-12-13  
**App display name:** TG-DSC Analyzer  
**Version:** see root `VERSION` (semver). Git tags: `vMAJOR.MINOR.PATCH`.

## Запертые решения

| ID | Тема | Решение | Почему | Статус | В кит? |
|----|------|---------|--------|--------|--------|
| P1 | Язык UI | Только русский, без переключателя | Запрос владельца | v1 | нет |
| P2 | Архитектура | 5 слоёв `utils → core → db → services → ui` | Кит + XPS_deconv | v1 | profile:streamlit-app |
| P3 | Вход | ASCII NETZSCH STA 449F3 | Реальные файлы лаборатории | v1 | нет |
| P4 | Крупный шаг T | Предупреждение при медиане ΔT > 2 °C, точки не подменять | Честность данных | v1 | нет |
| P5 | Энтальпия | ΔH = ∫(y−y_base) dt, время в секундах → Дж/г | мВт·с/мг = Дж/г | v1 | нет |
| P6 | Некалиброванная ДТА | При Sensit.=1 / SENSZERO площадь в мкВ·с/мг; S или S(T) для Дж/г | Файлы без калибровки | v1 | нет |
| P7 | EXO | Знак из `#EXO` + ручной переключатель экзо вверх/вниз | Согласование с Proteus | v1 | нет |
| P8 | Базовая линия | linear, polynomial, AsLS, SNIP, rolling median, tangential, spline, Bezier; без Shirley/Tougaard | Термоанализ, не РФЭС | v1 | нет |
| P9 | Preview → Apply | Предпросмотр не перезаписывает данные | XPS_deconv UX | v1 | profile:streamlit-app |
| P10 | Интегрирование | Касательные Proteus для пиков ДСК и ступеней ТГ | Привычный лабораторный метод | v1 | нет |
| P11 | Деконволюция | lmfit: Gauss, Lorentz, Voigt, PseudoVoigt, Fraser–Suzuki; ДТГ и ДСК | Стадии разложения | v1 | нет |
| P12 | Хранение | SQLite индекс + JSON сессии | Как XPS_deconv | v1 | нет |
| P13 | Экспорт графиков | Matplotlib Agg PNG/TIFF/SVG, не Kaleido | Стабильность без Chrome | v1 | profile:streamlit-app |
| P14 | Таблицы | CSV и Excel `.xlsx` | Научный экспорт | v1 | нет |
| P15 | Секреты | Не требуются | Локальный анализ файлов | v1 | нет |
| P16 | Данные | `data/`, `exports/`, `*.db` в `.gitignore` | Локальные результаты | v1 | нет |
| P17 | Python | 3.11 предпочтителен; в этой среде сборки доступен 3.12 | Кит vs облачная ВМ | v1 | нет |
| P18 | Упаковка | install/run scripts; freeze отложен | builds-deferred | v1 | profile:streamlit-app |
| P19 | Страницы | Главная, Импорт, Графики, Базовая линия, Интегрирование, Деконволюция, Сессии и экспорт, Документация | Multipage через `st.navigation` и `app_pages/`, русские названия пунктов | v1 | нет |
| P20 | UI | График сверху, настройки в свёрнутом блоке; метрики и таблицы, без сырого JSON | XPS_deconv | v1 | нет |
| P21 | Диагностика | Касательные, онсет/эндсет, площадь и Δm рисуются на Plotly и в экспорте Matplotlib | Как NETZSCH Proteus | v1 | нет |
| P22 | Предобработка | Вычитание холостого опыта и нормировка ТГ — Preview → Apply, исходник не портится | Buoyancy в sample_Ag_PVT | v1 | нет |
| P23 | Стадии | Автопосев пиков, остаток, проекция границ ДТГ ↔ ДСК | Сводка стадий | v1 | нет |
| P24 | Отчёт | Двухосевой Matplotlib и Excel из 4 листов | Публикация | v1 | нет |

## Ответы на вопросы профиля (запись при старте)

Решения уже были заперты в задании на v1; чек-лист закрыт по этому заданию, без повторного опроса.

| ID | Выбор | Заметки |
|----|-------|---------|
| A1 | `/workspace` (репозиторий `cyril-ver-mar/TG-DSC`) | git root = папка проекта |
| A2 | TG-DSC Analyzer | |
| A3 | 3.11 preferred / 3.12 in this VM | RDKit не используется |
| A4 | yes | multipage |
| A5 | yes | репозиторий уже был |
| A6 | yes | remote уже есть |
| B1 | yes | 5 слоёв |
| B2 | later | живая Instruction после стабилизации v1 |
| B3 | yes | |
| C1–C4 | yes | session_state, pending keys, soft cancel |
| C5 | no switcher | только русский; строки в `src/utils/i18n.py` |
| C6 / C6b / C6c | yes | Plotly workspace, Matplotlib export |
| D1 | yes | SQLite + JSON |
| D2 | yes | backup before delete |
| D3 | later | таблицы малы |
| E1 | n/a | секретов нет |
| E2 | yes | venv, data, exports, *.db |
| E3 | yes | `data/sessions/` |
| E4 | console + `data/logs/tg_dsc.log` | |
| F1 | yes | pytest |
| F2 | later | |
| F3 | yes | этот файл |
| F4 | yes | packaging deferred |
| F5 | yes | VERSION + CHANGELOG |
| G1 | no | не RDKit |
| G4 | yes | curve UX |
| H1 / H4 | yes | rules installed |
| I3–I7 | later | standalone deferred |

## Версионирование и публикация

| Тема | Решение |
|------|---------|
| Репозиторий | `cyril-ver-mar/TG-DSC` |
| Ветка по умолчанию | `main` |
| Версия | корневой VERSION, тег vX.Y.Z, CHANGELOG.md |

## Джампстарт-кит

| Дата | Событие |
|------|---------|
| 2026-12-23 | кит скопирован (профиль streamlit-app, версия 2026-12-13) |
