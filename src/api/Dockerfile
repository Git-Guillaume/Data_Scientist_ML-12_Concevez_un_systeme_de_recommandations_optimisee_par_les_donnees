FROM python:3.14-slim

WORKDIR /app

COPY src/api/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY models/rf.joblib ./models/rf.joblib
COPY data/02_traitee/CYP_yield_merged.csv ./data/02_traitee/CYP_yield_merged.csv

EXPOSE 8000

HEALTHCHECK CMD curl --fail http://localhost:8000/health || exit 1

CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]