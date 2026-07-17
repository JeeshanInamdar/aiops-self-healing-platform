import json
import requests
import time
import numpy as np
from sklearn.linear_model import LinearRegression

PROMETHEUS_URL = "http://prometheus:9090"

QUERY = """
container_memory_usage_bytes
"""

memory_history = []

MAX_MEMORY = 8 * 1024 * 1024 * 1024

print("Predictive Analytics Started", flush=True)


def write_event(event_type):

    event = {
        "service": "infrastructure",
        "event_type": event_type,
        "severity": "warning",
        "timestamp": time.time()
    }

    with open("events.jsonl", "a") as f:
        f.write(json.dumps(event) + "\n")

    print("[EVENT]", event, flush=True)


def get_memory_metric():

    try:

        response = requests.get(
            f"{PROMETHEUS_URL}/api/v1/query",
            params={"query": QUERY},
            timeout=10
        )

        data = response.json()

        result = data["data"]["result"]

        if not result:
            return None

        return float(result[0]["value"][1])

    except Exception as e:
        print(e, flush=True)
        return None


while True:

    value = get_memory_metric()

    if value:

        memory_history.append(value)

        print(
            f"Memory={value/1024/1024:.2f} MB",
            flush=True
        )

        if len(memory_history) >= 10:

            X = np.arange(
                len(memory_history)
            ).reshape(-1, 1)

            y = np.array(memory_history)

            model = LinearRegression()

            model.fit(X, y)

            growth_rate = model.coef_[0]

            remaining = MAX_MEMORY - y[-1]

            if growth_rate > 0:

                samples_left = remaining / growth_rate

                minutes_left = samples_left / 6

                print(
                    f"Predicted Exhaustion="
                    f"{minutes_left:.2f} minutes",
                    flush=True
                )

                if minutes_left < 15:

                    print(
                        "[PREDICTIVE ALERT]",
                        flush=True
                    )

                    write_event(
                        "memory_exhaustion_predicted"
                    )

    time.sleep(10)
