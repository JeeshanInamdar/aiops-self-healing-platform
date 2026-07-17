import json
import time
import requests
import numpy as np
from sklearn.ensemble import IsolationForest

PROMETHEUS_URL = "http://prometheus:9090"

LATENCY_QUERY = """
sum(rate(http_request_duration_highr_seconds_sum[1m]))
"""

UP_QUERY = "up"

WINDOW_SIZE = 120
Z_SCORE_THRESHOLD = 3

history = []
down_services = set()

print("AIOps Detector Started", flush=True)


def write_event(service, event_type, severity):

    event = {
        "service": service,
        "event_type": event_type,
        "severity": severity,
        "timestamp": time.time()
    }

    with open("events.jsonl", "a") as f:
        f.write(json.dumps(event) + "\n")

    print("[EVENT]", event, flush=True)


def trigger_remediation(container_name):

    try:

        response = requests.post(
            "http://automation-engine:9000/remediate",
            json={
                "service": container_name
            },
            timeout=5
        )

        print(
            f"[SELF-HEALING] Restart requested for {container_name}",
            flush=True
        )

    except Exception as e:

        print(
            f"[SELF-HEALING ERROR] {e}",
            flush=True
        )


def check_service_health():

    try:

        response = requests.get(
            f"{PROMETHEUS_URL}/api/v1/query",
            params={"query": UP_QUERY},
            timeout=10
        )

        results = response.json()["data"]["result"]

        for item in results:

            service_name = item["metric"].get(
                "job",
                "unknown"
            )

            status = float(
                item["value"][1]
            )

            if status == 0:

                if service_name not in down_services:

                    down_services.add(
                        service_name
                    )

                    print(
                        f"[SERVICE DOWN] {service_name}",
                        flush=True
                    )

                    write_event(
                        service_name,
                        "service_down",
                        "critical"
                    )

                    container_map = {
                        "frontend":
                        "aiops-self-healing-platform-frontend-1",

                        "order":
                        "aiops-self-healing-platform-order-1",

                        "genai":
                        "aiops-self-healing-platform-genai-1"
                    }

                    container_name = container_map.get(
                        service_name
                    )

                    if container_name:

                        trigger_remediation(
                            container_name
                        )

            else:

                if service_name in down_services:

                    down_services.remove(
                        service_name
                    )

                    print(
                        f"[SERVICE RECOVERED] {service_name}",
                        flush=True
                    )

    except Exception as e:

        print(
            f"[HEALTH CHECK ERROR] {e}",
            flush=True
        )


def get_latency_metric():

    try:

        response = requests.get(
            f"{PROMETHEUS_URL}/api/v1/query",
            params={"query": LATENCY_QUERY},
            timeout=10
        )

        data = response.json()

        result = data["data"]["result"]

        if not result:
            return None

        return float(
            result[0]["value"][1]
        )

    except Exception as e:

        print(
            f"Prometheus Error: {e}",
            flush=True
        )

        return None


while True:

    #
    # Health monitoring
    #
    check_service_health()

    #
    # Latency anomaly detection
    #
    value = get_latency_metric()

    if value is not None:

        history.append(value)

        if len(history) > WINDOW_SIZE:
            history.pop(0)

        print(
            f"[METRIC] {value:.4f}",
            flush=True
        )

        if len(history) >= 5:

            mean = np.mean(history)
            std = np.std(history)

            if std > 0:

                z_score = (
                    value - mean
                ) / std

                print(
                    f"Current={value:.4f} "
                    f"Mean={mean:.4f} "
                    f"Z={z_score:.2f}",
                    flush=True
                )

                if abs(
                    z_score
                ) > Z_SCORE_THRESHOLD:

                    print(
                        "[ANOMALY] Z-Score",
                        flush=True
                    )

                    write_event(
                        "order-service",
                        "latency_spike",
                        "critical"
                    )

        if len(history) >= 30:

            try:

                X = np.array(
                    history
                ).reshape(-1, 1)

                model = IsolationForest(
                    contamination=0.05,
                    random_state=42
                )

                predictions = model.fit_predict(X)

                if predictions[-1] == -1:

                    write_event(
                        "order-service",
                        "isolation_forest_anomaly",
                        "critical"
                    )

            except Exception as e:

                print(
                    e,
                    flush=True
                )

    time.sleep(5)
