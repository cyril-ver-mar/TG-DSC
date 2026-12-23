# Skills guide — какие навыки использовать в Streamlit-проекте

Навыки — личные (`~/.cursor/skills/<name>/SKILL.md`, синхронизируются в облако Grok Build) или проектные (`<repo>/.cursor/skills/`). Если задача подходит под описание навыка — сначала прочитать его.

| Навык | Когда |
|---|---|
| `project-jumpstart` | Новый репозиторий: выбрать профиль, скопировать кит, git, .gitignore, venv |
| `grilling` / `clarify-algorithm` | Перед нетривиальными функциями и пайплайнами |
| `capture-project-decisions` | Пользователь зафиксировал выбор → `docs/DECISIONS.md` + правила |
| `harvest-project-decisions` | Цикл разработки закончен → предложить обновить кит (только после «да») |
| `code-complete-principles` | Проектирование модулей, имена, ошибки |
| `polish-pipeline` | Много мелких багов → фазы полировки |
| `developer-hygiene-reminders` | После заметного прогресса: коммит / venv / секреты (не надоедать) |
| `streamlit-chemistry-app`, `sqlite-chemistry-db`, `vendor-third-party` | Химия / RDKit, SQLite-библиотеки, JSME/Ketcher/Marvin |
| `scientific-exports`, `scientific-frontend-design` | Экспорт CSV/Excel/PDF; сдержанный лабораторный UI |
| `standalone-distribution` | Сборка для конечных пользователей (плейбуки 13–14) |
| `improve-professional-english`, `programming-coaching` | Английский текст пользователя; пояснять «почему» при сложных паттернах |

Правила (`.cursor/rules`) — короткие всегда-включённые ограничения (~50 строк); навыки — пошаговые процедуры. Шаблоны правил ставить только после «да» в `DEPLOY_CHECKLIST.md` (раздел H).

Убрано из старого списка (навыков нет в наборе): `update-streamlit-instruction`, `review-skills-at-milestones`, `role-qa/backend/frontend/chemist`, `multi-role-orchestra`, `scientific-theme`, `streamlit-webapp-testing`.
