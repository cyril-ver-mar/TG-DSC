# Журнал кита

Формат записи: **дата · проект-источник · профиль · что изменено (файлы)**. Новые записи — сверху; пишет навык `harvest-project-decisions` только после «да» пользователя. Версия кита = дата последней записи. Даты старых записей восстановлены по именам папок/датам файлов (пометка «по файлам»).

## 2026-12-13 · дополнение: SQL-миграции IChNM_reactants и списки коммитов · database-website, 3d-viewer-app, viewer-wordpress-site
- **database-website**: добавлен `templates/schema/` — обезличенный шаблон схемы по `supabase/migrations/0001–0007` и `maintenance.sql` (`0001_init`, `0002_keepalive`, `0003_grants`, `0004_anon_revoke`, `0005_short_codes`, `maintenance.sql`, `README.md`); `reagents`→`items`, `containers`→`units`, химические колонки убраны; миграция посуды `0005_glassware.sql` не включена (стартовый список лаборатории). Синтаксис проверен на Postgres (PGlite), файлы выполняются повторно.
- `02-architecture.md`: раздел «Модель данных» переписан по реальной схеме (таблицы, функции прав, RLS + force, роли БД). `05-data-ops.md`: таблица миграций по порядку, подробности стирания из `maintenance.sql`, `record_keepalive`.
- По спискам коммитов добавлены даты и «почему» к ключевым решениям: `3d-viewer-app/PROFILE.md` (два задания Pages 2026-11-22, кэш `?fig=` 2026-11-23, скрытые разделы 2026-11-26, импорт Maestro, учебник, тёмная тема), `04-pitfalls.md` (память 3Dmol 2026-11-17); `database-website/PROFILE.md` (Google Таблица → Supabase+Vercel → Netlify; grants 2026-12-01; пароль/Google, anon revoke 2026-12-11; QR 2026-12-12); `viewer-wordpress-site/PROFILE.md` (порядок тикетов 2026-12-11).
- Убраны пометки «истории git нет / миграций нет» в PROFILE трёх профилей.

## 2026-12-13 · проекты: pdb-viewer, Supramolecular_site, IChNM_reactants · новые профили 3d-viewer-app, viewer-wordpress-site, database-website
- **3d-viewer-app** ← pdb-viewer (README, `tools/`, `pages.yml`, `assets/3dmol-direct.js`): статический просмотрщик на GitHub Pages; `01–05` + шаблоны (workflow, stamp-assets, 3dmol-direct, пример записи каталога, правило Cursor, шаблон headless-проверки).
- **viewer-wordpress-site** ← Supramolecular_site (DECISIONS, CONTEXT, спека, 13 тикетов, плагин, скрипты): просмотрщик внутри WordPress-платформы учебников; гипотеза «вариант pdb-viewer» подтверждена частично (вендорит его папку без правок, но это отдельная платформа). `01–05` + шаблоны (compose/скрипты без прошитых паролей, тест побайтного равенства, лицензии, заготовка DECISIONS). Общее с просмотрщиком — ссылкой на `3d-viewer-app`.
- **database-website** ← IChNM_reactants (README, спеки, `netlify.toml`, workflows, `lib/`, `test/`): Next.js + Supabase + Netlify; `01–07` + шаблоны (env, netlify.toml, keepalive/test workflows, rate-limit, заголовки, ключи Supabase, SQL первого админа, шаблон спеки, шаблон импорта).
- `profiles/org-website/PROFILE.md`: раздел «Смежные профили» (ссылки на два новых).
- Не перенесено (намеренно): секреты и пароли разработки (заменены `.env`), каталог данных реактивов `data/*.csv`, `legacy/` (Apps Script), массивные данные структур/учебника, снимки и `samples/`, `._*`-файлы macOS.
- Пробелы источников (на момент первой записи): не было истории git и SQL-миграций Supabase; в pdb-viewer и IChNM_reactants нет DECISIONS/AGENTS/.cursor — решения восстановлены из README, спек, тестов и комментариев.

