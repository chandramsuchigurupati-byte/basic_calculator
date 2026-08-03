# 📡 Server-Sent Events (SSE) Live Calculator

A real-time, event-driven calculator application demonstrating **Server-Sent Events (SSE)** in Flask. When a user executes a calculation on the frontend, the server processes the arithmetic, saves it to the SQLite database, and immediately pushes a live event stream to all connected report pages without requiring client polling or page reloads.

---

## 💡 What is Server-Sent Events (SSE)?

Server-Sent Events (SSE) is a lightweight HTTP standard (`text/event-stream`) allowing a web server to push real-time updates to connected browsers over a single, long-lived HTTP connection.

- **Unidirectional**: Server $\rightarrow$ Client stream.
- **Native Browser Support**: Uses standard JavaScript `EventSource` API with automatic reconnects.
- **Lightweight**: Standard HTTP/1.1 protocol, avoiding WebSocket handshake & framing overhead.

---

## 🏗️ Architecture & Component Overview

```mermaid
flowchart TD
    subgraph Clients["🌐 Browser Clients"]
        CalcUI["Calculator UI\nfront_end.html\n(Port 5002)"]
        ReportUI1["Live Scorecard Tab 1\nreport_page.html\n(EventSource /stream)"]
        ReportUI2["Live Scorecard Tab 2\nreport_page.html\n(EventSource /stream)"]
    end

    subgraph Server["⚙️ Flask Server (app.py) — Threaded"]
        CalcEndpoint["POST /calculate"]
        StreamEndpoint["GET /stream\n(text/event-stream)"]
        QueueRegistry["_clients [Queue, Queue, ...]"]
        Notifier["_notify_clients(payload)"]
    end

    subgraph Data["🗄️ Storage & Core"]
        CalcCore["calculator.py\n(Arithmetic)"]
        DB["calculator.db\n(SQLite)"]
    end

    CalcUI -->|"1. POST JSON {value_a, value_b, operation}"| CalcEndpoint
    CalcEndpoint --> CalcCore
    CalcEndpoint --> DB
    CalcEndpoint -->|"2. Broadcast calculation event"| Notifier
    Notifier -->|"3. Push to client queues"| QueueRegistry
    QueueRegistry -->|"4. Yield SSE event data: {...}\n\n"| StreamEndpoint
    StreamEndpoint -.->|"5. Push event stream"| ReportUI1
    StreamEndpoint -.->|"6. Push event stream"| ReportUI2
```

### 🔄 End-to-End SSE Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant CalcUI as Calculator UI<br/>(front_end.html)
    participant ReportUI as Live Report Scorecard<br/>(report_page.html)
    participant Flask as Flask Server<br/>(app.py)
    participant Queue as Client Queue<br/>(_clients list)
    participant DB as SQLite DB<br/>(calculator.db)

    Note over ReportUI, Flask: Step 1: Establish Persistent SSE Connection
    ReportUI->>Flask: GET /stream (new EventSource('/stream'))
    Flask->>Queue: Create queue.Queue() & add to _clients
    Flask-->>ReportUI: HTTP 200 OK (mimetype: text/event-stream)<br/>Yield ": connected\n\n"
    Note over ReportUI, Flask: Connection remains open indefinitely (keep-alive)

    Note over User, DB: Step 2: Trigger Calculation
    User->>CalcUI: Input values & click "="
    CalcUI->>Flask: POST /calculate {value_a: 25, value_b: 75, operation: "add"}
    Flask->>Flask: Execute calculator.add(25, 75) → 100.0
    Flask->>DB: insert_calculation(25.0, 75.0, '+', 100.0)
    Flask-->>CalcUI: Response JSON {success: true, result: 100.0}

    Note over Flask, ReportUI: Step 3: Server Push Broadcast
    Flask->>Queue: _notify_clients(payload) → put(JSON string)
    Queue->>Flask: Dequeue payload in event_generator loop
    Flask-->>ReportUI: Yield "data: {value_a: 25, result: 100, ...}\n\n"
    
    Note over ReportUI: Step 4: Live UI Updates (No Page Refresh)
    ReportUI->>ReportUI: onmessage event fires
    ReportUI->>ReportUI: 1. Flash top banner with new equation<br/>2. Increment addition counter<br/>3. Animate new table row into view
```

---

## 📂 Project Structure (`SSE/`)

```
SSE/
├── app.py              # Flask server with SSE stream generator & subscriber queue
├── calculator.py       # Core arithmetic module (add, subtract, multiply, divide)
├── db_manager.py       # SQLite database initialization & logging
├── schema.sql          # SQL schema for basic_calculations table
├── front_end.html      # Main calculator interface
├── report_page.html    # Real-time report page using EventSource ('/stream')
├── requirements.txt    # Python dependencies (Flask, python-dotenv)
├── calculator.db       # SQLite database (auto-created on startup)
└── README.md           # Exclusive documentation for SSE implementation
```

---

## ⚙️ Key SSE Implementation Details

### 1. Server Client Registry & Queues (`app.py`)
Each connected report page maintains a thread-safe `queue.Queue`. When a calculation occurs, `_notify_clients()` pushes JSON data into every client queue.

```python
_clients: list[queue.Queue] = []
_clients_lock = threading.Lock()

