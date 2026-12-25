FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends libreoffice-impress fonts-liberation fonts-dejavu-core && rm -rf /var/lib/apt/lists/*
WORKDIR /srv/api
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app
RUN useradd -m yopdim && mkdir -p /srv/data && chown yopdim /srv/data
USER yopdim
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
