# Modular Basic Calculator

A Python + SQLite + HTML calculator application with a clean, decoupled design.

## Features
- **Frontend (`front_end.html`)**: Simple, clean HTML/CSS UI with calculator keyboard and a 📊 Report button.
- **Backend Core (`calculator.py`)**: Pure arithmetic functions (add, subtract, multiply, divide).
- **Backend Server (`app.py`)**: REST API integration server (Flask).
- **DB Layer (`schema.sql` / `db_manager.py`)**: Creates the SQLite database and logs every calculation.
- **Report Module (`report/`)**: Separate, self-contained package that provides the `/report` API endpoint and all report-related DB queries.

---

## 🏗️ End-to-End Architecture

### Project Structure

```
basic_calculator/
│
├── app.py                  # Flask server entry point – routes & blueprint registration
├── calculator.py           # Pure arithmetic functions (no side-effects)
├── db_manager.py           # SQLite DB init & insert_calculation()
├── schema.sql              # DDL: CREATE TABLE basic_calculations
├── front_end.html          # Single-page UI (HTML + CSS + JS)
├── requirements.txt        # Python dependencies (Flask, python-dotenv)
├── .env                    # Environment variables (host, port, debug)
│
├── report/                 # ── Report Feature Package ──────────────────
│   ├── __init__.py         # Exports report_blueprint
│   ├── report_db.py        # DB queries: counts + full history
│   └── report_routes.py    # Flask Blueprint → GET /report
│
├── calculator.db           # SQLite database (auto-created, git-ignored)
└── venv/                   # Python virtual environment (git-ignored)
```

---

### Layered Architecture

```mermaid
flowchart TD
    subgraph Browser["🌐 Browser (Client)"]
        UI["front_end.html\nHTML · CSS · JavaScript"]
    end

    subgraph Flask["⚙️ Flask Server  —  app.py"]
        R1["GET  /\nserve front_end.html"]
        R2["POST /calculate\ncalculate & log"]
        R3["GET  /report\n(Blueprint)"]
    end

    subgraph Core["🔢 Core Logic"]
        CALC["calculator.py\nadd · subtract\nmultiply · divide"]
    end

    subgraph ReportPkg["📊 Report Package  —  report/"]
        RR["report_routes.py\nBlueprint handler"]
        RDB["report_db.py\nget_operation_counts\nget_all_calculations"]
    end

    subgraph DB["🗄️ Data Layer"]
        DBM["db_manager.py\ninit_db · insert_calculation"]
        SQLITE[("calculator.db\nSQLite\nbasic_calculations table")]
    end

    UI -->|"user opens app"| R1
    UI -->|"POST JSON {value_a, value_b, operation}"| R2
    UI -->|"GET /report"| R3

    R2 --> CALC
    R2 --> DBM
    R3 --> RR
    RR --> RDB
    RDB --> SQLITE
    DBM --> SQLITE
    CALC -->|"result"| R2
```

---

### Request Flow — Calculate (`POST /calculate`)

```
User clicks "=" on the UI
        │
        ▼
front_end.html  ──── POST /calculate ────▶  app.py
                     { value_a, value_b,          │
                       operation }                │
                                                  ▼
                                          calculator.py
                                          add() / subtract()
                                          multiply() / divide()
                                                  │
                                          result ◀┘
                                                  │
                                                  ▼
                                          db_manager.py
                                          insert_calculation()
                                                  │
                                                  ▼
                                          calculator.db
                                          INSERT INTO basic_calculations
                                                  │
                                    JSON response ◀┘
                                    { success, result }
                                                  │
                                                  ▼
                                        front_end.html
                                        displays result
```

---

### Request Flow — Report (`GET /report`)

```
User clicks "📊 Report" on the UI
        │
        ▼
front_end.html  ──── GET /report ────▶  app.py
                                            │
                                  (Blueprint registered)
                                            │
                                            ▼
                                  report/report_routes.py
                                            │
                              ┌─────────────┴────────────┐
                              ▼                           ▼
                    report_db.get_operation_counts()  report_db.get_all_calculations()
                              │                           │
                              └──────────┬───────────────┘
                                         ▼
                                   calculator.db
                                   SELECT … FROM basic_calculations
                                         │
                              JSON response ◀┘
                              { counts: {...}, rows: [...] }
                                         │
                                         ▼
                               front_end.html
                               shows modal with:
                               • operation count cards
                               • scrollable history table
```

---

### Database Schema

Table: **`basic_calculations`**

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | Auto-incremented row ID |
| `value_a` | REAL | First operand |
| `value_b` | REAL | Second operand |
| `operation` | TEXT | `+` · `-` · `*` · `/` |
| `result` | REAL | Computed result (`NULL` if error) |
| `timestamp` | DATETIME | Auto-set to UTC time of insertion |

---

### Technology Stack

| Layer | Technology |
|-------|-----------|
| UI / Frontend | HTML5, Vanilla CSS, Vanilla JavaScript |
| Web Server | Python 3 · Flask 3.x |
| Arithmetic Core | Pure Python functions |
| Database | SQLite 3 (via `sqlite3` stdlib) |
| Config | `python-dotenv` + `.env` file |
| Environment | Python `venv` |

---


