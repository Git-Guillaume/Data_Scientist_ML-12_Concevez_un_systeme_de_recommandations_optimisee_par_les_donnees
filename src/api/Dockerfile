FROM python:3.14-slim

WORKDIR /app

COPY src/api/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src
COPY models/rf.joblib ./models/rf.joblib
COPY data/02_traitee/CYP_yield_merged.csv ./data/02_traitee/CYP_yield_merged.csv

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]