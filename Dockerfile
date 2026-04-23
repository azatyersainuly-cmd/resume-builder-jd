FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY pyproject.toml ./
RUN pip install --upgrade pip && pip install \
    "fastapi>=0.115.0" \
    "uvicorn[standard]>=0.32.0" \
    "python-multipart>=0.0.12" \
    "jinja2>=3.1.4" \
    "pypdf>=5.1.0" \
    "python-docx>=1.1.2" \
    "reportlab>=4.2.5" \
    "google-generativeai>=0.8.3" \
    "openai>=1.54.0" \
    "pydantic>=2.9.2" \
    "httpx>=0.27.2"

COPY app ./app

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
