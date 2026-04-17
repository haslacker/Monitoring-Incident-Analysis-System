import core.env
import yaml
import logging
from datetime import datetime

from api.health_checker import check_endpoint
from api.weather_client import get_weather
from alerts.rules import evaluate
from alerts.email import send_email
from core.scheduler import run_loop
from core.state_manager import has_changed
from storage.database import save

from core.logger import setup_logger

# Initialize logger
setup_logger()


def load_config():
    with open("config.yaml") as f:
        return yaml.safe_load(f)


# -------------------------------
# Collect data
# -------------------------------
def collect_data(config, mode):
    results = []

    # API checks
    for ep in config["endpoints"]:
        logging.info(f"Checking API: {ep['name']}")

        if mode == "demo":
            result = {
                "type": "api",
                "name": ep["name"],
                "status": "DOWN",
                "status_code": 500,
                "response_time": 9999
            }
        else:
            result = check_endpoint(ep["name"], ep["url"])

        results.append(result)

    # Weather checks
    for city in config["weather"]["cities"]:
        logging.info(f"Checking weather: {city}")
        result = get_weather(city, mode)
        results.append(result)

    return results


# -------------------------------
# Handle alerts
# -------------------------------
def handle_alerts(result, config, summary, mode):
    alerts = evaluate(result, config)

    for alert in alerts:
        key = result.get("name") or result.get("city")

        if has_changed(key, alert):
            summary["alerts"] += 1
            send_email("Monitoring Alert", alert, mode)


def run():
    config = load_config()

    summary = {
        "apis_up": 0,
        "apis_down": 0,
        "weather_ok": 0,
        "weather_error": 0,
        "alerts": 0
    }

    mode = config.get("mode", "prod")
    logging.info(f"RUN MODE: {mode}")

    # use separated data collection
    results = collect_data(config, mode)

    for r in results:
        logging.info(f"Evaluating result: {r}")

        # ---- SUMMARY TRACKING ----
        if r["type"] == "api":
            if r["status"] == "UP":
                summary["apis_up"] += 1
            else:
                summary["apis_down"] += 1

        elif r["type"] == "weather":
            if r["status"] == "OK":
                summary["weather_ok"] += 1
            else:
                summary["weather_error"] += 1
        # --------------------------

        # clean alert handling
        handle_alerts(r, config, summary, mode)

        # timestamp added
        r["timestamp"] = datetime.utcnow().isoformat()

        save(r)

    # ---- FINAL REPORT ----
    logging.info("===== SYSTEM REPORT =====")
    logging.info(f"APIs UP: {summary['apis_up']}")
    logging.info(f"APIs DOWN: {summary['apis_down']}")
    logging.info(f"Weather OK: {summary['weather_ok']}")
    logging.info(f"Weather Errors: {summary['weather_error']}")
    logging.info(f"Alerts Triggered: {summary['alerts']}")
    logging.info("=========================")


if __name__ == "__main__":
    config = load_config()
    run_loop(run, config["interval"])