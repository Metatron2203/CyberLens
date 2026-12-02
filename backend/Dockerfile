FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && pip check \
    && groupadd --gid 10001 cyberlens \
    && useradd --uid 10001 --gid 10001 --no-create-home cyberlens \
    && mkdir -p /var/lib/cyberlens \
    && chown 10001:10001 /var/lib/cyberlens
COPY app ./app
ENV DATABASE_URL=sqlite:////var/lib/cyberlens/cyberlens.db
USER 10001:10001
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
