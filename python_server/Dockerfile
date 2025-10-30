FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir --upgrade -r /app/requirements.txt
COPY . /app
EXPOSE 8000
ENV OPA_ADDR=http://opa:8181
ENV DATABASE_URL=postgresql://pap_admin:securepassword@postgres:5432/papdb
CMD ["uvicorn", "wrapper:app", "--host", "0.0.0.0", "--port", "8000"]
