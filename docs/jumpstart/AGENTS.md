# AGENTS — Streamlit app (профиль jumpstart-кита)

Ты — ИИ-агент. Этот профиль лежит в проекте как `docs/jumpstart/` (скопирован навыком `project-jumpstart`; общее ядро — `docs/jumpstart/core/START.md`). Следуй порядку ниже.

## 0. Проверка

- Кит уже в `docs/jumpstart/` — **не** переносить повторно. Если он лежит в корне проекта как отдельная папка — спросить, куда положить (по умолчанию `docs/jumpstart/`), переместить целиком.
- В `README.md` проекта добавить короткую ссылку:

```markdown
## Agent / architecture kit
See [docs/jumpstart/](docs/jumpstart/) — deploy checklist and Streamlit playbooks.
```

- Сам кит — документация; коммитить, только когда пользователь попросит. Секреты, `venv/` не коммитить.

## 1. Read before scaffolding

In order:

1. `DEPLOY_CHECKLIST.md` — **ask the user** every section (implement: yes / no / later)  
2. `ARCHITECTURE.md` — default layering, run pattern, **general AI checklist**  
3. `SKILLS_GUIDE.md` — which skills to invoke  
4. Relevant `TASK_PLAYBOOKS/*.md` for “yes” items (incl. `11_scientific_plots_ux.md` if C6/G4)  
5. `TEMPLATES/` for file shapes (including `Instruction_Streamlit_TEMPLATE.md`)  
6. `EXAMPLES/chemistry/` only if the project is chemistry / cheminformatics  
7. `EXAMPLES/microscopy/` if G3 = microscopy / TEM / imaging / simulation (see TEM Analyser patterns)  
8. For spectroscopy / curve apps, prefer playbook 11 patterns even when G1 = no 

Also run skill **`grilling`** (and `clarify-algorithm` for science I/O) when available.

## 2. Deploy sequence

1. Confirm project root path (never use `$HOME` as git root).  
2. Run the **DEPLOY_CHECKLIST** Q&A; record answers in `docs/DECISIONS.md` (create if missing).  
3. Git init + `.gitignore` (adapt from `TEMPLATES/gitignore.example`).  
4. If user wants GitHub now: follow `TASK_PLAYBOOKS/12_github_versioning_mac_win.md` (or paste `PROMPTS/SETUP_GITHUB_REPO_CHAT.md` / `SETUP_GITHUB_AND_STANDALONE_CHAT.md`).  
5. If user ships to end users via bootstrap + Release zip: follow `TASK_PLAYBOOKS/13_standalone_end_user_distribution.md`.  
6. Python venv (prefer **3.11** unless user overrides).  
7. Install agreed Cursor rules from `CURSOR/rules/` into `.cursor/rules/` (only those the user accepted).  
8. Scaffold folders from `TEMPLATES/` + agreed playbooks (include `VERSION` / `CHANGELOG.md` if F5 = yes).  
9. Create living instruction snapshot if the user wants it (`TEMPLATES/Instruction_Streamlit_TEMPLATE.md` → `docs/` or `Legacy/`).  

## 3. Rules vs playbooks

| Kind | Role |
|------|------|
| **Rules** (`.cursor/rules/*.mdc`) | Short always-on constraints |
| **Playbooks** | How to implement a concern — only if user said **yes** |
| **Examples/chemistry** | Particular patterns — copy/adapt, do not force on non-chem apps |
| **Examples/microscopy** | TEM / imaging / 3D Plotly / simulation — copy when G3 = microscopy |

## 4. Do / don’t

**Do**

- Ask before adopting each playbook principle  
- Ask how secrets and local data should work for *this* project  
- Keep presentation thin; put logic in services / domain layers  
- One clear responsibility per module  

**Don’t**

- Assume chemistry, SQLite, or bilingual UI without confirmation  
- Commit `.streamlit/secrets.toml`, `venv/`, or bulk `data/` unless the user explicitly wants that layout and policy  
- Paste huge guides into rules — keep rules short, link to `docs/`  
- Start packaging / freeze builds unless the user asks  

## 5. After first scaffold

Remind the user (briefly): commit when ready, activate venv, fill secrets only in the agreed place.
