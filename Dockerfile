FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY pyproject.toml README.md LICENSE ./
COPY cv_parser ./cv_parser
RUN pip install --no-cache-dir ".[api]"

RUN useradd --create-home app && mkdir -p /data && chown app /data
USER app
ENV DATABASE_URL=sqlite:////data/cv_parser.db

EXPOSE 5000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health')"
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "cv_parser.api:create_app()"]
