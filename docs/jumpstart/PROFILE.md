# Профиль: streamlit-app

**id:** `streamlit-app` · **источник:** поколения «AI-deploy (05_08)» → «AI-deployment (23_08)» + инструкция «Общая инструкция для программ в Стримлите 05.08.2026».
**Когда брать:** новое Streamlit-приложение (химия, спектроскопия, микроскопия, любой научный анализ) под Cursor / Grok Build.
**Не брать:** сайты организаций (`org-website`), блокноты Jupyter (`jupyter`).

## Читать по порядку (только это, остальное — по «да» в чек-листе)

1. `AGENTS.md` — порядок развёртывания.
2. `DEPLOY_CHECKLIST.md` — задать пользователю **все** вопросы (да / нет / позже), ответы записать в `docs/DECISIONS.md`.
3. `ARCHITECTURE.md` — 5 слоёв, запуск, список do/don't для ИИ.
4. По «да»: `TASK_PLAYBOOKS/NN_*.md` (индекс — `TASK_PLAYBOOKS/README.md`).
5. По G-пунктам чек-листа: `EXAMPLES/chemistry/` (G1), `EXAMPLES/microscopy/` (G3), `EXAMPLES/spectroscopy/` + плейбук 11 (G4).
6. Справочно, не обязательно: `reference/instruction-streamlit-ru.md` (длинная исходная инструкция, 17 разделов; раздел 17 — системный промпт для ИИ).

## Что ставить в проект

| Откуда | Куда | Условие |
|---|---|---|
| `CURSOR/rules/*.mdc` (architecture, code-complete, oop-streamlit, data-protection, project-decisions) | `.cursor/rules/` | H1 = да; инструкция — `CURSOR/HOW_TO_INSTALL_RULES.md` |
| `chemistry.EXAMPLE.mdc` | `.cursor/rules/chemistry.mdc` | G1 = да |
| `scientific-plots.EXAMPLE.mdc` | `.cursor/rules/scientific-plots.mdc` | C6 / G4 = да |
| `TEMPLATES/*` | корень проекта (app.py, pages/, src/…, gitignore.example → .gitignore) | по чек-листу |
| `TEMPLATES/scripts/*.template`, `standalone_version/` | `scripts/`, `standalone_version/` | I3–I7 = да |
| `PROMPTS/*` | вставить в чат | публикация на GitHub / standalone |

Правило-напоминание о джампстарте (`core/rules/jumpstart-harvest-reminder.mdc`) ставится всегда — см. `core/START.md`.

## Куда класть НОВОЕ при «обновить решения» (карта для harvest)

| Что обнаружили | Куда в этом профиле |
|---|---|
| Общая Streamlit/UX/git-привычка | `TASK_PLAYBOOKS/` (новый или дополненный плейбук), `ARCHITECTURE.md` (do/don't), `CURSOR/rules/` |
| Доменный паттерн (XPS, TEM, Gaussian, новый домен) | `EXAMPLES/<домен>/` + строка в G-разделе `DEPLOY_CHECKLIST.md` |
| «Всегда делай X на новых приложениях» | новая строка `DEPLOY_CHECKLIST.md` + при необходимости правило |
| Новый скелет файла | `TEMPLATES/` |
| Вставляемый промпт | `PROMPTS/` |
| Константа/формула одного продукта (284.3 эВ, статья) | **не сюда** — остаётся в `docs/DECISIONS.md` того проекта |
| Что-то применимое и к сайтам/Jupyter | кандидат в `core/` — спросить пользователя |

После правки: строка в `CHANGELOG.md` кита (профиль `streamlit-app`, дата, проект-источник); индексные таблицы `README.md` профиля/плейбуков обновить.

## Зафиксированные решения профиля (из источников, не выдуманы)

- Слои: `ui → services → db → core → utils` (импорт только вниз); домен без Streamlit и SQL.
- Python **3.11** по умолчанию (RDKit/abTEM/ASE-стеки).
- Запуск scripts-first: `install.sh/.bat` + `run.sh/.bat` (+ `launch.py`); упаковка (PyInstaller и т.п.) отложена.
- Секреты и локальные данные — **всегда спрашивать** (E1–E4); варианты: `.streamlit/secrets.toml` или корневой файл `SECRETS` (тогда он в списке «сохранять при обновлении»).
- Бэкап перед разрушающими записями; мягкая отмена для задач > ~20 с; `session_state` инициализируется в точке входа; виджет-ключи только через `_pending`.
- Научные графики: сохранять диапазоны осей при инверсии, Preview ≠ Apply, таблицы вместо JSON; экспорт растра через matplotlib, не Kaleido.
- Публикация: корневой `VERSION` + тег `vX.Y.Z` + `CHANGELOG.md`; «тонкий» GitHub (standalone/ не в git, zip в Releases); обновление из приложения сохраняет `SECRETS`, `data/`, `venv/`.
- Дефолт ИИ-ассистента: ничего не коммитить без просьбы; не предполагать химию/SQLite/двуязычие без подтверждения.

## Конфликты поколений и источников

- «05_08» и «first» — **побайтно одинаковы**; «23_08» — надмножество (только добавления, противоречий нет).
- Инструкция (docx 05.08) говорит «секреты в `.streamlit/secrets.toml`» как данность; кит 23_08 — «спросить, вариант ещё `SECRETS`». **Побеждает кит 23_08.**
- `TASK_PLAYBOOKS/README.md` 23_08 не перечислял плейбук 14 — исправлено при сборке.

## Пробелы (в источниках нет — не придумывал)

- Нет профиль-специфичного правила для Streamlit AppTest/Playwright (в SKILLS_GUIDE упоминался несуществующий навык `streamlit-webapp-testing`).
- Нет плейбука про экспорт Excel/PDF (есть навык `scientific-exports`, но не плейбук).
- Решения из проектов позже XPS-Deconv 1.0.7 / Quanta (23.08.2026) ещё не собраны: Virtual Screening/Synthesis, TEM Analyser — только то, что попало в EXAMPLES раньше.

## Эталонные проекты

Virtual Screening, XPS-Deconv (`cyril-ver-mar/XPS_deconv`), TEM Analyser (`TEM_imaging`), Quanta (Gaussian ΔSCF XPS).
