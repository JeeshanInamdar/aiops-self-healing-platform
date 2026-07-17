import json
import time
import uuid
import requests

EVENT_WINDOW = 30

EVENT_FILE = "events.jsonl"
INCIDENT_FILE = "incidents.jsonl"

AUTOMATION_WEBHOOK = "http://automation-engine:9000/remediate"

print("Event Correlator Started", flush=True)

processed_events = set()


def load_events():
    try:
        with open(EVENT_FILE, "r") as f:
            return [json.loads(line) for line in f if line.strip()]
    except FileNotFoundError:
        return []


def save_incident(incident):
    with open(INCIDENT_FILE, "a") as f:
        f.write(json.dumps(incident) + "\n")


def trigger_remediation(
    service_name,
    incident_id,
    anomaly_time
):
    try:

        response = requests.post(
            AUTOMATION_WEBHOOK,
            json={
                "service": service_name,
                "incident_id": incident_id,
                "anomaly_time": anomaly_time
            },
            timeout=10
        )

        print(
            f"[AUTOMATION] Triggered for "
            f"{service_name} "
            f"Status={response.status_code}",
            flush=True
        )

    except Exception as e:

        print(
            f"[AUTOMATION ERROR] {e}",
            flush=True
        )


while True:

    events = load_events()

    if not events:
        time.sleep(5)
        continue

    current_time = time.time()

    recent_events = []

    for event in events:

        event_key = (
            event["service"],
            event["event_type"],
            int(event["timestamp"])
        )

        if event_key in processed_events:
            continue

        if current_time - event["timestamp"] <= EVENT_WINDOW:
            recent_events.append(event)

    if len(recent_events) >= 2:

        root_cause = recent_events[0]

        incident = {
            "incident_id": f"INC-{uuid.uuid4().hex[:8]}",
            "created_at": time.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "anomaly_time": root_cause["timestamp"],
            "root_cause": root_cause,
            "related_events": recent_events[1:]
        }

        print(
            "\n[INCIDENT CREATED]\n"
            + json.dumps(
                incident,
                indent=4
            ),
            flush=True
        )

        save_incident(incident)

        for event in recent_events:

            processed_events.add(
                (
                    event["service"],
                    event["event_type"],
                    int(event["timestamp"])
                )
            )

        #
        # Auto-remediation logic
        #

        if root_cause["service"] == "order-service":

            trigger_remediation(
                "aiops-self-healing-platform-order-1",
                incident["incident_id"],
                incident["anomaly_time"]
            )

        elif root_cause["service"] == "frontend":

            trigger_remediation(
                "aiops-self-healing-platform-frontend-1",
                incident["incident_id"],
                incident["anomaly_time"]
            )

        elif root_cause["service"] == "infrastructure":

            print(
                "[PREDICTIVE ALERT] Infrastructure issue detected",
                flush=True
            )

    time.sleep(10)
