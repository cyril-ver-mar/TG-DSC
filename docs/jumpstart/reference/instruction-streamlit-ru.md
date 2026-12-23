<!-- Источник: «Общая инструкция для программ в Стримлите 05.08.2026.docx» (python-docx, текст как есть; внешняя обёртка и хвост «что включено» убраны). Справочный документ: из него выжат ARCHITECTURE.md профиля. При расхождении побеждает ARCHITECTURE.md / PLAYBOOKS (они новее). -->

# 🧬 Универсальная инструкция по построению интерактивных приложений в Streamlit (v1.0)

## 📋 Оглавление

1. [Область применения](#1-область-применения)
2. [Структура проекта: 5-слойная архитектура](#2-структура-проекта)
3. [Принципы ООП-проектирования](#3-принципы-ооп)
4. [Управление зависимостями и окружением](#4-зависимости)
5. [Конфигурация и секреты](#5-конфигурация)
6. [Управление состоянием](#6-состояние)
7. [UI/UX и визуализация](#7-визуализация)
8. [Работа с данными и БД](#8-данные)
9. [Логирование и обработка ошибок](#9-логирование)
10. [Безопасность и защитное программирование](#10-безопасность)
11. [Оптимизация производительности](#11-оптимизация)
12. [Тестирование и CI/CD](#12-тестирование)
13. [Развёртывание для пользователя](#13-развёртывание)
14. [Примеры для химической информатики](#14-химия)
15. [Чек-лист перед запуском](#15-чеклист)
16. [Шаблон минимального приложения](#16-шаблон)
17. [Инструкции для ИИ-ассистента](#17-ии-ассистент)

---

## 1. Область применения {#1-область-применение}

Данная инструкция описывает универсальные паттерны и принципы построения **модульных Streamlit-приложений**. Она применима к **любым** задачам: анализ данных, обработка изображений, моделирование, химическая информатика, биоинформатика, финансы и др.

> **Примечание:** Некоторые примеры в разделе 14 специфичны для химии (RDKit, SMILES, PubChem API). Они приведены как иллюстрация общих принципов и **не являются обязательными** для нехимических проектов.

### 1.1. Ключевые отличия от Jupyter-подхода

| Аспект | Jupyter Notebook | Streamlit-приложение |
|--------|------------------|----------------------|
| **Структура** | Один `.ipynb` файл | Многостраничное приложение (`pages/`) |
| **Состояние** | Глобальные переменные | `st.session_state` + файловые буферы |
| **Запуск** | `Run All` в ячейках | `streamlit run app.py` |
| **Многопоточность** | Не требуется | Нужна для HTTP-серверов, фоновых задач |
| **Навигация** | Вкладки (`widgets.Tab`) | Multi-page app + sidebar |
| **Развёртывание** | Запуск ноутбука | `run.sh` / `run.bat` для пользователя |

---

## 2. Структура проекта: 5-слойная архитектура {#2-структура-проекта}

### 2.1. Рекомендуемая структура папок

```
📁 my_streamlit_app/
├── 📄 app.py                          # Точка входа (Streamlit root)
├── 📄 run.sh / run.bat                # Скрипты запуска для пользователя
├── 📄 install.sh / install.bat        # Скрипты установки
├── 📄 requirements.txt                # Зависимости
├── 📄 requirements-dev.txt            # Dev-зависимости (pytest, black, ruff)
├── 📄 pyproject.toml                  # Конфигурация black/isort/ruff
├── 📄 README.md                       # Документация
├── 📄 .gitignore                      # Git-игнор
├── 📁 .streamlit/
│   ├── 📄 config.toml                 # Конфигурация Streamlit (тема, порт)
│   └── 📄 secrets.toml                # API-ключи (НЕ коммитить!)
├── 📁 src/                            # Исходный код (5 слоёв)
│   ├── 📁 core/                       # Слой 2: Доменная модель
│   ├── 📁 services/                   # Слой 3: Бизнес-логика
│   ├── 📁 db/                         # Слой 4: Доступ к данным
│   ├── 📁 ui/                         # Слой 5: Presentation
│   │   ├── 📁 pages/                  # Streamlit-страницы
│   │   ├── 📁 components/             # Переиспользуемые компоненты
│   │   └── 📁 styles/                 # CSS-стили
│   └── 📁 utils/                      # Слой 1: Инфраструктура
├── 📁 data/                           # Данные (БД, кеш, логи)
├── 📁 exports/                        # Экспортированные файлы
├── 📁 tests/                          # Тесты
└── 📁 docs/
    └── 📄 ARCHITECTURE.md             # Документация для ИИ-ассистентов
```

### 2.2. 5-слойная модель (адаптация под Streamlit)

```
┌─────────────────────────────────────────────────────────┐
│  5. Presentation Layer (src/ui/)                        │
│     Streamlit-страницы, компоненты, стили               │
├─────────────────────────────────────────────────────────┤
│  4. Application Layer (src/services/)                   │
│     Оркестрация, API-клиенты, бизнес-логика             │
├─────────────────────────────────────────────────────────┤
│  3. Data Access Layer (src/db/)                         │
│     DatabaseManager, репозитории, миграции              │
├─────────────────────────────────────────────────────────┤
│  2. Domain Layer (src/core/)                            │
│     Доменные классы, валидаторы, правила                │
├─────────────────────────────────────────────────────────┤
│  1. Infrastructure Layer (src/utils/)                   │
│     Логирование, таймеры, кеш, буферы, конфиг           │
└─────────────────────────────────────────────────────────┘
```

### 2.3. Описание слоёв

#### Слой 1: Infrastructure Layer (`src/utils/`)
**Ответственность:** Низкоуровневые операции, не зависящие от предметной области.

**Типичные модули:**
- `timing.py` — таймеры операций
- `progress.py` — прогресс-бары с ETA
- `logging.py` — структурированные JSON-логи
- `cache.py` — кеширование запросов
- `file_buffer.py` — файловые буферы для межпоточного общения
- `checkpoint.py` — восстановление состояния

**Принцип:** Этот слой не знает о бизнес-логике. Он работает только с файловой системой, временем и конфигурацией.

#### Слой 2: Domain Layer (`src/core/`)
**Ответственность:** Доменные модели и правила.

**Типичные классы:**
- `Compound`, `Assay`, `Source`, `Project` (для химии)
- `Customer`, `Order`, `Product` (для e-commerce)
- `Image`, `Annotation`, `Model` (для CV)

**Принцип:** Классы этого слоя инкапсулируют сложность внешних библиотек и предоставляют чистый API. Они **не знают** о Streamlit, БД или файловой системе.

#### Слой 3: Data Access Layer (`src/db/`)
**Ответственность:** Абстрагирование хранения данных от бизнес-логики.

**Типичные классы:**
- `DatabaseManager` — CRUD-операции с SQLite
- `schema.sql` — схема БД
- Конкретные реализации репозиториев

**Принцип:** Паттерн Repository. Бизнес-логика зависит от абстракции, а не от конкретной реализации.

#### Слой 4: Application Layer (`src/services/`)
**Ответственность:** Оркестрация, внешние API, сложная бизнес-логика.

**Типичные классы:**
- `PubChemClient`, `PubMedClient` — API-клиенты
- `SimilarityService`, `AssayFetcher` — сервисы
- `ZoteroClient` — интеграции

**Принцип:** Единая точка входа для всех внешних взаимодействий. Все API-запросы, rate limiting, retry-логика — здесь.

#### Слой 5: Presentation Layer (`src/ui/`)
**Ответственность:** Взаимодействие с пользователем через Streamlit.

**Типичные компоненты:**
- `pages/1_Editor.py`, `pages/2_Search.py` — страницы
- `components/jsme_editor.py`, `components/molecule_view.py` — компоненты
- `styles/custom.css` — стили

**Принцип:** Этот слой **только** отображает данные и принимает ввод. Он не содержит бизнес-логики или операций с файлами. Все действия делегируются нижним слоям.

### 2.4. Принципы структуры

- **Модульность:** Каждый файл — одна ответственность
- **Явные зависимости:** Импорты только из нижних слоёв
- **Отсутствие циклических зависимостей:** `ui/` → `services/` → `db/` → `core/` → `utils/`
- **Точка входа:** `app.py` — только инициализация и навигация
- **Multi-page app:** Каждая страница в `pages/` с числовым префиксом

---

## 3. Принципы ООП-проектирования {#3-принципы-ооп}

### 3.1. Фундаментальные принципы

| № | Принцип | Описание |
|---|---------|----------|
| 1 | **Разделение ответственности (SoC)** | Каждый класс отвечает строго за свою область |
| 2 | **Инкапсуляция** | Детали реализации скрыты, интерфейс минимален |
| 3 | **Делегирование** | Сложные задачи передаются специализированным классам |
| 4 | **Единая ответственность (SRP)** | У метода одна причина для изменения |
| 5 | **Открытость/Закрытость (OCP)** | Система открыта для расширения, закрыта для модификации |
| 6 | **Инверсия зависимостей (DIP)** | Бизнес-логика зависит от абстракций, а не от реализаций |

### 3.2. Принципы проектирования данных

| № | Принцип | Описание |
|---|---------|----------|
| 7 | **Гарантированный бэкап** | ЛЮБОЕ изменение БД предваряется созданием копии |
| 8 | **Каноничность и дедупликация** | Все данные хранятся в каноническом виде |
| 9 | **Ленивое вычисление** | Тяжёлые свойства вычисляются по требованию и кэшируются |
| 10 | **Batch-операции** | Массовые операции с одним бэкапом, а не по одному |
| 11 | **Атомарность транзакций** | Группы изменений — либо все, либо ничего |

### 3.3. Принципы защитного программирования

| № | Принцип | Описание |
|---|---------|----------|
| 12 | **Валидация на входе** | Все входные данные проверяются при инициализации |
| 13 | **Мягкий выход (Soft Exit)** | Все ошибки обрабатываются, приложение не падает |
| 14 | **Полная прослеживаемость** | Каждое действие логируется с временем и контекстом |
| 15 | **Обработка исключений** | Ни одна ошибка не должна «проглатываться» молча |
| 16 | **Exponential Backoff** | Retry с увеличением задержки для API-запросов |

### 3.4. Streamlit-специфичные принципы

| № | Принцип | Описание |
|---|---------|----------|
| 17 | **Инициализация session_state** | Все ключи инициализируются в `app.py` до использования |
| 18 | **Безопасный доступ** | Использовать `.get()` вместо прямого доступа к ключам |
| 19 | **Кеширование ресурсов** | `@st.cache_resource` для тяжёлых объектов (БД, клиенты) |
| 20 | **Избегать глобальных переменных** | Использовать файловые буферы для межпоточного общения |
| 21 | **Очистка при старте** | Сброс пользовательских данных при первом запуске |
| 22 | **Современный API** | Использовать `width="stretch"` вместо deprecated `use_container_width` |

---

## 4. Управление зависимостями и окружением {#4-зависимости}

### 4.1. Файл `requirements.txt`

```text
# Core
streamlit>=1.38.0
pandas>=2.0.0
numpy>=1.24.0
requests>=2.31.0
Pillow>=10.0.0
tqdm>=4.66.0

# Специализированные (раскомментировать при необходимости)
# rdkit>=2024.3.1          # Химическая информатика
# py3Dmol>=2.0.0           # 3D-визуализация
# scikit-learn>=1.3.0      # ML
# scipy>=1.11.0            # Научные вычисления
```

### 4.2. Скрипт установки `install.sh` (Linux/macOS)

```bash
#!/bin/bash

echo "🔧 Установка приложения..."

# Проверка версии Python
REQUIRED_PYTHON="python3.11"
if ! command -v $REQUIRED_PYTHON &> /dev/null; then
    echo "❌ Python 3.11 не найден!"
    echo "💡 Установите: brew install python@3.11"
    exit 1
fi

# Создание виртуального окружения
$REQUIRED_PYTHON -m venv venv
source venv/bin/activate

# Установка зависимостей
pip install --upgrade pip
pip install -r requirements.txt

# Создание директорий
mkdir -p data exports data/logs

echo "✅ Установка завершена!"
echo "🚀 Запуск: ./run.sh"
```

### 4.3. Скрипт установки `install.bat` (Windows)

```batch
@echo off
echo Установка приложения...

python -m venv venv
call venv\Scripts\activate.bat

python -m pip install --upgrade pip
pip install -r requirements.txt

if not exist data mkdir data
if not exist exports mkdir exports

echo.
echo ✅ Установка завершена!
echo 🚀 Запуск: run.bat
pause
```

### 4.4. Скрипт запуска `run.sh`

```bash
#!/bin/bash

# Проверка venv
if [ ! -d "venv" ]; then
    echo "❌ venv не найден! Запустите ./install.sh"
    exit 1
fi

source venv/bin/activate

# Функция очистки при завершении
cleanup() {
    echo ""
    echo "🧹 Остановка сервера..."
    if lsof -ti:8501 >/dev/null 2>&1; then
        kill $(lsof -ti:8501) 2>/dev/null
    fi
    deactivate 2>/dev/null
    echo "✅ Порт 8501 освобождён"
    exit 0
}

trap cleanup SIGINT SIGTERM EXIT HUP

# Открытие браузера
(sleep 3 && open http://localhost:8501) &

# Запуск Streamlit
streamlit run app.py

cleanup
```

### 4.5. Совместимость между версиями API

```python
# Паттерн try-except для меняющегося API Streamlit
try:
    st.iframe(url, height=500)  # Новый API (1.38+)
except AttributeError:
    st.components.v1.iframe(url, height=500)  # Старый API

# Паттерн для параметров
try:
    st.data_editor(df, selection_mode="multi")  # Новый API
except TypeError:
    # Fallback на чекбоксы в DataFrame
    df["Выбрать"] = False
    result = st.data_editor(df, column_config={
        "Выбрать": st.column_config.CheckboxColumn("Выбрать")
    })
```

---

## 5. Конфигурация и секреты {#5-конфигурация}

### 5.1. `.streamlit/config.toml`

```toml
[theme]
primaryColor = "#FF4B4B"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
font = "sans serif"

[server]
headless = true
port = 8501
enableCORS = false
shutdownTimeout = 1800  # Автозакрытие через 30 мин неактивности

[browser]
gatherUsageStats = false
```

### 5.2. `.streamlit/secrets.toml`

```toml
# API-ключи (НЕ коммитить в git!)
[pubchem]
api_key = ""

[pubmed]
api_key = ""

[zotero]
api_key = ""
library_id = ""
library_type = "user"
```

### 5.3. Доступ к секретам в коде

```python
import streamlit as st

# Безопасный доступ к секретам
api_key = st.secrets.get("pubchem", {}).get("api_key", "")
if not api_key:
    st.warning("⚠️ API-ключ не настроен в .streamlit/secrets.toml")
```

### 5.4. Валидация конфигурации

```python
def validate_config():
    """Проверяет наличие всех необходимых конфигураций."""
    errors = []
    
    if not Path(".streamlit/config.toml").exists():
        errors.append("Отсутствует .streamlit/config.toml")
    
    if not Path(".streamlit/secrets.toml").exists():
        errors.append("Отсутствует .streamlit/secrets.toml")
    
    if errors:
        raise RuntimeError("❌ Ошибки конфигурации:\n" + "\n".join(errors))
```

---

## 6. Управление состоянием {#6-состояние}

### 6.1. Базовый уровень: `st.session_state`

**Когда использовать:** Для простых приложений без фоновых задач и многопоточности.

#### 6.1.1. Инициализация в `app.py`

```python
# app.py
import streamlit as st

def init_session_state():
    """Инициализирует ВСЕ ключи session_state."""
    defaults = {
        # Пользовательские данные
        "current_input": "",
        "results": [],
        "selected_items": [],
        
        # Параметры
        "threshold": 80,
        "mw_range": (0, 1000),
        
        # Служебные
        "session_initialized": True,
        "_app_started": False,
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_session_state()
```

#### 6.1.2. Безопасный доступ

```python
# ❌ ПЛОХО: может вызвать AttributeError
if st.session_state.current_input:
    process(st.session_state.current_input)

# ✅ ХОРОШО: безопасный доступ через .get()
current_input = st.session_state.get("current_input", "")
if current_input:
    process(current_input)
```

#### 6.1.3. Передача данных между страницами

```python
# Страница 1 (Editor)
st.session_state.query_data = "some_value"
st.switch_page("pages/2_Search.py")

# Страница 2 (Search)
query_data = st.session_state.get("query_data", "")
```

**Альтернатива:** Через `st.query_params` для URL-параметров:

```python
# Страница 1
st.query_params["query"] = "some_value"
st.switch_page("pages/2_Search.py")

# Страница 2
query = st.query_params.get("query", "")
st.query_params.clear()  # Очистить после использования
```

### 6.2. Продвинутый уровень: файловые буферы и чекпоинты

**Когда использовать:**
- ✅ Есть фоновые задачи (HTTP-серверы, многопоточность)
- ✅ Нужно пережить перезапуск приложения
- ✅ Нужно логировать историю операций
- ❌ НЕ нужно для простых приложений

#### 6.2.1. Файловый буфер для межпоточного общения

```python
# src/utils/file_buffer.py
import json
import tempfile
import time
import threading
from pathlib import Path

class FileBuffer:
    """
    Файловый буфер для общения между потоками.
    HTTP-сервер (фон) пишет → Streamlit (главный) читает.
    """
    
    def __init__(self, buffer_path: str = "data/buffer.json"):
        self.buffer_path = Path(buffer_path)
        self.buffer_path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
    
    def write(self, data: dict) -> bool:
        """Атомарная запись через tempfile + rename."""
        try:
            fd, temp_path = tempfile.mkstemp(
                dir=self.buffer_path.parent,
                suffix=".tmp"
            )
            with open(fd, 'w', encoding='utf-8') as f:
                json.dump(data, f)
            Path(temp_path).replace(self.buffer_path)
            return True
        except Exception:
            return False
    
    def read(self) -> dict:
        """Чтение с блокировкой."""
        if not self.buffer_path.exists():
            return {}
        with self.lock:
            with open(self.buffer_path, 'r', encoding='utf-8') as f:
                return json.load(f)
```

#### 6.2.2. Чекпоинты для восстановления состояния

```python
# src/utils/checkpoint.py
class CheckpointManager:
    """Сохранение состояния приложения для восстановления после перезапуска."""
    
    def __init__(self, db):
        self.db = db
    
    def save(self, page: str, state: dict) -> bool:
        """Сохраняет checkpoint в SQLite."""
        try:
            self.db.execute(
                "INSERT INTO checkpoints (page, state_json, created_at) VALUES (?, ?, ?)",
                (page, json.dumps(state), time.time())
            )
            return True
        except Exception:
            return False
    
    def load_latest(self) -> dict:
        """Загружает последний checkpoint."""
        row = self.db.execute(
            "SELECT state_json FROM checkpoints ORDER BY created_at DESC LIMIT 1"
        ).fetchone()
        return json.loads(row["state_json"]) if row else {}
```

#### 6.2.3. Интеграция в приложение

```python
# app.py
from src.utils.checkpoint import CheckpointManager

# При старте — пытаемся восстановить состояние
if not st.session_state._app_started:
    checkpoint_mgr = CheckpointManager(db)
    restored = checkpoint_mgr.load_latest()
    if restored:
        for key, value in restored.items():
            if key not in st.session_state:
                st.session_state[key] = value
    st.session_state._app_started = True

# После значимых операций — сохраняем checkpoint
def on_significant_action():
    # ... логика ...
    checkpoint_mgr.save("current_page", dict(st.session_state))
```

---

## 7. UI/UX и визуализация {#7-визуализация}

### 7.1. Принципы визуализации

| № | Принцип | Описание |
|---|---------|----------|
| 1 | **Цветовое кодирование** | Разные статусы — разные цвета (Active=зелёный, Inactive=красный) |
| 2 | **Моноширинный шрифт** | Для технических данных (SMILES, CID, DOI, пути) |
| 3 | **Пагинация** | Виртуальный скролл для больших таблиц |
| 4 | **Единообразие стилей** | Одинаковые цветовые схемы во всех таблицах |
| 5 | **Информативность** | Показывать все релевантные метаданные |
| 6 | **Интерактивность** | Чекбоксы для выбора, слайдеры для параметров |
| 7 | **Прогресс с ETA** | Для длительных операций (>5 сек) |

### 7.2. Таблицы с чекбоксами

```python
# src/ui/components/styled_table.py
import pandas as pd
import streamlit as st

class StyledTable:
    """Стилизованные таблицы с чекбоксами для выбора."""
    
    def render_with_selection(self, df: pd.DataFrame) -> list:
        """Отображает таблицу с чекбоксами, возвращает индексы выбранных."""
        df_with_check = df.copy()
        df_with_check.insert(0, "Выбрать", False)
        
        column_config = {
            "Выбрать": st.column_config.CheckboxColumn(
                "Выбрать",
                help="Отметьте строки для действий",
                default=False,
            ),
            # Моноширинный шрифт для технических колонок
            "SMILES": st.column_config.TextColumn(
                "SMILES",
                width="large",
            ),
            "CID": st.column_config.NumberColumn(
                "CID",
                width="small",
            ),
        }
        
        result = st.data_editor(
            df_with_check,
            column_config=column_config,
            use_container_width=True,  # или width="stretch" для новых версий
            hide_index=True,
            num_rows="fixed",
        )
        
        return result[result["Выбрать"]].index.tolist()
```

### 7.3. Прогресс-бар с ETA

```python
# src/utils/progress.py
import time
import streamlit as st

class ProgressTracker:
    """Интерактивный прогресс-бар с ETA."""
    
    def __init__(self, total: int, operation_name: str = "Обработка"):
        self.total = total
        self.operation_name = operation_name
        self.start_time = time.time()
        self.progress_placeholder = st.empty()
        self.status_placeholder = st.empty()
    
    def update(self, current: int):
        """Обновляет прогресс и перерисовывает."""
        progress = current / self.total if self.total > 0 else 0
        elapsed = time.time() - self.start_time
        
        # Расчёт ETA
        if current > 0:
            avg_time = elapsed / current
            eta = avg_time * (self.total - current)
            eta_str = self._format_time(eta)
        else:
            eta_str = "—"
        
        self.progress_placeholder.progress(
            progress,
            text=f"{self.operation_name}: {current}/{self.total} ({progress:.1%})"
        )
        self.status_placeholder.markdown(
            f"⏱️ **Прошло:** {self._format_time(elapsed)} | **Осталось:** {eta_str}"
        )
    
    def complete(self):
        """Завершает операцию."""
        elapsed = time.time() - self.start_time
        self.progress_placeholder.progress(1.0, text=f"✅ Завершено")
        self.status_placeholder.markdown(f"✅ **Всего:** {self._format_time(elapsed)}")
    
    @staticmethod
    def _format_time(seconds: float) -> str:
        if seconds < 60:
            return f"{seconds:.1f} сек"
        elif seconds < 3600:
            return f"{int(seconds // 60)} мин {int(seconds % 60)} сек"
        else:
            return f"{int(seconds // 3600)} ч {int((seconds % 3600) // 60)} мин"
```

### 7.4. Обёртка для длительных операций

```python
# Паттерн try-finally для гарантированного показа времени
def long_running_operation(items):
    tracker = ProgressTracker(len(items), "Обработка")
    start_time = time.time()
    
    try:
        for i, item in enumerate(items):
            # ... обработка ...
            tracker.update(i + 1)
        
        tracker.complete()
    except Exception as e:
        tracker.error(str(e))
        raise
    finally:
        # Гарантированный показ времени даже при ошибке
        elapsed = time.time() - start_time
        print(f"⏱️ Общее время: {ProgressTracker._format_time(elapsed)}")
```

### 7.5. Multi-page навигация

```python
# app.py
st.set_page_config(
    page_title="My App",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Sidebar с навигацией
with st.sidebar:
    st.title("🧪 My App")
    st.markdown("---")
    
    # Кнопка выхода
    if st.button("🚪 Выход", use_container_width=True):
        st.stop()

# Главная страница
st.title("🏠 Главная")
st.markdown("Добро пожаловать!")

# Навигация
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("📝 Редактор", use_container_width=True):
        st.switch_page("pages/1_Editor.py")
with col2:
    if st.button("🔍 Поиск", use_container_width=True):
        st.switch_page("pages/2_Search.py")
```

---

## 8. Работа с данными и БД {#8-данные}

### 8.1. Паттерн DatabaseManager

```python
# src/db/database.py
import sqlite3
from contextlib import contextmanager
from pathlib import Path

class DatabaseManager:
    """Менеджер SQLite базы данных."""
    
    def __init__(self, db_path: str = "data/app.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.schema_path = Path(__file__).parent / "schema.sql"
    
    @contextmanager
    def get_connection(self):
        """Контекстный менеджер для соединений."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
        finally:
            conn.close()
    
    def initialize(self):
        """Создаёт таблицы из schema.sql."""
        with open(self.schema_path, "r", encoding="utf-8") as f:
            schema = f.read()
        with self.get_connection() as conn:
            conn.executescript(schema)
    
    def backup(self) -> Path:
        """Создаёт бэкап БД (вызывать ПЕРЕД деструктивными операциями)."""
        import shutil
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = self.db_path.parent / f"backup_{timestamp}.db"
        shutil.copy2(self.db_path, backup_path)
        return backup_path
    
    def add_item(self, item) -> int:
        """Добавляет элемент. Если дубликат — возвращает существующий ID."""
        with self.get_connection() as conn:
            try:
                cursor = conn.execute(
                    "INSERT INTO items (unique_key, data) VALUES (?, ?)",
                    (item.unique_key, item.to_json())
                )
                conn.commit()
                return cursor.lastrowid
            except sqlite3.IntegrityError:
                # Дубликат — возвращаем существующий ID
                row = conn.execute(
                    "SELECT id FROM items WHERE unique_key = ?",
                    (item.unique_key,)
                ).fetchone()
                return row["id"]
    
    def delete_item(self, item_id: int) -> bool:
        """Удаляет элемент С БЭКАПОМ."""
        self.backup()  # Гарантированный бэкап!
        with self.get_connection() as conn:
            cursor = conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
            conn.commit()
            return cursor.rowcount > 0
```

### 8.2. Схема БД

```sql
-- src/db/schema.sql
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    unique_key TEXT UNIQUE NOT NULL,
    data TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_items_key ON items(unique_key);

-- Таблица для кеша API-запросов
CREATE TABLE IF NOT EXISTS cache (
    request_hash TEXT UNIQUE NOT NULL,
    response_data TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Таблица для checkpoints
CREATE TABLE IF NOT EXISTS checkpoints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    state_json TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 8.3. Кеширование API-запросов

```python
# src/utils/cache.py
import hashlib

class RequestCache:
    """Кеш HTTP-запросов в SQLite (вечный, без TTL)."""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def _hash(self, url: str) -> str:
        return hashlib.md5(url.encode()).hexdigest()
    
    def get(self, url: str):
        """Получает кешированный ответ."""
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT response_data FROM cache WHERE request_hash = ?",
                (self._hash(url),)
            ).fetchone()
            return json.loads(row["response_data"]) if row else None
    
    def set(self, url: str, response: dict):
        """Сохраняет ответ в кеш."""
        with self.db.get_connection() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO cache (request_hash, response_data) VALUES (?, ?)",
                (self._hash(url), json.dumps(response))
            )
            conn.commit()
```

---

## 9. Логирование и обработка ошибок {#9-логирование}

### 9.1. Структурированный логгер

```python
# src/utils/logging.py
import json
from datetime import datetime
from pathlib import Path

class StructuredLogger:
    """Логгер с JSON-форматом для структурированных логов."""
    
    def __init__(self, component: str, log_dir: str = "data/logs"):
        self.component = component
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.log_file = self.log_dir / f"{component}.log"
    
    def _write(self, level: str, message: str, **kwargs):
        entry = {
            "timestamp": datetime.now().isoformat(),
            "level": level,
            "component": self.component,
            "message": message,
            **kwargs
        }
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    
    def info(self, message: str, **kwargs):
        self._write("INFO", message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        self._write("WARNING", message, **kwargs)
    
    def error(self, message: str, **kwargs):
        self._write("ERROR", message, **kwargs)
```

### 9.2. Обработка ошибок в UI

```python
# Каждая кнопка с длительной операцией — в try-except
if st.button("🚀 Запустить"):
    try:
        with st.status("Обработка...", expanded=True) as status:
            result = long_operation()
            status.update(label="✅ Готово!", state="complete")
    except Exception as e:
        st.error(f"❌ Ошибка: {e}")
        st.exception(e)  # Показывает полный traceback
```

### 9.3. Retry с exponential backoff

```python
# src/services/api_client.py
import time
import requests

class APIClient:
    """API-клиент с retry-логикой."""
    
    MAX_RETRIES = 3
    BASE_DELAY = 1  # секунды
    
    def _make_request(self, url: str):
        for attempt in range(self.MAX_RETRIES):
            try:
                response = requests.get(url, timeout=30)
                response.raise_for_status()
                return response.json()
            except requests.exceptions.HTTPError as e:
                if response.status_code == 503:
                    # Exponential backoff
                    delay = self.BASE_DELAY * (2 ** attempt)
                    time.sleep(delay)
                    continue
                raise
            except requests.exceptions.Timeout:
                if attempt < self.MAX_RETRIES - 1:
                    time.sleep(self.BASE_DELAY * (2 ** attempt))
                    continue
                raise
        
        raise RuntimeError(f"Не удалось выполнить запрос после {self.MAX_RETRIES} попыток")
```

---

## 10. Безопасность и защитное программирование {#10-безопасность}

### 10.1. Валидация входных данных

```python
# src/core/validators.py
class Validator:
    """Валидаторы входных данных."""
    
    @staticmethod
    def validate_smiles(smiles: str) -> bool:
        """Валидация SMILES через RDKit."""
        from rdkit import Chem
        try:
            mol = Chem.MolFromSmiles(smiles)
            return mol is not None
        except Exception:
            return False
    
    @staticmethod
    def validate_range(value, min_val, max_val) -> bool:
        return min_val <= value <= max_val
```

### 10.2. Ленивое вычисление

```python
# src/core/domain_model.py
class DataWrapper:
    """Обёртка с ленивым вычислением тяжёлых свойств."""
    
    def __init__(self, raw_data: str):
        self._raw = raw_data
        self._expensive_property = None  # Кэш
    
    @property
    def expensive_property(self):
        """Вычисляется только при первом обращении."""
        if self._expensive_property is None:
            self._expensive_property = self._compute_expensive()
        return self._expensive_property
    
    def _compute_expensive(self):
        # Тяжёлое вычисление
        return complex_calculation(self._raw)
```

### 10.3. Гарантированный бэкап

```python
# Паттерн: бэкап ПЕРЕД деструктивной операцией
def delete_all_data(db: DatabaseManager):
    """Удаляет все данные С БЭКАПОМ."""
    backup_path = db.backup()  # Сначала бэкап!
    print(f"💾 Бэкап создан: {backup_path}")
    
    with db.get_connection() as conn:
        conn.execute("DELETE FROM items")
        conn.commit()
    
    print("✅ Все данные удалены")
```

---

## 11. Оптимизация производительности {#11-оптимизация}

### 11.1. Кеширование ресурсов

```python
import streamlit as st

# ✅ ХОРОШО: тяжёлые объекты кэшируются
@st.cache_resource
def get_database():
    """Создаётся один раз на всё приложение."""
    db = DatabaseManager()
    db.initialize()
    return db

# ✅ ХОРОШО: данные кэшируются с TTL
@st.cache_data(ttl=3600)  # 1 час
def fetch_expensive_data(query: str):
    """Пересчитывается не чаще раза в час."""
    return expensive_computation(query)
```

### 11.2. Batch-операции

```python
# Один бэкап на всю массовую операцию
def add_batch(items: list, db: DatabaseManager):
    """Добавляет несколько элементов с ОДНИМ бэкапом."""
    db.backup()  # Один бэкап перед всей операцией
    
    added = 0
    with db.get_connection() as conn:
        for item in items:
            try:
                conn.execute(
                    "INSERT INTO items (data) VALUES (?)",
                    (item.to_json(),)
                )
                added += 1
            except sqlite3.IntegrityError:
                continue  # Пропускаем дубликаты
        conn.commit()
    
    return added
```

### 11.3. Rate limiting для API

```python
class RateLimitedClient:
    """API-клиент с ограничением частоты запросов."""
    
    def __init__(self, min_delay: float = 0.2):
        self.min_delay = min_delay
        self._last_request = 0
    
    def request(self, url: str):
        # Rate limiting
        elapsed = time.time() - self._last_request
        if elapsed < self.min_delay:
            time.sleep(self.min_delay - elapsed)
        
        response = requests.get(url)
        self._last_request = time.time()
        return response
```

---

## 12. Тестирование и CI/CD {#12-тестирование}

### 12.1. Структура тестов

```
tests/
├── test_database.py       # Тесты БД
├── test_services.py       # Тесты сервисов
├── test_core.py           # Тесты доменных классов
└── test_ui.py             # Тесты UI-компонентов
```

### 12.2. Пример теста

```python
# tests/test_database.py
import pytest
from src.db.database import DatabaseManager
from src.core.compound import Compound

def test_add_compound():
    """Тест добавления соединения."""
    db = DatabaseManager(db_path="data/test.db")
    db.initialize()
    
    compound = Compound(smiles="CCO")
    compound_id = db.add_compound(compound)
    
    assert compound_id > 0
    
    # Проверка дедупликации
    compound_id_2 = db.add_compound(compound)
    assert compound_id_2 == compound_id
    
    # Очистка
    Path("data/test.db").unlink()

def test_invalid_smiles():
    """Тест валидации невалидного SMILES."""
    with pytest.raises(ValueError):
        Compound(smiles="invalid_smiles")
```

### 12.3. Запуск тестов

```bash
# Установка dev-зависимостей
pip install -r requirements-dev.txt

# Запуск всех тестов
pytest tests/

# Запуск с покрытием
pytest tests/ --cov=src --cov-report=html
```

### 12.4. CI/CD (опционально)

```yaml
# .github/workflows/tests.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt -r requirements-dev.txt
      - run: pytest tests/
```

---

## 13. Развёртывание для пользователя {#13-развёртывание}

> **Цель раздела:** Дать пошаговую инструкцию человеку без опыта программирования.

### 13.1. Что нужно пользователю

1. **Python 3.11** — скачать с [python.org](https://www.python.org/downloads/)
2. **Терминал** — уже есть в macOS/Linux, для Windows — PowerShell или Command Prompt
3. **Папка с приложением** — получить от разработчика (ZIP или git clone)

### 13.2. Пошаговая инструкция для пользователя

#### Шаг 1: Установка Python

**macOS:**
```bash
# Через Homebrew (рекомендуется)
brew install python@3.11
```

**Windows:**
1. Скачать установщик с [python.org/downloads](https://www.python.org/downloads/)
2. При установке **ОБЯЗАТЕЛЬНО** отметить "Add Python to PATH"
3. Проверить в командной строке: `python --version`

#### Шаг 2: Распаковка приложения

```bash
# Распаковать ZIP-архив в удобное место
# Например: C:\Users\Имя\Documents\MyApp\
```

#### Шаг 3: Установка зависимостей

**macOS/Linux:**
```bash
cd путь/к/приложению
chmod +x install.sh
./install.sh
```

**Windows:**
```batch
cd путь\к\приложению
install.bat
```

#### Шаг 4: Запуск

**macOS/Linux:**
```bash
./run.sh
```

**Windows:**
```batch
run.bat
```

**Что произойдёт:**
1. Откроется браузер на `http://localhost:8501`
2. Приложение готово к использованию

#### Шаг 5: Остановка

- Нажать `Ctrl+C` в терминале
- Или закрыть вкладку терминала

### 13.3. Решение типичных проблем

| Проблема | Решение |
|----------|---------|
| `python: command not found` | Установить Python 3.11, перезапустить терминал |
| `permission denied: ./run.sh` | Выполнить `chmod +x run.sh` |
| `port 8501 already in use` | Закрыть другое приложение на порту 8501 или изменить порт в `.streamlit/config.toml` |
| `ModuleNotFoundError` | Запустить `./install.sh` заново |
| Приложение не открывается | Проверить, что Python 3.11 (не 3.13+), запустить `python --version` |

### 13.4. Обновление приложения

```bash
# Если приложение получено через git
cd путь/к/приложению
git pull
./install.sh  # Переустановить зависимости
```

### 13.5. Удаление приложения

```bash
# Просто удалить папку с приложением
rm -rf путь/к/приложению
```

---

## 14. Примеры для химической информатики {#14-химия}

> **Примечание:** Этот раздел содержит специфичные примеры для химии. Они иллюстрируют общие принципы из разделов выше и **не являются обязательными** для нехимических проектов.

### 14.1. Доменный класс `Compound` (Domain Layer)

```python
# src/core/compound.py
from dataclasses import dataclass, field
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

@dataclass
class Compound:
    """Доменный класс химического соединения с ленивым вычислением."""
    
    smiles: str
    cid: int = None
    molecular_weight: float = field(init=False)
    molecular_formula: str = field(init=False)
    inchi_key: str = field(init=False)
    
    def __post_init__(self):
        """Валидация и вычисление свойств при создании."""
        mol = Chem.MolFromSmiles(self.smiles)
        if mol is None:
            raise ValueError(f"Невалидный SMILES: {self.smiles}")
        
        # Канонический SMILES
        self.smiles = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
        
        # Ленивое вычисление свойств
        self.molecular_weight = rdMolDescriptors.CalcExactMolWt(mol)
        self.molecular_formula = rdMolDescriptors.CalcMolFormula(mol)
        self.inchi_key = Chem.MolToInchiKey(mol)
    
    @classmethod
    def from_pubchem_data(cls, data: dict) -> "Compound":
        """Создание из данных PubChem API."""
        return cls(
            smiles=data.get("IsomericSMILES") or data.get("SMILES"),
            cid=data.get("CID"),
            molecular_weight=float(data.get("MolecularWeight", 0)),
            molecular_formula=data.get("MolecularFormula"),
        )
```

### 14.2. 2D-визуализация молекул

```python
# src/ui/components/molecule_view.py
import streamlit as st
from rdkit import Chem
from rdkit.Chem import Draw
from PIL import Image
import io

class MoleculeView:
    """Компонент для 2D-визуализации молекул."""
    
    def render(self, smiles: str, width: int = 300, height: int = 300):
        """Отображает 2D-структуру."""
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            st.error(f"❌ Невалидный SMILES: {smiles}")
            return
        
        # Генерация изображения
        img = Draw.MolToImage(mol, size=(width, height))
        
        # Конвертация в байты для Streamlit
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        
        st.image(buf, width=width)
```

### 14.3. Клиент PubChem API

```python
# src/services/pubchem_client.py
import requests
from src.utils.cache import RequestCache
from src.utils.logging import StructuredLogger

class PubChemClient:
    """Клиент PubChem PUG REST API с кешированием."""
    
    BASE_URL = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
    RATE_LIMIT_DELAY = 0.2  # 200ms между запросами
    
    def __init__(self, cache: RequestCache):
        self.cache = cache
        self.logger = StructuredLogger("pubchem_client")
        self._last_request = 0
    
    def get_compound_by_cid(self, cid: int) -> dict:
        """Получает соединение по CID с кешированием."""
        url = f"{self.BASE_URL}/compound/cid/{cid}/property/MolecularFormula,MolecularWeight,IsomericSMILES/JSON"
        
        # Проверяем кеш
        cached = self.cache.get(url)
        if cached:
            return cached
        
        # Rate limiting
        elapsed = time.time() - self._last_request
        if elapsed < self.RATE_LIMIT_DELAY:
            time.sleep(self.RATE_LIMIT_DELAY - elapsed)
        
        # Запрос
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        # Кешируем
        self.cache.set(url, result)
        self._last_request = time.time()
        
        return result
```

### 14.4. Поиск похожих структур

```python
# src/services/similarity.py
from src.utils.progress import ProgressTracker

class SimilarityService:
    """Сервис поиска похожих структур."""
    
    def search_similar(self, smiles: str, threshold: float = 80, max_results: int = 500):
        """Ищет похожие структуры с прогресс-баром."""
        tracker = ProgressTracker(max_results, "Поиск похожих")
        
        # Запуск поиска
        listkey = self.pubchem.fast_similarity_2d(smiles, threshold)
        cids = self.pubchem.get_listkey_page(listkey, count=max_results)
        
        compounds = []
        for i, cid in enumerate(cids):
            tracker.update(i + 1)
            
            data = self.pubchem.get_compound_by_cid(cid)
            compound = Compound.from_pubchem_data(data)
            
            # Фильтрация по MW (пример)
            if 0 <= compound.molecular_weight <= 1000:
                compounds.append(compound)
        
        tracker.complete()
        return compounds
```

### 14.5. Экспорт источников в BibTeX

```python
# src/core/source.py
@dataclass
class Source:
    """Библиографический источник."""
    
    pubmed_id: int
    title: str
    authors: list
    journal: str
    year: int
    doi: str = None
    
    def to_bibtex(self) -> str:
        """Экспорт в формат BibTeX."""
        authors_str = " and ".join(self.authors)
        key = f"pmid{self.pubmed_id}"
        
        return f"""@article{{{key},
    title = {{{self.title}}},
    author = {{{authors_str}}},
    journal = {{{self.journal}}},
    year = {{{self.year}}},
    doi = {{{self.doi or ''}}}
}}"""
```

### 14.6. Конвертация кириллицы в SMILES

```python
def cyrillic_to_latin(text: str) -> str:
    """Конвертирует кириллические символы в латинские (визуальное соответствие)."""
    mapping = {
        'с': 'c', 'о': 'o', 'р': 'p', 'е': 'e', 'х': 'x',
        'у': 'y', 'к': 'k', 'м': 'm', 'т': 't', 'в': 'b',
        'н': 'h', 'п': 'n', 'а': 'a',
        'С': 'C', 'О': 'O', 'Р': 'P', 'Е': 'E', 'Х': 'X',
        'У': 'Y', 'К': 'K', 'М': 'M', 'Т': 'T', 'В': 'B',
        'Н': 'H', 'П': 'N', 'А': 'A',
    }
    return ''.join(mapping.get(c, c) for c in text)
```

---

## 15. Чек-лист перед запуском {#15-чеклист}

### 15.1. Структура проекта

- [ ] Создана структура папок согласно разделу 2
- [ ] Все `__init__.py` файлы созданы
- [ ] `app.py` содержит `st.set_page_config()`
- [ ] Страницы в `pages/` имеют числовые префиксы

### 15.2. Зависимости

- [ ] `requirements.txt` создан и актуален
- [ ] `requirements-dev.txt` создан (если нужны тесты)
- [ ] `install.sh` / `install.bat` работают
- [ ] `run.sh` / `run.bat` работают

### 15.3. Конфигурация

- [ ] `.streamlit/config.toml` создан
- [ ] `.streamlit/secrets.toml` создан (и добавлен в `.gitignore`)
- [ ] Все API-ключи проверены

### 15.4. Состояние

- [ ] Все ключи `session_state` инициализированы в `app.py`
- [ ] Используется `.get()` вместо прямого доступа
- [ ] Данные между страницами передаются через `session_state` или `query_params`

### 15.5. UI/UX

- [ ] Таблицы используют `column_config` с моноширинным шрифтом
- [ ] Для выбора используются чекбоксы (не `selection_mode`)
- [ ] Длительные операции имеют прогресс-бар с ETA
- [ ] Все кнопки обёрнуты в `try-except`

### 15.6. Безопасность

- [ ] Валидация входных данных реализована
- [ ] Бэкапы создаются перед деструктивными операциями
- [ ] API-запросы имеют retry с exponential backoff
- [ ] Ошибки логируются, не проглатываются

### 15.7. Git

- [ ] `.gitignore` создан (venv/, data/, .streamlit/secrets.toml)
- [ ] Первый коммит сделан
- [ ] README.md содержит инструкции по запуску

---

## 16. Шаблон минимального приложения {#16-шаблон}

### 16.1. `app.py`

```python
"""
My Streamlit App — минимальный шаблон
"""

import streamlit as st
from pathlib import Path

# Конфигурация страницы
st.set_page_config(
    page_title="My App",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Инициализация session_state
def init_session_state():
    defaults = {
        "current_input": "",
        "results": [],
        "_app_started": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_session_state()

# Sidebar
with st.sidebar:
    st.title("🧪 My App")
    st.markdown("---")
    if st.button("🚪 Выход", use_container_width=True):
        st.stop()

# Главная страница
st.title("🏠 Главная")
st.markdown("Добро пожаловать в My App!")

# Навигация
col1, col2 = st.columns(2)
with col1:
    if st.button("📝 Редактор", use_container_width=True):
        st.switch_page("pages/1_Editor.py")
with col2:
    if st.button("🔍 Поиск", use_container_width=True):
        st.switch_page("pages/2_Search.py")
```

### 16.2. `pages/1_Editor.py`

```python
"""Страница редактора."""

import streamlit as st

st.set_page_config(page_title="Editor", page_icon="📝", layout="wide")
st.title("📝 Редактор")

# Ввод
user_input = st.text_input("Введите данные:", key="editor_input")

if user_input:
    st.session_state.current_input = user_input
    st.success(f"✅ Сохранено: {user_input}")
    
    if st.button("🔍 Искать"):
        st.session_state.search_query = user_input
        st.switch_page("pages/2_Search.py")
```

### 16.3. `pages/2_Search.py`

```python
"""Страница поиска."""

import streamlit as st

st.set_page_config(page_title="Search", page_icon="🔍", layout="wide")
st.title("🔍 Поиск")

# Получаем запрос из session_state
query = st.session_state.get("search_query", "")

if query:
    st.info(f"🔎 Поиск: {query}")
    
    if st.button("🚀 Запустить"):
        with st.status("Поиск...", expanded=True) as status:
            # Имитация длительной операции
            import time
            for i in range(100):
                time.sleep(0.05)
                st.progress((i + 1) / 100)
            
            status.update(label="✅ Готово!", state="complete")
            st.session_state.results = [f"Результат {i}" for i in range(10)]
    
    if st.session_state.results:
        st.write("Результаты:")
        for r in st.session_state.results:
            st.write(f"- {r}")
else:
    st.warning("⚠️ Нет запроса. Вернитесь в редактор.")
```

---

## 17. Инструкции для ИИ-ассистента {#17-ии-ассистент}

> **Этот раздел — системный промпт для ИИ-ассистента, который будет генерировать код в этом стиле.**

### 17.1. Роль и цели

Ты — эксперт по разработке Streamlit-приложений. Твоя задача — генерировать код, соответствующий этой инструкции.

**Принципы работы:**
1. **Следуй 5-слойной архитектуре** — каждый файл в своём слое
2. **Соблюдай принципы ООП** — SoC, инкапсуляция, SRP
3. **Используй защитное программирование** — валидация, try-except, бэкапы
4. **Пиши документацию** — docstrings для всех классов и методов
5. **Думай о пользователе** — понятные сообщения об ошибках, прогресс-бары

### 17.2. Структура ответа

При генерации кода всегда указывай:

```markdown
## 📄 Файл: `путь/к/файлу.py`

**Слой:** Infrastructure / Domain / Data Access / Application / Presentation

**Ответственность:** Краткое описание

**Зависимости:** Список импортов

### Код:
```python
# Полный код файла
```

### Использование:
```python
# Пример использования
```
```

### 17.3. Правила генерации кода

#### 17.3.1. Импорты

```python
# ✅ ПРАВИЛЬНО: импорты из нижних слоёв
from src.utils.logging import StructuredLogger
from src.core.compound import Compound
from src.db.database import DatabaseManager
from src.services.pubchem_client import PubChemClient

# ❌ НЕПРАВИЛЬНО: циклические импорты
from src.ui.pages.1_Editor import some_function  # UI не должен импортировать UI
```

#### 17.3.2. Docstrings

```python
class MyClass:
    """
    Краткое описание класса.
    
    Подробное описание (опционально).
    
    Атрибуты:
        attr1: Описание атрибута
        attr2: Описание атрибута
    
    Методы:
        method1() -> type: Описание метода
        method2(param: type) -> type: Описание метода
    
    Примеры:
        >>> obj = MyClass()
        >>> obj.method1()
        'result'
    """
```

#### 17.3.3. Обработка ошибок

```python
# ✅ ПРАВИЛЬНО: конкретные исключения с логированием
try:
    result = risky_operation()
    logger.info("Операция успешна", result=result)
except ValueError as e:
    logger.error("Невалидные данные", error=str(e))
    raise
except Exception as e:
    logger.error("Непредвиденная ошибка", error=str(e), exc_info=True)
    raise

# ❌ НЕПРАВИЛЬНО: проглатывание ошибок
try:
    result = risky_operation()
except:
    pass  # Никогда так не делай!
```

#### 17.3.4. Session state

```python
# ✅ ПРАВИЛЬНО: инициализация в app.py + безопасный доступ
# app.py
if "my_key" not in st.session_state:
    st.session_state.my_key = default_value

# pages/some_page.py
value = st.session_state.get("my_key", default_value)

# ❌ НЕПРАВИЛЬНО: прямой доступ без инициализации
value = st.session_state.my_key  # Может вызвать AttributeError
```

#### 17.3.5. Streamlit API

```python
# ✅ ПРАВИЛЬНО: современный API
st.data_editor(df, use_container_width=True)
st.iframe(url, height=500)

# ❌ УСТАРЕЛО (но работает)
st.components.v1.iframe(url, height=500)
```

### 17.4. Чек-лист для ИИ-ассистента

Перед выдачей кода проверь:

- [ ] Код соответствует 5-слойной архитектуре
- [ ] Все классы имеют docstrings
- [ ] Есть обработка ошибок (try-except)
- [ ] Есть логирование ключевых операций
- [ ] Session state инициализирован в app.py
- [ ] Используется `.get()` для доступа к session_state
- [ ] Деструктивные операции имеют бэкап
- [ ] API-запросы имеют retry-логику
- [ ] Длительные операции имеют прогресс-бар
- [ ] Код следует стилю black/isort/ruff

### 17.5. Примеры задач

**Задача 1:** "Добавь новую страницу для визуализации данных"

**Правильный подход:**
1. Создать `pages/3_Visualization.py` (Слой 5: Presentation)
2. Если нужна бизнес-логика — создать сервис в `src/services/` (Слой 4)
3. Если нужны новые доменные классы — создать в `src/core/` (Слой 2)
4. Добавить навигацию в `app.py`

**Задача 2:** "Добавь кеширование API-запросов"

**Правильный подход:**
1. Создать `src/utils/cache.py` (Слой 1: Infrastructure)
2. Интегрировать в API-клиент в `src/services/` (Слой 4)
3. Добавить таблицу `cache` в `src/db/schema.sql` (Слой 3)
4. Добавить UI для очистки кеша в `pages/6_Settings.py` (Слой 5)

### 17.6. Запрещённые паттерны

❌ **Никогда не делай:**
- Глобальные переменные для межпоточного общения (используй файловые буферы)
- Прямой доступ к `st.session_state` без инициализации
- Проглатывание ошибок без логирования
- Деструктивные операции без бэкапа
- Циклические импорты между слоями
- Жёстко закодированные API-ключи (используй secrets.toml)
- `use_container_width=True` в новых версиях Streamlit (используй `width="stretch"`)

---

## 📌 Ключевые принципы (кратко)

1. **5-слойная архитектура** — чёткое разделение ответственности
2. **Модульность** — каждый файл в своём слое, явные зависимости
3. **Надёжность** — try-except, бэкапы, retry, валидация
4. **Прозрачность** — логи, прогресс-бары, понятные сообщения
5. **Воспроизводимость** — конфиг в файлах, результаты в БД
6. **Безопасность** — секреты в `.streamlit/secrets.toml`, валидация
7. **Производительность** — кеширование, batch-операции, rate limiting
8. **Тестируемость** — модульные тесты, CI/CD
9. **Развёртываемость** — install.sh/bat, run.sh/bat для пользователя
10. **Документированность** — docstrings, ARCHITECTURE.md, README.md

---

## 📋 Сводка

| Элемент | Решение |
|---------|---------|
| **Архитектура** | 5 слоёв (Infrastructure → Domain → Data Access → Application → Presentation) |
| **Структура** | `src/` с подпапками `core/`, `services/`, `db/`, `ui/`, `utils/` |
| **GUI** | Streamlit multi-page app + sidebar |
| **Состояние** | Базовый: `st.session_state`; Продвинутый: файловые буферы + чекпоинты |
| **Зависимости** | `requirements.txt` + `install.sh`/`install.bat` |
| **Конфигурация** | `.streamlit/config.toml` + `.streamlit/secrets.toml` |
| **БД** | SQLite + `DatabaseManager` + `schema.sql` |
| **Бэкапы** | `DatabaseManager.backup()` перед деструктивными операциями |
| **Логирование** | `StructuredLogger` в JSON-формате |
| **Прогресс** | `ProgressTracker` с ETA |
| **Безопасность** | Валидация, try-except, exponential backoff |
| **Тестирование** | `pytest` + `tests/` (при необходимости) |
| **Развёртывание** | `run.sh`/`run.bat` для пользователя |
| **Химия** | Примеры в разделе 14, не обязательны |

---

**Эта инструкция универсальна и применима к любым Streamlit-приложениям.**
