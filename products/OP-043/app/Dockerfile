# Optional container deployment choice (not tested in this iOS build environment).
FROM python:3.12-slim
WORKDIR /app
COPY . .
ENV APP_DB=/data/invoices.db
VOLUME ["/data"]
EXPOSE 8081
CMD ["python", "server.py", "--host", "0.0.0.0", "--port", "8081"]
