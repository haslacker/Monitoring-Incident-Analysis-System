def evaluate(result, config):
    alerts = []

    # DEMO MODE: always trigger alerts
    if config.get("mode") == "demo":
        alerts.append(f"DEMO ALERT: Issue detected for {result.get('name') or result.get('city')}")
        return alerts

    # --- API alerts ---
    if result["type"] == "api":
        if result["status"] != "UP":
            alerts.append(f"{result['name']} is {result['status']}")

    # --- Weather alerts ---
    if result["type"] == "weather":

        # Handle API failure FIRST
        if result.get("status") == "ERROR":
            alerts.append(
                f"Weather API failed for {result['city']}: {result.get('error', 'Unknown error')}"
            )
            return alerts  # stop here, don't check temp

        # Normal logic (only if no error)
        if result["temp"] > config["thresholds"]["temp_high"]:
            alerts.append(f"High temp in {result['city']}: {result['temp']}")

        if result["temp"] < config["thresholds"]["temp_low"]:
            alerts.append(f"Low temp in {result['city']}: {result['temp']}")

    return alerts