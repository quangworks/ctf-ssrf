FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY server.py flag2.txt ./

EXPOSE 8080

CMD ["python", "server.py"]
