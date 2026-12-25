FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends libreoffice-impress libreoffice-writer fonts-liberation fonts-dejavu-core && rm -rf /var/lib/apt/lists/*
RUN apt-get update && apt-get install -y --no-install-recommends fonts-crosextra-carlito poppler-utils fontconfig && rm -rf /var/lib/apt/lists/*
WORKDIR /srv/backend
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY fonts /usr/share/fonts/truetype/yopdim
RUN fc-cache -f
COPY . .
