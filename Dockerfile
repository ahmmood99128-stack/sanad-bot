# ffmpeg جاهز من صورة ثابتة — من غير apt-get، البناء أسرع وأخف بكتير
FROM mwader/static-ffmpeg:latest AS ffmpeg

FROM python:3.12-slim

COPY --from=ffmpeg /ffmpeg /usr/local/bin/ffmpeg
COPY --from=ffmpeg /ffprobe /usr/local/bin/ffprobe
RUN chmod +x /usr/local/bin/ffmpeg /usr/local/bin/ffprobe

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DATA_DIR=/tmp/sanad-data \
    PORT=8080

RUN mkdir -p /tmp/sanad-data

EXPOSE 8080

CMD ["python", "bot.py"]
