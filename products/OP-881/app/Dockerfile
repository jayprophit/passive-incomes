# Optional container deployment blueprint (not built in this environment)
FROM python:3.12-slim
WORKDIR /app
COPY . .
ENV APP_DB=/data/impact.db
VOLUME ["/data"]
EXPOSE 8081
CMD ["python", "server.py", "--host", "0.0.0.0", "--port", "8081"]
