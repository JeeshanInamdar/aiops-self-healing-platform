FROM python:3.11-slim

WORKDIR /app


RUN apt-get update && \
    apt-get install -y docker.io


ENV PYTHONUNBUFFERED=1

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN chmod +x remediation_scripts/restart_service.sh

CMD ["uvicorn", "webhook_receiver:app", "--host", "0.0.0.0", "--port", "9000"]
