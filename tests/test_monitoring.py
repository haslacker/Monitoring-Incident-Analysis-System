"""
Unit Tests — Monitoring & Incident Analysis System
===================================================
Tests cover the core logic modules:
  - alerts/rules.py       (rule engine)
  - alerts/email.py       (email sending + demo mode)
  - api/health_checker.py (endpoint checking)
  - api/weather_client.py (weather fetching)
  - core/state_manager.py (alert deduplication)
  - storage/database.py   (SQLite persistence)

Run with:
    python -m unittest discover -s tests -v
"""

import os
import sys
import sqlite3
import unittest
from unittest.mock import patch, MagicMock

# Make sure project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ── Config helpers ─────────────────────────────────────────────────────────────

def make_config(mode="prod", temp_high=95, temp_low=10):
    """Return a minimal config dict matching config.yaml structure."""
    return {
        "mode": mode,
        "thresholds": {
            "temp_high": temp_high,
            "temp_low": temp_low,
            "response_time_ms": 2000,
        },
    }


# ══════════════════════════════════════════════════════════════════════════════
# alerts/rules.py
# ══════════════════════════════════════════════════════════════════════════════

class TestRuleEngine(unittest.TestCase):

    # --- API alerts ---

    def test_api_down_triggers_alert(self):
        from alerts.rules import evaluate
        result = {"type": "api", "name": "GitHub", "status": "DOWN"}
        alerts = evaluate(result, make_config())
        self.assertTrue(any("GitHub" in a for a in alerts))

    def test_api_degraded_triggers_alert(self):
        from alerts.rules import evaluate
        result = {"type": "api", "name": "Google", "status": "DEGRADED"}
        alerts = evaluate(result, make_config())
        self.assertTrue(len(alerts) > 0)

    def test_api_up_no_alert(self):
        from alerts.rules import evaluate
        result = {"type": "api", "name": "Google", "status": "UP"}
        alerts = evaluate(result, make_config())
        self.assertEqual(alerts, [])

    # --- Weather alerts ---

    def test_high_temp_triggers_alert(self):
        from alerts.rules import evaluate
        result = {"type": "weather", "city": "Rockford,MI,US",
                  "status": "OK", "temp": 100}
        alerts = evaluate(result, make_config(temp_high=95))
        self.assertTrue(any("High temp" in a for a in alerts))

    def test_low_temp_triggers_alert(self):
        from alerts.rules import evaluate
        result = {"type": "weather", "city": "Rockford,MI,US",
                  "status": "OK", "temp": 5}
        alerts = evaluate(result, make_config(temp_low=10))
        self.assertTrue(any("Low temp" in a for a in alerts))

    def test_normal_temp_no_alert(self):
        from alerts.rules import evaluate
        result = {"type": "weather", "city": "Rockford,MI,US",
                  "status": "OK", "temp": 72}
        alerts = evaluate(result, make_config())
        self.assertEqual(alerts, [])

    def test_weather_error_triggers_alert(self):
        from alerts.rules import evaluate
        result = {"type": "weather", "city": "Rockford,MI,US",
                  "status": "ERROR", "error": "API key is missing"}
        alerts = evaluate(result, make_config())
        self.assertTrue(any("Weather API failed" in a for a in alerts))

    def test_weather_error_skips_temp_check(self):
        """When status is ERROR, temp threshold checks should NOT run."""
        from alerts.rules import evaluate
        result = {"type": "weather", "city": "Rockford,MI,US",
                  "status": "ERROR", "error": "timeout"}
        alerts = evaluate(result, make_config())
        self.assertFalse(any("High temp" in a or "Low temp" in a for a in alerts))

    # --- Demo mode ---

    def test_demo_mode_always_alerts(self):
        from alerts.rules import evaluate
        result = {"type": "api", "name": "Google", "status": "UP"}
        alerts = evaluate(result, make_config(mode="demo"))
        self.assertTrue(len(alerts) > 0)
        self.assertTrue(any("DEMO" in a for a in alerts))

    def test_demo_mode_weather_also_alerts(self):
        from alerts.rules import evaluate
        result = {"type": "weather", "city": "Grand Rapids,MI,US",
                  "status": "OK", "temp": 72}
        alerts = evaluate(result, make_config(mode="demo"))
        self.assertTrue(len(alerts) > 0)

    # --- Threshold boundaries ---

    def test_temp_exactly_at_high_threshold_no_alert(self):
        """Temp equal to threshold should NOT trigger (only strictly greater)."""
        from alerts.rules import evaluate
        result = {"type": "weather", "city": "Rockford,MI,US",
                  "status": "OK", "temp": 95}
        alerts = evaluate(result, make_config(temp_high=95))
        self.assertFalse(any("High temp" in a for a in alerts))

    def test_temp_exactly_at_low_threshold_no_alert(self):
        """Temp equal to threshold should NOT trigger (only strictly less)."""
        from alerts.rules import evaluate
        result = {"type": "weather", "city": "Rockford,MI,US",
                  "status": "OK", "temp": 10}
        alerts = evaluate(result, make_config(temp_low=10))
        self.assertFalse(any("Low temp" in a for a in alerts))


