import requests
import time

def check_endpoint(name, url, retries=3):
    for attempt in range(retries):
        try:
            start = time.time()
            response = requests.get(url, timeout=5)
            elapsed = round((time.time() - start) * 1000, 2)

            status = "UP" if response.status_code == 200 else "DEGRADED"

            return {
                "type": "api",
                "name": name,
                "status": status,
                "status_code": response.status_code,
                "response_time": elapsed
            }

        except Exception:
            time.sleep(1)

    return {
        "type": "api",
        "name": name,
        "status": "DOWN"
    }