## 2026-12-13 · перестройка кита (без проекта-источника) · все профили
- Пять разрозненных папок собраны в один кит: `core/` + `profiles/{streamlit-app,jupyter,org-website,_template}` + индекс `README.md`.
- **streamlit-app** ← «AI-deployment (23_08)» целиком (надмножество «AI-deploy (05_08)» и «AI-deployment - first», которые побайтно равны друг другу). Пути `docs/AI-deployment/` → `docs/jumpstart/`; `AGENTS.md` без шага «переместить кит»; `README.md` → `PROFILE.md`; `SKILLS_GUIDE.md` очищен от несуществующих навыков; в индекс плейбуков добавлена строка 14; личный путь в `EXAMPLES/microscopy/README.md` заменён на имя репозитория. Добавлено `reference/instruction-streamlit-{ru,en}.md` (из .docx 05.08.2026).
- **jupyter** ← «Общая инструкция для программ в Юпитере 05.08.2026.docx», «ОСНОВЫ ДЛЯ ПРОГРАММЫ.docx» (→ `prompt-header.md`), instruction.html (→ `examples/virtual-synthesis-project-description.md`).
- **org-website** ← «Сайт — jumpstart (08_10)»; `IZMENENIYA.md` перенесён в этот журнал; путь `docs/sayt-jumpstart/` → `docs/jumpstart/`.
- **core** ← «set up AI-agent from scratch.md», `AI-agent-bootstrap/GITHUB_CLI_SETUP.md`, `CURSOR/rules` (project-decisions, code-complete — обобщены), AGENTS-паттерн сайтового набора. Новое: `START.md`, `AGENTS.template.md`, шаблон DECISIONS с колонкой «в кит?», правило-напоминание.
- Не перенесено (намеренно): снимок личных навыков `AI-agent-bootstrap/personal-skills/` (1+ МБ, дубль библиотеки навыков), `official-meta-skills` (ставится `streamlit skills --global -y`), скрипты `restore/sync-from-machine.sh`, `MANIFEST.json`, `__pycache__`, `._*`-файлы macOS.

## 2026-10-29 · проект: сайт института · профиль org-website
- Добавлен `15-arhitektura.md`: три слоя, показ страницы, стартовый файл против живых записей, связи экран ↔ запись ↔ меню ↔ кнопка ↔ поиск.
- В `06`, `12`, `13`, `14` коротко дописано то же правило (закрытая запись не возвращает старый список; кнопка на закрытую страницу не показывается; поиск на «не найдена» — тот же, что в шапке).
- `README.md` и `AGENTS.md` набора указывают на файл 15. (Из `IZMENENIYA.md`.)

## 2026-10-08 · проект: сайт института · профиль org-website (по файлам)
- Создан набор «Сайт — jumpstart (08_10)»: `AGENTS.md`, `01–14`, `primer-instituta.md`.

## 2026-08-23 · проект: XPS-Deconv 1.0.7 · профиль streamlit-app
- Добавлено: `EXAMPLES/spectroscopy/xps_deconv_harvest.md` (гигиена мульти-спектров, экспорт matplotlib, подписи BE пиков, чистка runtime-зависимостей, i18n легенд); плейбук 11 §8–§10.
- Изменено: плейбуки 07 (i18n графиков), 08 (тесты экспорта, `OBSOLETE_PIP_PACKAGES`), 11, 14 (типизированные ошибки проверки обновлений); `DEPLOY_CHECKLIST` (C6b, C6c, F1, G4); правило `scientific-plots.EXAMPLE.mdc`; `ARCHITECTURE.md` §5b; README примеров.

## 2026-08-23 · проект: Quanta · профиль streamlit-app
- Добавлено: плейбук 14 (тонкий GitHub-исходник + сохранение SECRETS/data/venv при обновлении из приложения), `EXAMPLES/chemistry/gaussian_dscf_xps.md` (ΔSCF XPS), `KIT_CHANGELOG` (теперь этот журнал).
- Изменено: `DEPLOY_CHECKLIST` (I6, I7, F1), плейбуки 13, 06 (файл `SECRETS` в корне приложения), 08; `gitignore.example` (standalone/, .cursor/, docs/jumpstart/); примеры chemistry.
- В тот же день (по файлам): добавлены плейбуки 11–13, PROMPTS/, EXAMPLES/microscopy (TEM Analyser), шаблоны standalone-сборки, VERSION/CHANGELOG-шаблоны.

## 2026-08-17 · без проекта · core
- (по файлам) «AI-agent-bootstrap» + «set up AI-agent from scratch.md»: архив личных навыков и инструкция для новой машины (манифест обновлялся до 2026-11-12). Заменено `core/agent-environment-setup.md`.

## 2026-08-07 · проект не указан · профиль streamlit-app (по файлам)
- «AI-deploy (05_08)» = «AI-deployment - first»: первое поколение — 5 слоёв, 10 плейбуков, правила, шаблоны, чек-лист A–H.

## 2026-08-05 · общие инструкции (по файлам)
- «Общая инструкция для программ в Стримлите / Юпитере 05.08.2026.docx» (+ английский вариант Streamlit): исходный материал, из которого выжат `ARCHITECTURE.md` первого поколения.

## 2026-06-23 · проект: Виртуальный синтез · профиль jupyter (по файлам)
- «ОСНОВЫ ДЛЯ ПРОГРАММЫ.docx» (шапка-промпт для чата) и instruction.html (описание продукта).
