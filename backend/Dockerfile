
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt \
    && addgroup --system spendwise \
    && adduser --system --ingroup spendwise spendwise

COPY --chown=spendwise:spendwise app ./app
COPY --chown=spendwise:spendwise migrations ./migrations
COPY --chown=spendwise:spendwise alembic.ini .

USER spendwise

EXPOSE 8000

# Migrations run before the API accepts traffic.
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