def _notify_clients(payload: dict):
    data = json.dumps(payload)
    with _clients_lock:
        for q in _clients:
            q.put(data)
```

### 2. Stream Endpoint (`GET /stream`)
The `/stream` route yields data in the standard `text/event-stream` format (`data: <JSON>\n\n`) and emits periodic `: heartbeat\n\n` comments every 25 seconds to keep proxies and browsers from closing idle connections.

```python
@app.route('/stream')
def stream():
    def event_generator():
        q = queue.Queue()
        with _clients_lock:
            _clients.append(q)
        try:
            yield ": connected\n\n"
            while True:
                try:
                    data = q.get(timeout=25)
                    yield f"data: {data}\n\n"
                except queue.Empty:
                    yield ": heartbeat\n\n"
        finally:
            with _clients_lock:
                if q in _clients:
                    _clients.remove(q)

    return Response(
        stream_with_context(event_generator()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no',
            'Connection': 'keep-alive',
        }
    )
```

> **Note on Threading**: `app.run(threaded=True, port=5002)` is essential so long-running `/stream` connection threads do not block regular REST requests (`/calculate`, `/`).

### 3. Frontend Client (`report_page.html`)
The report page connects using the standard JavaScript `EventSource`:

```javascript
const source = new EventSource('/stream');

source.onmessage = (event) => {
    const entry = JSON.parse(event.data);
    updateBanner(entry);   // Flash banner with new result
    loadReport(entry);     // Refresh full history & bump counters
};
```

---

## 🚀 How to Run the SSE Server

1. **Navigate to the `SSE` directory**:
   ```bash
   cd /Users/sudhakar_c/Basic_calculation_project/SSE
   ```

2. **Activate Virtual Environment & Install Dependencies**:
   ```bash
   source venv/bin/activate   # Or setup virtual environment: python3 -m venv venv
   pip install -r requirements.txt
   ```

3. **Start the Server**:
   ```bash
   python app.py
   ```
   *The server will start on `http://127.0.0.1:5002`.*

---

## 🧪 How to Test the SSE Use Case

Here are three complementary ways to test and verify the SSE real-time functionality.

### Method 1: Dual Browser Windows (Interactive GUI Test)

1. **Open the Calculator UI**:
   Navigate to [http://127.0.0.1:5002/](http://127.0.0.1:5002/) in Browser Window 1.
2. **Open the Live Report Scorecard**:
   Navigate to [http://127.0.0.1:5002/report-page](http://127.0.0.1:5002/report-page) in Browser Window 2 (or side-by-side).
3. **Verify Connection**:
   Notice the green **"● SSE LIVE"** status badge in the top right header of the report page.
4. **Trigger Calculation**:
   Perform any calculation in Window 1 (e.g., `25 + 75 = 100`).
5. **Observe Real-Time Stream**:
   Without pressing refresh in Window 2, watch:
   - The top banner flash blue/purple with **"25.0 + 75.0 = 100.0"**.
   - The **Addition** counter bump upwards.
   - The top row of the calculation history table smoothly fade in.

---

### Method 2: CLI Stream Testing using `curl`

You can test the stream directly from your terminal using `curl`:

1. **Terminal 1 (Subscribe to SSE Stream)**:
   Run `curl` with `-N` (no buffering):
   ```bash
   curl -N http://127.0.0.1:5002/stream
   ```
   *Expected initial output:*
   ```text
   : connected
   ```

2. **Terminal 2 (Send a Calculation Request)**:
   In a separate terminal, trigger a `POST /calculate` API call:
   ```bash
   curl -X POST http://127.0.0.1:5002/calculate \
     -H "Content-Type: application/json" \
     -d '{"value_a": 50, "value_b": 10, "operation": "multi"}'
   ```

3. **Observe Terminal 1 Stream Output**:
   Terminal 1 will instantly receive the pushed SSE data frame:
   ```text
   data: {"value_a": 50.0, "value_b": 10.0, "operation": "multi", "op_symbol": "*", "result": 500.0, "timestamp": null}
   ```

---

### Method 3: Multi-Client Broadcast Verification

1. Open 3 or more browser tabs to [http://127.0.0.1:5002/report-page](http://127.0.0.1:5002/report-page).
2. Check your Flask terminal output — you will see logs indicating multiple active clients:
   ```text
   [SSE] Client connected. Total clients: 1
   [SSE] Client connected. Total clients: 2
   [SSE] Client connected. Total clients: 3
   ```
3. Submit a calculation from [http://127.0.0.1:5002/](http://127.0.0.1:5002/).
4. All 3 tabs will receive the event simultaneously and update in real time.
5. Close 1 tab and verify the disconnect handler cleanly reduces active client count in the server logs.

---

## 📌 Comparison: SSE vs Broadcast (Polling)

| Feature | SSE (`/SSE`) | Broadcast (`/Broadcast`) |
| :--- | :--- | :--- |
| **Data Flow** | Server Push over persistent HTTP stream | Client Short-Polling every $N$ seconds |
| **Latency** | Immediate ($\sim 1\text{ms}$) | Polling interval delay ($1 - 5\text{s}$) |
| **Network Overhead** | Minimal (single connection) | High (repeated HTTP headers/requests) |
| **Browser API** | `EventSource` | `setInterval` + `fetch()` |
| **Port** | `5002` | `5001` |
