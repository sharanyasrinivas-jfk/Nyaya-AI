FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV HOST=0.0.0.0 DB_PATH=/data/app.db
RUN mkdir /data && useradd app && chown app /data
USER app
EXPOSE 8000
CMD ["python", "server.py"]
