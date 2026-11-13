FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py app_patched.py flag1.txt ./
COPY templates/ templates/

EXPOSE 5000

# Mặc định chạy bản DỄ TỔN THƯƠNG để phục vụ demo khai thác.
# docker-compose.yml KHÔNG sửa file này mà override CMD cho service
# `web-dmz-patched` (cổng 5001) -> luôn có 2 bản chạy song song để so sánh.
CMD ["python", "app.py"]
