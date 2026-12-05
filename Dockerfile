FROM python:3.12-slim

# ffmpeg لازم لتحويل الصوت من mp3 لـ ogg/opus (voice note حقيقي في تيليجرام)
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DATA_DIR=/tmp/sanad-data

RUN mkdir -p /tmp/sanad-data

CMD ["python", "bot.py"]
