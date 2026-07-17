from fastapi import FastAPI
import subprocess
import time

from mttr_tracker import record_mttr

app = FastAPI()


@app.post("/remediate")
def remediate(payload: dict):

    service = payload.get("service")
    incident_id = payload.get("incident_id")
    anomaly_time = payload.get("anomaly_time")

    if not service:

        return {
            "status": "error",
            "message": "service missing"
        }

    restart_start = time.time()

    subprocess.run(
        [
            "/app/remediation_scripts/restart_service.sh",
            service
        ]
    )

    restart_end = time.time()

    if anomaly_time:

        try:

            record_mttr(
                service=service,
                anomaly_time=float(anomaly_time),
                recovery_time=restart_end
            )

        except Exception as e:

            print(
                f"MTTR Error: {e}"
            )

    return {
        "status": "success",
        "service": service,
        "incident_id": incident_id,
        "restart_time_seconds": round(
            restart_end - restart_start,
            2
        )
    }
