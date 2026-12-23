# AGENTS — TG-DSC Analyzer

Тип проекта: streamlit-app. Кит: `docs/jumpstart/` (ядро + профиль, копия из джампстарта 2026-12-13).

## Порядок работы агента
1. Прочитать `docs/jumpstart/core/START.md` и `docs/jumpstart/PROFILE.md`.
2. Запертые решения — в `docs/DECISIONS.md`. Если новая просьба противоречит им — остановиться и спросить.
3. Слои: `ui → services → db → core → utils`. В `core` нет Streamlit и SQL.
4. Интерфейс только на русском. Графики: сначала кривая, настройки в свёрнутом блоке ниже. Базовая линия: Preview → Apply.
5. Ничего не коммитить без просьбы пользователя (кроме облачного агента, которому это явно поручено). Секреты не требуются.
6. Цикл завершён → спросить один раз: «Обновить решения в папке джампстарта?» (`.cursor/rules/jumpstart-harvest-reminder.mdc`).

## Где что
- Решения: `docs/DECISIONS.md` · Словарь: `docs/CONTEXT.md` · Правила: `.cursor/rules/`
- Архитектура: `docs/ARCHITECTURE.md` · Руководство: `docs/USER_GUIDE_ru.md`
- Трекер задач: `docs/agents/issue-tracker.md`