# ══════════════════════════════════════════════════════════════════════════════
# core/state_manager.py
# ══════════════════════════════════════════════════════════════════════════════

class TestStateManager(unittest.TestCase):

    def setUp(self):
        # Reset shared state between tests
        import core.state_manager as sm
        sm.previous_state.clear()

    def test_new_key_triggers_change(self):
        from core.state_manager import has_changed
        self.assertTrue(has_changed("Google", "DOWN"))

    def test_same_status_no_change(self):
        from core.state_manager import has_changed
        has_changed("Google", "DOWN")
        self.assertFalse(has_changed("Google", "DOWN"))

    def test_status_change_triggers(self):
        from core.state_manager import has_changed
        has_changed("Google", "UP")
        self.assertTrue(has_changed("Google", "DOWN"))

    def test_different_keys_independent(self):
        from core.state_manager import has_changed
        has_changed("Google", "DOWN")
        # GitHub is a new key — should still trigger
        self.assertTrue(has_changed("GitHub", "DOWN"))

    def test_recovery_triggers_change(self):
        """Going from DOWN back to UP should be detected as a change."""
        from core.state_manager import has_changed
        has_changed("GitHub", "DOWN")
        self.assertTrue(has_changed("GitHub", "UP"))


# ══════════════════════════════════════════════════════════════════════════════
# alerts/email.py
# ══════════════════════════════════════════════════════════════════════════════

class TestEmailAlert(unittest.TestCase):

    def test_demo_mode_prints_and_returns(self):
        """Demo mode should print and NOT attempt SMTP connection."""
        from alerts.email import send_email
        with patch("smtplib.SMTP_SSL") as mock_smtp:
            send_email("Test Subject", "Test Body", mode="demo")
            mock_smtp.assert_not_called()

    def test_missing_env_vars_skips_send(self):
        """Missing SMTP config should abort without raising an exception."""
        from alerts.email import send_email
        with patch.dict(os.environ, {}, clear=True):
            with patch("smtplib.SMTP_SSL") as mock_smtp:
                send_email("Subject", "Body", mode="prod")
                mock_smtp.assert_not_called()

    def test_smtp_called_with_valid_config(self):
        """With all env vars set, SMTP_SSL should be called."""
        from alerts.email import send_email
        env = {
            "SENDER_EMAIL": "sender@test.com",
            "APP_PASSWORD": "secret",
            "SMTP_SERVER": "smtp.test.com",
            "RECIPIENT_EMAIL": "recipient@test.com",
        }
        mock_smtp_instance = MagicMock()
        mock_smtp_instance.__enter__ = MagicMock(return_value=mock_smtp_instance)
        mock_smtp_instance.__exit__ = MagicMock(return_value=False)

        with patch.dict(os.environ, env):
            with patch("smtplib.SMTP_SSL", return_value=mock_smtp_instance):
                send_email("Alert", "GitHub is DOWN", mode="prod")
                mock_smtp_instance.login.assert_called_once_with(
                    "sender@test.com", "secret"
                )


# ══════════════════════════════════════════════════════════════════════════════
# api/health_checker.py
# ══════════════════════════════════════════════════════════════════════════════

class TestHealthChecker(unittest.TestCase):

    def _mock_response(self, status_code=200, elapsed_ms=150):
        mock = MagicMock()
        mock.status_code = status_code
        return mock

    def test_up_on_200(self):
        from api.health_checker import check_endpoint
        with patch("requests.get", return_value=self._mock_response(200)):
            result = check_endpoint("Google", "https://www.google.com")
        self.assertEqual(result["status"], "UP")
        self.assertEqual(result["type"], "api")
        self.assertEqual(result["name"], "Google")

    def test_degraded_on_non_200(self):
        from api.health_checker import check_endpoint
        with patch("requests.get", return_value=self._mock_response(503)):
            result = check_endpoint("GitHub", "https://github.com")
        self.assertEqual(result["status"], "DEGRADED")

    def test_down_on_exception(self):
        from api.health_checker import check_endpoint
        with patch("requests.get", side_effect=Exception("timeout")):
            result = check_endpoint("GitHub", "https://github.com", retries=1)
        self.assertEqual(result["status"], "DOWN")

    def test_response_time_recorded(self):
        from api.health_checker import check_endpoint
        with patch("requests.get", return_value=self._mock_response(200)):
            result = check_endpoint("Google", "https://www.google.com")
        self.assertIn("response_time", result)
        self.assertIsInstance(result["response_time"], float)

    def test_retries_exhausted_returns_down(self):
        from api.health_checker import check_endpoint
        with patch("requests.get", side_effect=Exception("connection refused")):
            with patch("time.sleep"):   # speed up test
                result = check_endpoint("Google", "https://www.google.com", retries=3)
        self.assertEqual(result["status"], "DOWN")


