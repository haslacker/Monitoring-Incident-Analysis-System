# 🚨 Monitoring & Incident Analysis System (Python)

A full-stack monitoring system designed to **simulate real-world production issues** and demonstrate how engineers detect, investigate, and resolve them using metrics, logs, and alerts.

Inspired by production monitoring tools like **Grafana** and **Datadog**.

---

## 🎯 Purpose

Modern systems don't just collect data — they help engineers **understand failures under pressure**.

This project was built to demonstrate:

- Detecting issues through monitoring signals
- Investigating problems using logs and metrics
- Identifying root causes
- Simulating real production incidents

---

## 🚀 Features

- API health monitoring (status + response time)
- Weather monitoring via OpenWeather API (external dependency simulation)
- Rule-based alert engine
- Email notification system
- Demo mode with simulated failures (no setup required)
- SQLite time-series data storage
- Structured logging for debugging workflows
- System report summary
- Flask web dashboard with real-time Chart.js visualization

---

## 📸 Dashboard Preview

> Real-time monitoring dashboard built with Flask + Chart.js

![Dashboard Screenshot](./screenshots/dashboard.png)

**Features shown:**

- Live API status table
- Real-time latency & status charts
- Dark monitoring UI

---

## 🖥️ Dashboard

A lightweight web dashboard provides real-time system visibility:

- Live API status table
- Real-time latency & status charts
- Auto-refreshing UI
- Dark-themed monitoring interface

Run locally:

```bash
python dashboard.py
```

Open:

```
http://127.0.0.1:5000
```

API endpoint:

```
http://127.0.0.1:5000/api/results
```

---

## 🏗️ System Architecture

```text
[ API / External Services ]
        ↓
[ Data Collectors ]
        ↓
[ Rule Engine ]
        ↓
[ Alert System (Email) ]
        ↓
[ SQLite Storage ]
        ↓
[ Flask API ]
        ↓
[ Chart.js Dashboard ]
```

---

## 🔄 Data Flow

1. Python collects data from APIs and weather services
2. Rule engine evaluates conditions (latency, failures, thresholds)
3. Alerts are triggered when conditions are met
4. Duplicate alerts are suppressed using state tracking
5. Results are stored in SQLite
6. Flask serves data through a REST API
7. Frontend visualizes metrics in real time using Chart.js

---

## 🚨 Incident Simulation & Debugging

This system is designed to **simulate real production issues** and demonstrate how they are diagnosed.

### Example: API Latency Spike

**Symptoms:**

- Response time increases significantly
- Alert triggered by rule engine

**Investigation:**

- Dashboard shows latency spike
- Logs reveal repeated retries

**Root Cause:**

- Misconfigured timeout settings

**Resolution:**

- Adjusted retry/timeout configuration

---

### Example: API Error Spike (500 Errors)

**Symptoms:**

- Error rate exceeds threshold
- Email alert triggered

**Investigation:**

- Logs show failed external API call
- Missing or invalid API configuration detected

**Root Cause:**

- Incorrect environment variable setup

**Resolution:**

- Fixed `.env` configuration

---

## 🔍 Debugging Workflow

This project models a real-world support workflow:

1. Alert is triggered based on monitoring rules
2. Engineer checks dashboard metrics
3. Logs are analyzed to identify failure patterns
4. Root cause is determined
5. Fix is applied and system stabilizes

---

## ⭐ Why This Project Matters

Most applications only show data, but real-world systems need to _monitor, evaluate, and react_ to changing conditions in real time.

This project demonstrates core concepts used in production monitoring platforms:

- **Observability**: Tracking system behavior through logs, metrics, and events
- **Real-time monitoring**: Continuously checking APIs and external services
- **Rule-based alerting**: Triggering notifications when conditions fail
- **Data persistence**: Storing historical data for trend analysis
- **Duplicate suppression**: State tracking prevents alert fatigue
- **Separation of concerns**: Clean architecture between data collection, processing, and visualization

These concepts are used daily in tools like Grafana, Datadog, and Prometheus.

---

## 🧪 Demo Mode (Recommended)

Run instantly without any setup:

```bash
python main.py
```

Demo mode simulates:

- API failures
- Latency spikes
- External service errors
- Alert triggers
- Email notifications (printed to terminal)

No API keys required. This allows you to observe the full **incident detection → investigation → resolution** flow.

---

## ⚙️ Setup (Production Mode)

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Create `.env` file:

```
OPENWEATHER_API_KEY=your_api_key
SENDER_EMAIL=your_sender_email
APP_PASSWORD=your_app_password
SMTP_SERVER=your_smtp_server
RECIPIENT_EMAIL=your_recipient_email
```

3. Set config to production mode in `config.yaml`:

```yaml
mode: prod
```

4. Run monitoring engine:

```bash
python main.py
```

5. Start dashboard:

```bash
python dashboard.py
```

---

## 🧪 Running Tests

```bash
python -m unittest discover -s tests -v
```

33 unit tests covering the rule engine, alert system, API health checker, weather client, state manager, and database layer.

---

## 💻 System Output

The system generates:

- Live monitoring dashboard
- Time-series API status data
- Alerts via email notifications
- Structured logs in `logs/`
- SQLite-stored historical records

---

## 📁 Project Structure

```
monitoring-system/
├── main.py                  # Entry point
├── dashboard.py             # Flask dashboard
├── config.yaml              # Mode and threshold configuration
├── requirements.txt
├── .env.example
├── .gitignore
├── api/
│   ├── health_checker.py    # API endpoint monitoring
│   └── weather_client.py    # OpenWeather API integration
├── alerts/
│   ├── rules.py             # Rule engine
│   └── email.py             # Email alert system
├── core/
│   ├── env.py               # Loads .env variables from project root
│   ├── state_manager.py     # Duplicate alert suppression
│   ├── scheduler.py         # Run loop
│   └── logger.py            # Structured logging setup
├── storage/
│   └── database.py          # SQLite persistence
├── logs/
│   └── monitoring.log       # Sample log file
└── tests/
    └── test_monitoring.py   # Unit tests
```

---

## 🛠️ Tech Stack

- Python
- Flask
- Chart.js
- SQLite
- Requests
- PyYAML
- python-dotenv

---

## 👨‍💻 Author

**Jasen Haslacker**

Monitoring and incident analysis project demonstrating real-world system design, observability concepts, and full-stack integration in Python.

---

## 📄 License

This project is licensed under the MIT License — see the LICENSE file for details.
