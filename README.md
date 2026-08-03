# 🧮 Basic Calculation Project Workspace

A comprehensive suite of Python + Flask calculator applications demonstrating modular architecture, database logging, and different real-time data synchronization strategies (**Short-Polling Broadcast** vs. **Server-Sent Events**).

---

## 📂 Included Projects & Modules

This repository contains **3 distinct project modules**:

```
Basic_calculation_project/
│
├── 1️⃣ basic_calculator/     # Standard REST API calculator with static reports
├── 2️⃣ Broadcast/            # Real-time scorecard using HTTP short-polling
└── 3️⃣ SSE/                  # Real-time scorecard using Server-Sent Events (SSE) stream
```

---

## 🏗️ Feature Comparison Matrix

| Feature / Architecture | `basic_calculator/` | `Broadcast/` | `SSE/` |
| :--- | :--- | :--- | :--- |
| **Communication Pattern** | Standard REST API | HTTP Short-Polling | Server-Sent Events Stream (`text/event-stream`) |
| **Real-time Live Updates** | No (Static load) | Yes (Polls `/report` every few seconds) | Yes (Instant server push) |
| **Server Port** | `5000` | `5001` | `5002` |
| **Network Overhead** | Low (On-demand) | High (Repeated HTTP requests) | Minimal (Single long-lived connection) |
| **Browser API** | `fetch()` | `setInterval()` + `fetch()` | `EventSource('/stream')` |
| **Documentation** | [basic_calculator/README.md](file:///Users/sudhakar_c/Basic_calculation_project/basic_calculator/README.md) | [Broadcast/README.md](file:///Users/sudhakar_c/Basic_calculation_project/Broadcast/README.md) | [SSE/README.md](file:///Users/sudhakar_c/Basic_calculation_project/SSE/README.md) |

---

## 🚀 Getting Started

Each project module is self-contained with its own Flask application (`app.py`), HTML frontends, SQLite database manager, and requirements file.

### Quick Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/chandramsuchigurupati-byte/basic_calculator.git
   cd basic_calculator
   ```

2. **Choose a module to run**:

   - **Run Standard Basic Calculator** (Port 5000):
     ```bash
     cd basic_calculator
     pip install -r requirements.txt
     python app.py
     ```

   - **Run Broadcast Calculator** (Port 5001):
     ```bash
     cd Broadcast
     pip install -r requirements.txt
     python app.py
     ```

   - **Run SSE Live Calculator** (Port 5002):
     ```bash
     cd SSE
     pip install -r requirements.txt
     python app.py
     ```

---

## 📄 License & Documentation

Refer to the individual `README.md` inside each folder for detailed architecture diagrams, sequence diagrams, API route tables, and testing instructions.
