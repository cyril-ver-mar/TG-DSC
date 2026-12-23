<!-- Source: «General instruction Streamlit 05.08.2026.docx» — English version of the Russian instruction (same structure: 1899 paragraphs, same headings). Reference only. -->

# 🧬 Universal Guide for Building Interactive Streamlit Applications (v1.0)

## 📋 Table of Contents

1. [Scope of Application](#1-scope-of-application)
2. [Project Structure: 5-Layer Architecture](#2-project-structure)
3. [OOP Design Principles](#3-oop-principles)
4. [Dependency Management and Environment](#4-dependencies)
5. [Configuration and Secrets](#5-configuration)
6. [State Management](#6-state-management)
7. [UI/UX and Visualization](#7-visualization)
8. [Data Handling and Database](#8-data)
9. [Logging and Error Handling](#9-logging)
10. [Security and Defensive Programming](#10-security)
11. [Performance Optimization](#11-optimization)
12. [Testing and CI/CD](#12-testing)
13. [Deployment for End Users](#13-deployment)
14. [Examples for Chemical Informatics](#14-chemistry)
15. [Pre-Launch Checklist](#15-checklist)
16. [Minimal Application Template](#16-template)
17. [Instructions for AI Assistant](#17-ai-assistant)

---

## 1. Scope of Application {#1-scope-of-application}

This guide describes universal patterns and principles for building **modular Streamlit applications**. It applies to **any** tasks: data analysis, image processing, modeling, chemical informatics, bioinformatics, finance, etc.

> **Note:** Some examples in Section 14 are specific to chemistry (RDKit, SMILES, PubChem API). They are provided as illustrations of general principles and are **not mandatory** for non-chemical projects.

### 1.1. Key Differences from Jupyter Approach

| Aspect | Jupyter Notebook | Streamlit Application |
|--------|------------------|----------------------|
| **Structure** | Single `.ipynb` file | Multi-page application (`pages/`) |
| **State** | Global variables | `st.session_state` + file buffers |
| **Launch** | `Run All` in cells | `streamlit run app.py` |
| **Multithreading** | Not required | Needed for HTTP servers, background tasks |
| **Navigation** | Tabs (`widgets.Tab`) | Multi-page app + sidebar |
| **Deployment** | Run notebook | `run.sh` / `run.bat` for end users |

---

## 2. Project Structure: 5-Layer Architecture {#2-project-structure}

### 2.1. Recommended Folder Structure

```
📁 my_streamlit_app/
├── 📄 app.py                          # Entry point (Streamlit root)
├── 📄 run.sh / run.bat                # Launch scripts for users
├── 📄 install.sh / install.bat        # Installation scripts
├── 📄 requirements.txt                # Dependencies
├── 📄 requirements-dev.txt            # Dev dependencies (pytest, black, ruff)
├── 📄 pyproject.toml                  # black/isort/ruff configuration
├── 📄 README.md                       # Documentation
├── 📄 .gitignore                      # Git ignore
├── 📁 .streamlit/
│   ├── 📄 config.toml                 # Streamlit config (theme, port)
│   └── 📄 secrets.toml                # API keys (DO NOT commit!)
├── 📁 src/                            # Source code (5 layers)
│   ├── 📁 core/                       # Layer 2: Domain model
│   ├── 📁 services/                   # Layer 3: Business logic
│   ├── 📁 db/                         # Layer 4: Data access
│   ├── 📁 ui/                         # Layer 5: Presentation
│   │   ├── 📁 pages/                  # Streamlit pages
│   │   ├── 📁 components/             # Reusable components
│   │   └── 📁 styles/                 # CSS styles
│   └── 📁 utils/                      # Layer 1: Infrastructure
├── 📁 data/                           # Data (DB, cache, logs)
├── 📁 exports/                        # Exported files
├── 📁 tests/                          # Tests
└── 📁 docs/
    └── 📄 ARCHITECTURE.md             # Documentation for AI assistants
```

### 2.2. 5-Layer Model (Adapted for Streamlit)

```
┌─────────────────────────────────────────────────────────┐
│  5. Presentation Layer (src/ui/)                        │
│     Streamlit pages, components, styles                 │
├─────────────────────────────────────────────────────────┤
│  4. Application Layer (src/services/)                   │
│     Orchestration, API clients, business logic          │
├─────────────────────────────────────────────────────────┤
│  3. Data Access Layer (src/db/)                         │
│     DatabaseManager, repositories, migrations           │
├─────────────────────────────────────────────────────────┤
│  2. Domain Layer (src/core/)                            │
│     Domain classes, validators, rules                   │
├─────────────────────────────────────────────────────────┤
│  1. Infrastructure Layer (src/utils/)                   │
│     Logging, timers, cache, buffers, config             │
└─────────────────────────────────────────────────────────┘
```

### 2.3. Layer Descriptions

#### Layer 1: Infrastructure Layer (`src/utils/`)
**Responsibility:** Low-level operations, independent of domain.

**Typical modules:**
- `timing.py` — operation timers
- `progress.py` — progress bars with ETA
- `logging.py` — structured JSON logs
- `cache.py` — request caching
- `file_buffer.py` — file buffers for inter-thread communication
- `checkpoint.py` — state restoration

**Principle:** This layer doesn't know about business logic. It works only with file system, time, and configuration.

#### Layer 2: Domain Layer (`src/core/`)
**Responsibility:** Domain models and rules.

**Typical classes:**
- `Compound`, `Assay`, `Source`, `Project` (for chemistry)
- `Customer`, `Order`, `Product` (for e-commerce)
- `Image`, `Annotation`, `Model` (for CV)

**Principle:** Classes in this layer encapsulate external library complexity and provide clean API. They **don't know** about Streamlit, database, or file system.

#### Layer 3: Data Access Layer (`src/db/`)
**Responsibility:** Abstract data storage from business logic.

**Typical classes:**
- `DatabaseManager` — CRUD operations with SQLite
- `schema.sql` — database schema
- Concrete repository implementations

**Principle:** Repository pattern. Business logic depends on abstraction, not concrete implementation.

#### Layer 4: Application Layer (`src/services/`)
**Responsibility:** Orchestration, external APIs, complex business logic.

**Typical classes:**
- `PubChemClient`, `PubMedClient` — API clients
- `SimilarityService`, `AssayFetcher` — services
- `ZoteroClient` — integrations

**Principle:** Single entry point for all external interactions. All API requests, rate limiting, retry logic — here.

#### Layer 5: Presentation Layer (`src/ui/`)
**Responsibility:** User interaction through Streamlit.

**Typical components:**
- `pages/1_Editor.py`, `pages/2_Search.py` — pages
- `components/jsme_editor.py`, `components/molecule_view.py` — components
- `styles/custom.css` — styles

**Principle:** This layer **only** displays data and accepts input. It doesn't contain business logic or file operations. All actions are delegated to lower layers.

### 2.4. Structure Principles

- **Modularity:** Each file — one responsibility
- **Explicit dependencies:** Imports only from lower layers
- **No circular dependencies:** `ui/` → `services/` → `db/` → `core/` → `utils/`
- **Entry point:** `app.py` — only initialization and navigation
- **Multi-page app:** Each page in `pages/` with numeric prefix

---

## 3. OOP Design Principles {#3-oop-principles}

### 3.1. Fundamental Principles

| № | Principle | Description |
|---|-----------|-------------|
| 1 | **Separation of Concerns (SoC)** | Each class is responsible strictly for its own area |
| 2 | **Encapsulation** | Implementation details are hidden, interface is minimal |
| 3 | **Delegation** | Complex tasks are delegated to specialized classes |
| 4 | **Single Responsibility (SRP)** | A method has one reason to change |
| 5 | **Open/Closed (OCP)** | System is open for extension, closed for modification |
| 6 | **Dependency Inversion (DIP)** | Business logic depends on abstractions, not implementations |

### 3.2. Data Design Principles

| № | Principle | Description |
|---|-----------|-------------|
| 7 | **Guaranteed Backup** | ANY database change is preceded by creating a copy |
| 8 | **Canonical Form and Deduplication** | All data is stored in canonical form |
| 9 | **Lazy Evaluation** | Heavy properties are computed on demand and cached |
| 10 | **Batch Operations** | Mass operations with one backup, not one by one |
| 11 | **Transaction Atomicity** | Groups of changes — all or nothing |

### 3.3. Defensive Programming Principles

| № | Principle | Description |
|---|-----------|-------------|
| 12 | **Input Validation** | All input data is validated at initialization |
| 13 | **Soft Exit** | All errors are handled, application doesn't crash |
| 14 | **Full Traceability** | Every action is logged with time and context |
| 15 | **Exception Handling** | No error should be "swallowed" silently |
| 16 | **Exponential Backoff** | Retry with increasing delay for API requests |

### 3.4. Streamlit-Specific Principles

| № | Principle | Description |
|---|-----------|-------------|
| 17 | **Session State Initialization** | All keys are initialized in `app.py` before use |
| 18 | **Safe Access** | Use `.get()` instead of direct key access |
| 19 | **Resource Caching** | `@st.cache_resource` for heavy objects (DB, clients) |
| 20 | **Avoid Global Variables** | Use file buffers for inter-thread communication |
| 21 | **Startup Cleanup** | Reset user data on first launch |
| 22 | **Modern API** | Use `width="stretch"` instead of deprecated `use_container_width` |

---

## 4. Dependency Management and Environment {#4-dependencies}

### 4.1. `requirements.txt` File

```text
# Core
streamlit>=1.38.0
pandas>=2.0.0
numpy>=1.24.0
requests>=2.31.0
Pillow>=10.0.0
tqdm>=4.66.0

# Specialized (uncomment if needed)
# rdkit>=2024.3.1          # Chemical informatics
# py3Dmol>=2.0.0           # 3D visualization
# scikit-learn>=1.3.0      # ML
# scipy>=1.11.0            # Scientific computing
```

### 4.2. Installation Script `install.sh` (Linux/macOS)

```bash
#!/bin/bash

echo "🔧 Installing application..."

# Check Python version
REQUIRED_PYTHON="python3.11"
if ! command -v $REQUIRED_PYTHON &> /dev/null; then
    echo "❌ Python 3.11 not found!"
    echo "💡 Install: brew install python@3.11"
    exit 1
fi

# Create virtual environment
$REQUIRED_PYTHON -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create directories
mkdir -p data exports data/logs

echo "✅ Installation completed!"
echo "🚀 Launch: ./run.sh"
```

### 4.3. Installation Script `install.bat` (Windows)

```batch
@echo off
echo Installing application...

python -m venv venv
call venv\Scripts\activate.bat

python -m pip install --upgrade pip
pip install -r requirements.txt

if not exist data mkdir data
if not exist exports mkdir exports

echo.
echo ✅ Installation completed!
echo 🚀 Launch: run.bat
pause
```

### 4.4. Launch Script `run.sh`

```bash
#!/bin/bash

# Check venv
if [ ! -d "venv" ]; then
    echo "❌ venv not found! Run ./install.sh"
    exit 1
fi

source venv/bin/activate

# Cleanup function on exit
cleanup() {
    echo ""
    echo "🧹 Stopping server..."
    if lsof -ti:8501 >/dev/null 2>&1; then
        kill $(lsof -ti:8501) 2>/dev/null
    fi
    deactivate 2>/dev/null
    echo "✅ Port 8501 released"
    exit 0
}

trap cleanup SIGINT SIGTERM EXIT HUP

# Open browser
(sleep 3 && open http://localhost:8501) &

# Launch Streamlit
streamlit run app.py

cleanup
```

### 4.5. API Version Compatibility

```python
# Try-except pattern for changing Streamlit API
try:
    st.iframe(url, height=500)  # New API (1.38+)
except AttributeError:
    st.components.v1.iframe(url, height=500)  # Old API

# Pattern for parameters
try:
    st.data_editor(df, selection_mode="multi")  # New API
except TypeError:
    # Fallback to checkboxes in DataFrame
    df["Select"] = False
    result = st.data_editor(df, column_config={
        "Select": st.column_config.CheckboxColumn("Select")
    })
```

---

## 5. Configuration and Secrets {#5-configuration}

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
shutdownTimeout = 1800  # Auto-close after 30 min of inactivity

[browser]
gatherUsageStats = false
```

### 5.2. `.streamlit/secrets.toml`

```toml
# API keys (DO NOT commit to git!)
[pubchem]
api_key = ""

[pubmed]
api_key = ""

[zotero]
api_key = ""
library_id = ""
library_type = "user"
```

### 5.3. Accessing Secrets in Code

```python
import streamlit as st

# Safe access to secrets
api_key = st.secrets.get("pubchem", {}).get("api_key", "")
if not api_key:
    st.warning("⚠️ API key not configured in .streamlit/secrets.toml")
```

### 5.4. Configuration Validation

```python
def validate_config():
    """Checks for all necessary configurations."""
    errors = []
    
    if not Path(".streamlit/config.toml").exists():
        errors.append("Missing .streamlit/config.toml")
    
    if not Path(".streamlit/secrets.toml").exists():
        errors.append("Missing .streamlit/secrets.toml")
    
    if errors:
        raise RuntimeError("❌ Configuration errors:\n" + "\n".join(errors))
```

---

## 6. State Management {#6-state-management}

### 6.1. Basic Level: `st.session_state`

**When to use:** For simple applications without background tasks and multithreading.

#### 6.1.1. Initialization in `app.py`

```python
# app.py
import streamlit as st

def init_session_state():
    """Initializes ALL session_state keys."""
    defaults = {
        # User data
        "current_input": "",
        "results": [],
        "selected_items": [],
        
        # Parameters
        "threshold": 80,
        "mw_range": (0, 1000),
        
        # Service
        "session_initialized": True,
        "_app_started": False,
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_session_state()
```

#### 6.1.2. Safe Access

```python
# ❌ BAD: can cause AttributeError
if st.session_state.current_input:
    process(st.session_state.current_input)

# ✅ GOOD: safe access via .get()
current_input = st.session_state.get("current_input", "")
if current_input:
    process(current_input)
```

#### 6.1.3. Passing Data Between Pages

```python
# Page 1 (Editor)
st.session_state.query_data = "some_value"
st.switch_page("pages/2_Search.py")

# Page 2 (Search)
query_data = st.session_state.get("query_data", "")
```

**Alternative:** Via `st.query_params` for URL parameters:

```python
# Page 1
st.query_params["query"] = "some_value"
st.switch_page("pages/2_Search.py")

# Page 2
query = st.query_params.get("query", "")
st.query_params.clear()  # Clear after use
```

### 6.2. Advanced Level: File Buffers and Checkpoints

**When to use:**
- ✅ There are background tasks (HTTP servers, multithreading)
- ✅ Need to survive application restart
- ✅ Need to log operation history
- ❌ NOT needed for simple applications

#### 6.2.1. File Buffer for Inter-Thread Communication

```python
# src/utils/file_buffer.py
import json
import tempfile
import time
import threading
from pathlib import Path

class FileBuffer:
    """
    File buffer for communication between threads.
    HTTP server (background) writes → Streamlit (main) reads.
    """
    
    def __init__(self, buffer_path: str = "data/buffer.json"):
        self.buffer_path = Path(buffer_path)
        self.buffer_path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
    
    def write(self, data: dict) -> bool:
        """Atomic write via tempfile + rename."""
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
        """Read with locking."""
        if not self.buffer_path.exists():
            return {}
        with self.lock:
            with open(self.buffer_path, 'r', encoding='utf-8') as f:
                return json.load(f)
```

#### 6.2.2. Checkpoints for State Restoration

```python
# src/utils/checkpoint.py
class CheckpointManager:
    """Save application state for restoration after restart."""
    
    def __init__(self, db):
        self.db = db
    
    def save(self, page: str, state: dict) -> bool:
        """Saves checkpoint to SQLite."""
        try:
            self.db.execute(
                "INSERT INTO checkpoints (page, state_json, created_at) VALUES (?, ?, ?)",
                (page, json.dumps(state), time.time())
            )
            return True
        except Exception:
            return False
    
    def load_latest(self) -> dict:
        """Loads the latest checkpoint."""
        row = self.db.execute(
            "SELECT state_json FROM checkpoints ORDER BY created_at DESC LIMIT 1"
        ).fetchone()
        return json.loads(row["state_json"]) if row else {}
```

#### 6.2.3. Integration into Application

```python
# app.py
from src.utils.checkpoint import CheckpointManager

# On startup — try to restore state
if not st.session_state._app_started:
    checkpoint_mgr = CheckpointManager(db)
    restored = checkpoint_mgr.load_latest()
    if restored:
        for key, value in restored.items():
            if key not in st.session_state:
                st.session_state[key] = value
    st.session_state._app_started = True

# After significant operations — save checkpoint
def on_significant_action():
    # ... logic ...
    checkpoint_mgr.save("current_page", dict(st.session_state))
```

---

## 7. UI/UX and Visualization {#7-visualization}

### 7.1. Visualization Principles

| № | Principle | Description |
|---|-----------|-------------|
| 1 | **Color Coding** | Different statuses — different colors (Active=green, Inactive=red) |
| 2 | **Monospace Font** | For technical data (SMILES, CID, DOI, paths) |
| 3 | **Pagination** | Virtual scroll for large tables |
| 4 | **Style Consistency** | Same color schemes across all tables |
| 5 | **Informativeness** | Show all relevant metadata |
| 6 | **Interactivity** | Checkboxes for selection, sliders for parameters |
| 7 | **Progress with ETA** | For long operations (>5 sec) |

### 7.2. Tables with Checkboxes

```python
# src/ui/components/styled_table.py
import pandas as pd
import streamlit as st

class StyledTable:
    """Styled tables with checkboxes for selection."""
    
    def render_with_selection(self, df: pd.DataFrame) -> list:
        """Displays table with checkboxes, returns selected indices."""
        df_with_check = df.copy()
        df_with_check.insert(0, "Select", False)
        
        column_config = {
            "Select": st.column_config.CheckboxColumn(
                "Select",
                help="Check rows for actions",
                default=False,
            ),
            # Monospace font for technical columns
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
            use_container_width=True,  # or width="stretch" for new versions
            hide_index=True,
            num_rows="fixed",
        )
        
        return result[result["Select"]].index.tolist()
```

### 7.3. Progress Bar with ETA

```python
# src/utils/progress.py
import time
import streamlit as st

class ProgressTracker:
    """Interactive progress bar with ETA."""
    
    def __init__(self, total: int, operation_name: str = "Processing"):
        self.total = total
        self.operation_name = operation_name
        self.start_time = time.time()
        self.progress_placeholder = st.empty()
        self.status_placeholder = st.empty()
    
    def update(self, current: int):
        """Updates progress and redraws."""
        progress = current / self.total if self.total > 0 else 0
        elapsed = time.time() - self.start_time
        
        # Calculate ETA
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
            f"⏱️ **Elapsed:** {self._format_time(elapsed)} | **Remaining:** {eta_str}"
        )
    
    def complete(self):
        """Completes the operation."""
        elapsed = time.time() - self.start_time
        self.progress_placeholder.progress(1.0, text=f"✅ Completed")
        self.status_placeholder.markdown(f"✅ **Total:** {self._format_time(elapsed)}")
    
    @staticmethod
    def _format_time(seconds: float) -> str:
        if seconds < 60:
            return f"{seconds:.1f} sec"
        elif seconds < 3600:
            return f"{int(seconds // 60)} min {int(seconds % 60)} sec"
        else:
            return f"{int(seconds // 3600)} h {int((seconds % 3600) // 60)} min"
```

### 7.4. Wrapper for Long Operations

```python
# Pattern try-finally for guaranteed time display
def long_running_operation(items):
    tracker = ProgressTracker(len(items), "Processing")
    start_time = time.time()
    
    try:
        for i, item in enumerate(items):
            # ... processing ...
            tracker.update(i + 1)
        
        tracker.complete()
    except Exception as e:
        tracker.error(str(e))
        raise
    finally:
        # Guaranteed time display even on error
        elapsed = time.time() - start_time
        print(f"⏱️ Total time: {ProgressTracker._format_time(elapsed)}")
```

### 7.5. Multi-Page Navigation

```python
# app.py
st.set_page_config(
    page_title="My App",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Sidebar with navigation
with st.sidebar:
    st.title("🧪 My App")
    st.markdown("---")
    
    # Exit button
    if st.button("🚪 Exit", use_container_width=True):
        st.stop()

# Main page
st.title("🏠 Home")
st.markdown("Welcome to My App!")

# Navigation
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("📝 Editor", use_container_width=True):
        st.switch_page("pages/1_Editor.py")
with col2:
    if st.button("🔍 Search", use_container_width=True):
        st.switch_page("pages/2_Search.py")
```

---

## 8. Data Handling and Database {#8-data}

### 8.1. DatabaseManager Pattern

```python
# src/db/database.py
import sqlite3
from contextlib import contextmanager
from pathlib import Path

class DatabaseManager:
    """SQLite database manager."""
    
    def __init__(self, db_path: str = "data/app.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.schema_path = Path(__file__).parent / "schema.sql"
    
    @contextmanager
    def get_connection(self):
        """Context manager for connections."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
        finally:
            conn.close()
    
    def initialize(self):
        """Creates tables from schema.sql."""
        with open(self.schema_path, "r", encoding="utf-8") as f:
            schema = f.read()
        with self.get_connection() as conn:
            conn.executescript(schema)
    
    def backup(self) -> Path:
        """Creates DB backup (call BEFORE destructive operations)."""
        import shutil
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = self.db_path.parent / f"backup_{timestamp}.db"
        shutil.copy2(self.db_path, backup_path)
        return backup_path
    
    def add_item(self, item) -> int:
        """Adds item. If duplicate — returns existing ID."""
        with self.get_connection() as conn:
            try:
                cursor = conn.execute(
                    "INSERT INTO items (unique_key, data) VALUES (?, ?)",
                    (item.unique_key, item.to_json())
                )
                conn.commit()
                return cursor.lastrowid
            except sqlite3.IntegrityError:
                # Duplicate — return existing ID
                row = conn.execute(
                    "SELECT id FROM items WHERE unique_key = ?",
                    (item.unique_key,)
                ).fetchone()
                return row["id"]
    
    def delete_item(self, item_id: int) -> bool:
        """Deletes item WITH BACKUP."""
        self.backup()  # Guaranteed backup!
        with self.get_connection() as conn:
            cursor = conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
            conn.commit()
            return cursor.rowcount > 0
```

### 8.2. Database Schema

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

-- Table for API request cache
CREATE TABLE IF NOT EXISTS cache (
    request_hash TEXT UNIQUE NOT NULL,
    response_data TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table for checkpoints
CREATE TABLE IF NOT EXISTS checkpoints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    state_json TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 8.3. API Request Caching

```python
# src/utils/cache.py
import hashlib

class RequestCache:
    """HTTP request cache in SQLite (permanent, no TTL)."""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def _hash(self, url: str) -> str:
        return hashlib.md5(url.encode()).hexdigest()
    
    def get(self, url: str):
        """Gets cached response."""
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT response_data FROM cache WHERE request_hash = ?",
                (self._hash(url),)
            ).fetchone()
            return json.loads(row["response_data"]) if row else None
    
    def set(self, url: str, response: dict):
        """Saves response to cache."""
        with self.db.get_connection() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO cache (request_hash, response_data) VALUES (?, ?)",
                (self._hash(url), json.dumps(response))
            )
            conn.commit()
```

---

## 9. Logging and Error Handling {#9-logging}

### 9.1. Structured Logger

```python
# src/utils/logging.py
import json
from datetime import datetime
from pathlib import Path

class StructuredLogger:
    """Logger with JSON format for structured logs."""
    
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

### 9.2. Error Handling in UI

```python
# Every button with long operation — in try-except
if st.button("🚀 Run"):
    try:
        with st.status("Processing...", expanded=True) as status:
            result = long_operation()
            status.update(label="✅ Done!", state="complete")
    except Exception as e:
        st.error(f"❌ Error: {e}")
        st.exception(e)  # Shows full traceback
```

### 9.3. Retry with Exponential Backoff

```python
# src/services/api_client.py
import time
import requests

class APIClient:
    """API client with retry logic."""
    
    MAX_RETRIES = 3
    BASE_DELAY = 1  # seconds
    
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
        
        raise RuntimeError(f"Failed to complete request after {self.MAX_RETRIES} attempts")
```

---

## 10. Security and Defensive Programming {#10-security}

### 10.1. Input Validation

```python
# src/core/validators.py
class Validator:
    """Input data validators."""
    
    @staticmethod
    def validate_smiles(smiles: str) -> bool:
        """Validate SMILES via RDKit."""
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

### 10.2. Lazy Evaluation

```python
# src/core/domain_model.py
class DataWrapper:
    """Wrapper with lazy evaluation of heavy properties."""
    
    def __init__(self, raw_data: str):
        self._raw = raw_data
        self._expensive_property = None  # Cache
    
    @property
    def expensive_property(self):
        """Computed only on first access."""
        if self._expensive_property is None:
            self._expensive_property = self._compute_expensive()
        return self._expensive_property
    
    def _compute_expensive(self):
        # Heavy computation
        return complex_calculation(self._raw)
```

### 10.3. Guaranteed Backup

```python
# Pattern: backup BEFORE destructive operation
def delete_all_data(db: DatabaseManager):
    """Deletes all data WITH BACKUP."""
    backup_path = db.backup()  # First backup!
    print(f"💾 Backup created: {backup_path}")
    
    with db.get_connection() as conn:
        conn.execute("DELETE FROM items")
        conn.commit()
    
    print("✅ All data deleted")
```

---

## 11. Performance Optimization {#11-optimization}

### 11.1. Resource Caching

```python
import streamlit as st

# ✅ GOOD: heavy objects are cached
@st.cache_resource
def get_database():
    """Created once for entire application."""
    db = DatabaseManager()
    db.initialize()
    return db

# ✅ GOOD: data cached with TTL
@st.cache_data(ttl=3600)  # 1 hour
def fetch_expensive_data(query: str):
    """Recalculated no more than once per hour."""
    return expensive_computation(query)
```

### 11.2. Batch Operations

```python
# One backup for entire mass operation
def add_batch(items: list, db: DatabaseManager):
    """Adds multiple items with ONE backup."""
    db.backup()  # One backup before entire operation
    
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
                continue  # Skip duplicates
        conn.commit()
    
    return added
```

### 11.3. Rate Limiting for API

```python
class RateLimitedClient:
    """API client with request frequency limiting."""
    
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

## 12. Testing and CI/CD {#12-testing}

### 12.1. Test Structure

```
tests/
├── test_database.py       # DB tests
├── test_services.py       # Service tests
├── test_core.py           # Domain class tests
└── test_ui.py             # UI component tests
```

### 12.2. Example Test

```python
# tests/test_database.py
import pytest
from src.db.database import DatabaseManager
from src.core.compound import Compound

def test_add_compound():
    """Test adding compound."""
    db = DatabaseManager(db_path="data/test.db")
    db.initialize()
    
    compound = Compound(smiles="CCO")
    compound_id = db.add_compound(compound)
    
    assert compound_id > 0
    
    # Check deduplication
    compound_id_2 = db.add_compound(compound)
    assert compound_id_2 == compound_id
    
    # Cleanup
    Path("data/test.db").unlink()

def test_invalid_smiles():
    """Test validation of invalid SMILES."""
    with pytest.raises(ValueError):
        Compound(smiles="invalid_smiles")
```

### 12.3. Running Tests

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

### 12.4. CI/CD (Optional)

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

## 13. Deployment for End Users {#13-deployment}

> **Section goal:** Provide step-by-step instructions for people without programming experience.

### 13.1. What Users Need

1. **Python 3.11** — download from [python.org](https://www.python.org/downloads/)
2. **Terminal** — already in macOS/Linux, for Windows — PowerShell or Command Prompt
3. **Application folder** — get from developer (ZIP or git clone)

### 13.2. Step-by-Step Instructions for Users

#### Step 1: Install Python

**macOS:**
```bash
# Via Homebrew (recommended)
brew install python@3.11
```

**Windows:**
1. Download installer from [python.org/downloads](https://www.python.org/downloads/)
2. During installation **MUST** check "Add Python to PATH"
3. Verify in command prompt: `python --version`

#### Step 2: Unpack Application

```bash
# Unpack ZIP archive to convenient location
# For example: C:\Users\Name\Documents\MyApp\
```

#### Step 3: Install Dependencies

**macOS/Linux:**
```bash
cd path/to/application
chmod +x install.sh
./install.sh
```

**Windows:**
```batch
cd path\to\application
install.bat
```

#### Step 4: Launch

**macOS/Linux:**
```bash
./run.sh
```

**Windows:**
```batch
run.bat
```

**What will happen:**
1. Browser opens at `http://localhost:8501`
2. Application is ready to use

#### Step 5: Stop

- Press `Ctrl+C` in terminal
- Or close terminal tab

### 13.3. Solving Typical Problems

| Problem | Solution |
|---------|----------|
| `python: command not found` | Install Python 3.11, restart terminal |
| `permission denied: ./run.sh` | Run `chmod +x run.sh` |
| `port 8501 already in use` | Close other app on port 8501 or change port in `.streamlit/config.toml` |
| `ModuleNotFoundError` | Run `./install.sh` again |
| Application doesn't open | Check Python is 3.11 (not 3.13+), run `python --version` |

### 13.4. Updating Application

```bash
# If application received via git
cd path/to/application
git pull
./install.sh  # Reinstall dependencies
```

### 13.5. Removing Application

```bash
# Just delete application folder
rm -rf path/to/application
```

---

## 14. Examples for Chemical Informatics {#14-chemistry}

> **Note:** This section contains chemistry-specific examples. They illustrate general principles from sections above and are **not mandatory** for non-chemical projects.

### 14.1. Domain Class `Compound` (Domain Layer)

```python
# src/core/compound.py
from dataclasses import dataclass, field
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

@dataclass
class Compound:
    """Domain class for chemical compound with lazy evaluation."""
    
    smiles: str
    cid: int = None
    molecular_weight: float = field(init=False)
    molecular_formula: str = field(init=False)
    inchi_key: str = field(init=False)
    
    def __post_init__(self):
        """Validation and property computation at creation."""
        mol = Chem.MolFromSmiles(self.smiles)
        if mol is None:
            raise ValueError(f"Invalid SMILES: {self.smiles}")
        
        # Canonical SMILES
        self.smiles = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
        
        # Lazy property computation
        self.molecular_weight = rdMolDescriptors.CalcExactMolWt(mol)
        self.molecular_formula = rdMolDescriptors.CalcMolFormula(mol)
        self.inchi_key = Chem.MolToInchiKey(mol)
    
    @classmethod
    def from_pubchem_data(cls, data: dict) -> "Compound":
        """Create from PubChem API data."""
        return cls(
            smiles=data.get("IsomericSMILES") or data.get("SMILES"),
            cid=data.get("CID"),
            molecular_weight=float(data.get("MolecularWeight", 0)),
            molecular_formula=data.get("MolecularFormula"),
        )
```

### 14.2. 2D Molecule Visualization

```python
# src/ui/components/molecule_view.py
import streamlit as st
from rdkit import Chem
from rdkit.Chem import Draw
from PIL import Image
import io

class MoleculeView:
    """Component for 2D molecule visualization."""
    
    def render(self, smiles: str, width: int = 300, height: int = 300):
        """Displays 2D structure."""
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            st.error(f"❌ Invalid SMILES: {smiles}")
            return
        
        # Generate image
        img = Draw.MolToImage(mol, size=(width, height))
        
        # Convert to bytes for Streamlit
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        
        st.image(buf, width=width)
```

### 14.3. PubChem API Client

```python
# src/services/pubchem_client.py
import requests
from src.utils.cache import RequestCache
from src.utils.logging import StructuredLogger

class PubChemClient:
    """PubChem PUG REST API client with caching."""
    
    BASE_URL = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
    RATE_LIMIT_DELAY = 0.2  # 200ms between requests
    
    def __init__(self, cache: RequestCache):
        self.cache = cache
        self.logger = StructuredLogger("pubchem_client")
        self._last_request = 0
    
    def get_compound_by_cid(self, cid: int) -> dict:
        """Gets compound by CID with caching."""
        url = f"{self.BASE_URL}/compound/cid/{cid}/property/MolecularFormula,MolecularWeight,IsomericSMILES/JSON"
        
        # Check cache
        cached = self.cache.get(url)
        if cached:
            return cached
        
        # Rate limiting
        elapsed = time.time() - self._last_request
        if elapsed < self.RATE_LIMIT_DELAY:
            time.sleep(self.RATE_LIMIT_DELAY - elapsed)
        
        # Request
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        # Cache
        self.cache.set(url, result)
        self._last_request = time.time()
        
        return result
```

### 14.4. Similar Structure Search

```python
# src/services/similarity.py
from src.utils.progress import ProgressTracker

class SimilarityService:
    """Similar structure search service."""
    
    def search_similar(self, smiles: str, threshold: float = 80, max_results: int = 500):
        """Searches similar structures with progress bar."""
        tracker = ProgressTracker(max_results, "Searching similar")
        
        # Start search
        listkey = self.pubchem.fast_similarity_2d(smiles, threshold)
        cids = self.pubchem.get_listkey_page(listkey, count=max_results)
        
        compounds = []
        for i, cid in enumerate(cids):
            tracker.update(i + 1)
            
            data = self.pubchem.get_compound_by_cid(cid)
            compound = Compound.from_pubchem_data(data)
            
            # Filter by MW (example)
            if 0 <= compound.molecular_weight <= 1000:
                compounds.append(compound)
        
        tracker.complete()
        return compounds
```

### 14.5. Export Sources to BibTeX

```python
# src/core/source.py
@dataclass
class Source:
    """Bibliographic source."""
    
    pubmed_id: int
    title: str
    authors: list
    journal: str
    year: int
    doi: str = None
    
    def to_bibtex(self) -> str:
        """Export to BibTeX format."""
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

### 14.6. Cyrillic to SMILES Conversion

```python
def cyrillic_to_latin(text: str) -> str:
    """Converts Cyrillic characters to Latin (visual correspondence)."""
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

## 15. Pre-Launch Checklist {#15-checklist}

### 15.1. Project Structure

- [ ] Folder structure created according to section 2
- [ ] All `__init__.py` files created
- [ ] `app.py` contains `st.set_page_config()`
- [ ] Pages in `pages/` have numeric prefixes

### 15.2. Dependencies

- [ ] `requirements.txt` created and up to date
- [ ] `requirements-dev.txt` created (if tests needed)
- [ ] `install.sh` / `install.bat` work
- [ ] `run.sh` / `run.bat` work

### 15.3. Configuration

- [ ] `.streamlit/config.toml` created
- [ ] `.streamlit/secrets.toml` created (and added to `.gitignore`)
- [ ] All API keys verified

### 15.4. State

- [ ] All `session_state` keys initialized in `app.py`
- [ ] `.get()` used instead of direct access
- [ ] Data between pages passed via `session_state` or `query_params`

### 15.5. UI/UX

- [ ] Tables use `column_config` with monospace font
- [ ] Checkboxes used for selection (not `selection_mode`)
- [ ] Long operations have progress bar with ETA
- [ ] All buttons wrapped in `try-except`

### 15.6. Security

- [ ] Input validation implemented
- [ ] Backups created before destructive operations
- [ ] API requests have retry with exponential backoff
- [ ] Errors logged, not swallowed

### 15.7. Git

- [ ] `.gitignore` created (venv/, data/, .streamlit/secrets.toml)
- [ ] First commit made
- [ ] README.md contains launch instructions

---

## 16. Minimal Application Template {#16-template}

### 16.1. `app.py`

```python
"""
My Streamlit App — minimal template
"""

import streamlit as st
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="My App",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Session state initialization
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
    if st.button("🚪 Exit", use_container_width=True):
        st.stop()

# Main page
st.title("🏠 Home")
st.markdown("Welcome to My App!")

# Navigation
col1, col2 = st.columns(2)
with col1:
    if st.button("📝 Editor", use_container_width=True):
        st.switch_page("pages/1_Editor.py")
with col2:
    if st.button("🔍 Search", use_container_width=True):
        st.switch_page("pages/2_Search.py")
```

### 16.2. `pages/1_Editor.py`

```python
"""Editor page."""

import streamlit as st

st.set_page_config(page_title="Editor", page_icon="📝", layout="wide")
st.title("📝 Editor")

# Input
user_input = st.text_input("Enter data:", key="editor_input")

if user_input:
    st.session_state.current_input = user_input
    st.success(f"✅ Saved: {user_input}")
    
    if st.button("🔍 Search"):
        st.session_state.search_query = user_input
        st.switch_page("pages/2_Search.py")
```

### 16.3. `pages/2_Search.py`

```python
"""Search page."""

import streamlit as st

st.set_page_config(page_title="Search", page_icon="🔍", layout="wide")
st.title("🔍 Search")

# Get query from session_state
query = st.session_state.get("search_query", "")

if query:
    st.info(f"🔎 Search: {query}")
    
    if st.button("🚀 Run"):
        with st.status("Searching...", expanded=True) as status:
            # Simulate long operation
            import time
            for i in range(100):
                time.sleep(0.05)
                st.progress((i + 1) / 100)
            
            status.update(label="✅ Done!", state="complete")
            st.session_state.results = [f"Result {i}" for i in range(10)]
    
    if st.session_state.results:
        st.write("Results:")
        for r in st.session_state.results:
            st.write(f"- {r}")
else:
    st.warning("⚠️ No query. Return to editor.")
```

---

## 17. Instructions for AI Assistant {#17-ai-assistant}

> **This section is a system prompt for AI assistant that will generate code in this style.**

### 17.1. Role and Goals

You are an expert in Streamlit application development. Your task is to generate code that follows this guide.

**Work principles:**
1. **Follow 5-layer architecture** — each file in its layer
2. **Follow OOP principles** — SoC, encapsulation, SRP
3. **Use defensive programming** — validation, try-except, backups
4. **Write documentation** — docstrings for all classes and methods
5. **Think about user** — clear error messages, progress bars

### 17.2. Response Structure

When generating code, always specify:

```markdown
## 📄 File: `path/to/file.py`

**Layer:** Infrastructure / Domain / Data Access / Application / Presentation

**Responsibility:** Brief description

**Dependencies:** List of imports

### Code:
```python
# Full file code
```

### Usage:
```python
# Usage example
```
```

### 17.3. Code Generation Rules

#### 17.3.1. Imports

```python
# ✅ CORRECT: imports from lower layers
from src.utils.logging import StructuredLogger
from src.core.compound import Compound
from src.db.database import DatabaseManager
from src.services.pubchem_client import PubChemClient

# ❌ WRONG: circular imports
from src.ui.pages.1_Editor import some_function  # UI shouldn't import UI
```

#### 17.3.2. Docstrings

```python
class MyClass:
    """
    Brief class description.
    
    Detailed description (optional).
    
    Attributes:
        attr1: Attribute description
        attr2: Attribute description
    
    Methods:
        method1() -> type: Method description
        method2(param: type) -> type: Method description
    
    Examples:
        >>> obj = MyClass()
        >>> obj.method1()
        'result'
    """
```

#### 17.3.3. Error Handling

```python
# ✅ CORRECT: specific exceptions with logging
try:
    result = risky_operation()
    logger.info("Operation successful", result=result)
except ValueError as e:
    logger.error("Invalid data", error=str(e))
    raise
except Exception as e:
    logger.error("Unexpected error", error=str(e), exc_info=True)
    raise

# ❌ WRONG: swallowing errors
try:
    result = risky_operation()
except:
    pass  # Never do this!
```

#### 17.3.4. Session State

```python
# ✅ CORRECT: initialization in app.py + safe access
# app.py
if "my_key" not in st.session_state:
    st.session_state.my_key = default_value

# pages/some_page.py
value = st.session_state.get("my_key", default_value)

# ❌ WRONG: direct access without initialization
value = st.session_state.my_key  # Can cause AttributeError
```

#### 17.3.5. Streamlit API

```python
# ✅ CORRECT: modern API
st.data_editor(df, use_container_width=True)
st.iframe(url, height=500)

# ❌ DEPRECATED (but works)
st.components.v1.iframe(url, height=500)
```

### 17.4. AI Assistant Checklist

Before outputting code, check:

- [ ] Code follows 5-layer architecture
- [ ] All classes have docstrings
- [ ] Error handling present (try-except)
- [ ] Key operations logged
- [ ] Session state initialized in app.py
- [ ] `.get()` used for session_state access
- [ ] Destructive operations have backup
- [ ] API requests have retry logic
- [ ] Long operations have progress bar
- [ ] Code follows black/isort/ruff style

### 17.5. Example Tasks

**Task 1:** "Add new page for data visualization"

**Correct approach:**
1. Create `pages/3_Visualization.py` (Layer 5: Presentation)
2. If business logic needed — create service in `src/services/` (Layer 4)
3. If new domain classes needed — create in `src/core/` (Layer 2)
4. Add navigation in `app.py`

**Task 2:** "Add API request caching"

**Correct approach:**
1. Create `src/utils/cache.py` (Layer 1: Infrastructure)
2. Integrate into API client in `src/services/` (Layer 4)
3. Add `cache` table in `src/db/schema.sql` (Layer 3)
4. Add UI for cache clearing in `pages/6_Settings.py` (Layer 5)

### 17.6. Forbidden Patterns

❌ **Never do:**
- Global variables for inter-thread communication (use file buffers)
- Direct access to `st.session_state` without initialization
- Swallowing errors without logging
- Destructive operations without backup
- Circular imports between layers
- Hard-coded API keys (use secrets.toml)
- `use_container_width=True` in new Streamlit versions (use `width="stretch"`)

---

## 📌 Key Principles (Brief)

1. **5-layer architecture** — clear separation of concerns
2. **Modularity** — each file in its layer, explicit dependencies
3. **Reliability** — try-except, backups, retry, validation
4. **Transparency** — logs, progress bars, clear messages
5. **Reproducibility** — config in files, results in DB
6. **Security** — secrets in `.streamlit/secrets.toml`, validation
7. **Performance** — caching, batch operations, rate limiting
8. **Testability** — unit tests, CI/CD
9. **Deployability** — install.sh/bat, run.sh/bat for users
10. **Documentation** — docstrings, ARCHITECTURE.md, README.md

---

## 📋 Summary

| Element | Solution |
|---------|----------|
| **Architecture** | 5 layers (Infrastructure → Domain → Data Access → Application → Presentation) |
| **Structure** | `src/` with subfolders `core/`, `services/`, `db/`, `ui/`, `utils/` |
| **GUI** | Streamlit multi-page app + sidebar |
| **State** | Basic: `st.session_state`; Advanced: file buffers + checkpoints |
| **Dependencies** | `requirements.txt` + `install.sh`/`install.bat` |
| **Configuration** | `.streamlit/config.toml` + `.streamlit/secrets.toml` |
| **Database** | SQLite + `DatabaseManager` + `schema.sql` |
| **Backups** | `DatabaseManager.backup()` before destructive operations |
| **Logging** | `StructuredLogger` in JSON format |
| **Progress** | `ProgressTracker` with ETA |
| **Security** | Validation, try-except, exponential backoff |
| **Testing** | `pytest` + `tests/` (if needed) |
| **Deployment** | `run.sh`/`run.bat` for users |
| **Chemistry** | Examples in section 14, not mandatory |

---

**This guide is universal and applicable to any Streamlit applications.**
