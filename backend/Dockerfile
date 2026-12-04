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
# Git y el umask del host pueden dejar archivos nuevos sin lectura para el runtime.
# El código permanece propiedad de root y no es escribible por el usuario de la app.
RUN find /app/app -type d -exec chmod 0755 {} + \
    && find /app/app -type f -exec chmod 0644 {} +
ENV DATABASE_URL=sqlite:////var/lib/cyberlens/cyberlens.db
USER 10001:10001
# Fallar durante el build si el usuario real no puede importar el detector.
RUN python -c "from app.analyzer.brand_catalog import BRAND_CATALOG; from app.analyzer.url_analyzer import analyze_url; assert BRAND_CATALOG; assert analyze_url('https://example.com/')['risk_level'] == 'low'"
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
