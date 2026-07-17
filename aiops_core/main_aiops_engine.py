import threading
import subprocess


def run_anomaly_detector():

    subprocess.run(
        ["python", "anomaly_detector.py"]
    )


def run_predictive_alert():

    subprocess.run(
        ["python", "predictive_alert.py"]
    )


def run_event_correlator():

    subprocess.run(
        ["python", "event_correlator.py"]
    )


threading.Thread(
    target=run_anomaly_detector
).start()

threading.Thread(
    target=run_predictive_alert
).start()

threading.Thread(
    target=run_event_correlator
).start()

while True:
    pass
