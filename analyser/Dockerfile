FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN groupadd --gid 10001 analyser \
    && useradd --uid 10001 --gid 10001 \
       --no-create-home analyser

COPY --chown=10001:10001 analyser/*.py /app/analyser/

RUN mkdir -p /data/reports \
    && chown -R 10001:10001 /data

USER 10001:10001

CMD ["python", "-m", "analyser"]