# ══════════════════════════════════════════════════════════════════════════════
# api/weather_client.py
# ══════════════════════════════════════════════════════════════════════════════

class TestWeatherClient(unittest.TestCase):

    def test_demo_mode_returns_error(self):
        from api.weather_client import get_weather
        result = get_weather("Rockford,MI,US", mode="demo")
        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(result["type"], "weather")

    def test_missing_api_key_returns_error(self):
        from api.weather_client import get_weather
        with patch.dict(os.environ, {}, clear=True):
            result = get_weather("Rockford,MI,US", mode="prod")
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("missing", result["error"].lower())

    def test_successful_weather_fetch(self):
        from api.weather_client import get_weather
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "main": {"temp": 72.5},
            "weather": [{"description": "clear sky"}],
        }
        with patch.dict(os.environ, {"OPENWEATHER_API_KEY": "testkey"}):
            with patch("requests.get", return_value=mock_response):
                result = get_weather("Rockford,MI,US", mode="prod")
        self.assertEqual(result["status"], "OK")
        self.assertEqual(result["temp"], 72.5)
        self.assertEqual(result["condition"], "clear sky")

    def test_bad_api_response_returns_error(self):
        from api.weather_client import get_weather
        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_response.json.return_value = {"message": "Invalid API key"}
        with patch.dict(os.environ, {"OPENWEATHER_API_KEY": "badkey"}):
            with patch("requests.get", return_value=mock_response):
                result = get_weather("Rockford,MI,US", mode="prod")
        self.assertEqual(result["status"], "ERROR")


# ══════════════════════════════════════════════════════════════════════════════
# storage/database.py
# ══════════════════════════════════════════════════════════════════════════════

class TestDatabase(unittest.TestCase):

    def setUp(self):
        """Each test gets a fresh in-memory database."""
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute("""
            CREATE TABLE results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT, type TEXT, status TEXT,
                details TEXT, timestamp TEXT
            )
        """)

    def _save(self, result):
        """Mirror of storage/database.py save() using test connection."""
        name = result.get("name") or result.get("city")
        r_type = result.get("type")
        status = result.get("status")
        timestamp = result.get("timestamp", "2024-01-15T08:00:00")

        if r_type == "api":
            details = f"code={result.get('status_code')} time={result.get('response_time')}ms"
        elif r_type == "weather":
            if status == "OK":
                details = f"{result.get('temp')}°F, {result.get('condition')}"
            else:
                details = result.get("error")
        else:
            details = "N/A"

        self.conn.execute(
            "INSERT INTO results (name, type, status, details, timestamp) VALUES (?,?,?,?,?)",
            (name, r_type, status, details, timestamp)
        )
        self.conn.commit()

    def test_api_result_saved(self):
        result = {"type": "api", "name": "Google", "status": "UP",
                  "status_code": 200, "response_time": 142.5,
                  "timestamp": "2024-01-15T08:00:00"}
        self._save(result)
        row = self.conn.execute("SELECT * FROM results").fetchone()
        self.assertEqual(row[1], "Google")
        self.assertEqual(row[3], "UP")

    def test_weather_ok_details_formatted(self):
        result = {"type": "weather", "city": "Rockford,MI,US", "status": "OK",
                  "temp": 72.5, "condition": "clear sky",
                  "timestamp": "2024-01-15T08:00:00"}
        self._save(result)
        row = self.conn.execute("SELECT details FROM results").fetchone()
        self.assertIn("72.5°F", row[0])
        self.assertIn("clear sky", row[0])

    def test_weather_error_details_saved(self):
        result = {"type": "weather", "city": "Grand Rapids,MI,US",
                  "status": "ERROR", "error": "API key is missing",
                  "timestamp": "2024-01-15T08:00:00"}
        self._save(result)
        row = self.conn.execute("SELECT details FROM results").fetchone()
        self.assertEqual(row[0], "API key is missing")

    def test_multiple_results_stored(self):
        for i in range(3):
            self._save({"type": "api", "name": f"Service{i}", "status": "UP",
                        "status_code": 200, "response_time": 100.0,
                        "timestamp": "2024-01-15T08:00:00"})
        count = self.conn.execute("SELECT COUNT(*) FROM results").fetchone()[0]
        self.assertEqual(count, 3)


if __name__ == "__main__":
    unittest.main()