FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /opt/config-init

COPY app ./app

ENTRYPOINT ["python", "/opt/config-init/app/main.py"]