## Setup & Installation (macOS Apple Silicon - M3/M5)

On macOS M3 or M5 chips, it is highly recommended to run this in a python virtual environment (`venv`) to keep dependencies isolated:

### 1. Create a Virtual Environment
Open your terminal, navigate to the `basic_calculator` folder, and run:
```bash
python3 -m venv venv
```

### 2. Activate the Virtual Environment
```bash
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

## Running the Application

1. **Configure Environment Variables**:
   You can customize the port and host settings in the `.env` file:
   ```env
   FLASK_HOST=127.0.0.1
   FLASK_PORT=5001
   FLASK_DEBUG=True
   ```

2. **Initialize the Database**:
   Ensure you run the DDL schema initializer:
   ```bash
   python db_manager.py
   ```

3. **Start the Web Server**:
   ```bash
   python app.py
   ```

4. **Open in Browser**:
   Navigate to the address printed in the console (default is [http://127.0.0.1:5001](http://127.0.0.1:5001)).

## Viewing Database Records (via Terminal)
To inspect the logged calculations directly from your terminal:
1. Open the database file using SQLite:
   ```bash
   sqlite3 calculator.db
   ```
2. Run a query to view logged calculations:
   ```sql
   SELECT * FROM basic_calculations;
   ```
3. Exit the SQLite prompt:
   ```text
   .exit
   ```

To view the database schema/tables:
- To see all table schemas, type exactly:
  ```text
  .schema
  ```
- To view column details for the `basic_calculations` table, type exactly:
  ```text
  PRAGMA table_info(basic_calculations);
  ```

---

## 📊 Report Feature

The Report feature lets you see a summary and full history of every calculation performed, directly in the UI.

### How to use
1. Run some calculations using the calculator.
2. Click the **📊 Report** button at the bottom of the calculator.
3. A modal pops up showing:
   - **Operation counts** – how many times you used Addition, Subtraction, Multiplication, and Division.
   - **Calculation History table** – every row from the database (newest first), with columns: `#`, `Num A`, `Op`, `Num B`, `Result`, `Time`.

### API Endpoint
```
GET /report
```
Returns JSON:
```json
{
  "success": true,
  "counts": {
    "addition": 3,
    "subtraction": 1,
    "multiplication": 5,
    "division": 2
  },
  "rows": [
    { "id": 11, "value_a": 10.0, "value_b": 5.0, "operation": "+", "result": 15.0, "timestamp": "2026-07-11 10:15:00" },
    ...
  ]
}
```

### Report Module Structure
All report-related code lives in its own folder to keep it separate from the core calculator:

```
report/
├── __init__.py        # Exports report_blueprint for registration in app.py
├── report_db.py       # DB queries: get_operation_counts(), get_all_calculations()
└── report_routes.py   # Flask Blueprint with the GET /report route
```

| File | Purpose |
|------|--------|
| `report/__init__.py` | Makes `report/` a Python package; exports the blueprint |
| `report/report_db.py` | All SQLite queries for the report (counts + full history) |
| `report/report_routes.py` | Flask Blueprint that registers `GET /report` |

The blueprint is registered in [`app.py`](app.py) with:
```python
from report import report_blueprint
app.register_blueprint(report_blueprint)
```

---

## Deleting/Dropping a Table (via Terminal)
To delete a table and all its data, type exactly:
- To delete the old table:
  ```text
  DROP TABLE calculations;
  ```
- To delete the new table:
  ```text
  DROP TABLE basic_calculations;
  ```

## Troubleshooting: Port 5000 Already in Use
If you suspended the app or get an "Address already in use" error on port 5000:

### 1. Kill the process on Port 5000 via terminal:
Run this single command to find and terminate the process:
```bash
kill -9 $(lsof -t -i:5000)
```

### 2. Disable macOS AirPlay Receiver (if port is still blocked):
On macOS Monterey and newer, the AirPlay Receiver service uses port 5000 by default. To disable it:
1. Open **System Settings** (or System Preferences).
2. Go to **General** > **AirDrop & Handoff** (or Sharing).
3. Toggle off **AirPlay Receiver** (or change it to only allow local users, which frees up port 5000).

## Pushing to GitHub
Follow these steps to upload this directory to your GitHub account:

### 1. Initialize Git locally (in this folder):
```bash
git init
```

### 2. Configure Git with your email and name:
```bash
git config --global user.name "Your Name"
git config --global user.email "chandramsu.chigurupati@gmail.com"
```

### 3. Stage and commit the files:
The `.gitignore` file will automatically prevent temporary files (`venv/`, `calculator.db`, `.env`) from being uploaded.
```bash
git add .
git commit -m "Initial commit of modular calculator"
git branch -M main
```

### 4. Create a repository on GitHub:
1. Open Google Chrome and go to [https://github.com/new](https://github.com/new).
2. Name the repository: `basic_calculator`.
3. Set it to public or private.
4. Click **Create repository** (do not add any default files like README or gitignore).

### 5. Link local repo and push:
Copy your repository URL from GitHub (e.g. `https://github.com/YourGitHubUsername/basic_calculator.git`) and run:
```bash
git remote add origin <YOUR_GITHUB_REPOSITORY_URL>
git push -u origin main
```
