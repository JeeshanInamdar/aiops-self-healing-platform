import json

REPORT_FILE = "/data/mttr_report.jsonl"


def record_mttr(service, anomaly_time, recovery_time):

    mttr = recovery_time - anomaly_time

    report = {
        "service": service,
        "anomaly_time": anomaly_time,
        "recovery_time": recovery_time,
        "mttr_seconds": round(mttr, 2)
    }

    with open(REPORT_FILE, "a") as f:
        f.write(json.dumps(report) + "\n")

    print(
        f"[MTTR] {service}: {mttr:.2f} seconds"
    )
