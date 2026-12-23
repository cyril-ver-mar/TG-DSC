# Новая машина: восстановить рабочее окружение ИИ-агента

Заменяет старые «set up AI-agent from scratch.md», папку `AI-agent-bootstrap/` (снимок навыков + скрипты синхронизации) и навык `archive-ai-agent-setup`.

## Что решено (сохранить)
1. Python-проекты — в `venv` проекта (для химии/Streamlit-стеков **3.11**).
2. Streamlit ставится в venv **каждого проекта**, а не только глобально.
3. Официальные навыки Streamlit ставятся **один раз глобально** и находят версию Streamlit по venv проекта: из любого проекта с установленным Streamlit — `streamlit skills --global -y` (ставит `~/.agents/skills/developing-with-streamlit`). Автоопределение ищет папку `.venv`; если проект использует `venv/` — `ln -s venv .venv` или активировать venv до запуска.
4. Длинные решения проекта — `docs/DECISIONS.md` + короткие `.cursor/rules/`.
5. Продукты для конечных пользователей поставляются отдельной папкой `standalone/` без ИИ- и dev-наборов (профиль `streamlit-app`, плейбуки 13–14).
6. В `.streamlit/config.toml` отключить телеметрию: `[browser] gatherUsageStats = false`, `[server] showEmailPrompt = false`.

## Порядок на новой машине
1. Установить Cursor (и Grok Build), войти.
2. Личные навыки: скопировать каталог навыков в `~/.cursor/skills/` (источник — архив навыков или репозиторий навыков; `~/.agents/skills` может быть ссылкой на ту же папку). Для облачных агентов Grok Build включить **Settings → Agents → Sync Skills for Cloud Agents**.
3. Кит джампстарта: скопировать/клонировать папку `kit/` в `~/Programming/!Исходные файлы для начала нового проекта/kit` (или задать `JUMPSTART_KIT`).
4. GitHub CLI — `github-cli-setup.md`.
5. Streamlit-навык — п. 3 выше.
6. Проверка: Cursor Settings → Skills показывает личные навыки; `python ~/.agents/skills/developing-with-streamlit/scripts/discover.py --project-dir <проект>` находит Streamlit проекта.

## Не хранить
`venv/`, секреты, пользовательские БД/экспорты, расшифровки чатов.
