# DoAn_CTF_SSRF

Lab SSRF (Server-Side Request Forgery) gồm 2 challenge, mô phỏng mô hình
DMZ server pivot sang mạng nội bộ chứa cloud metadata/admin service.

## Triển khai

```bash
docker compose up --build -d --wait
docker compose ps          # chờ cả 3 service chuyển sang (healthy)
```

| Service | Cổng host | Chạy file | Vai trò |
|---|---|---|---|
| `web-dmz` | `5000` | `app.py` | Bản **cố tình có lỗ hổng** (mục tiêu khai thác) |
| `web-dmz-patched` | `5001` | `app_patched.py` | Bản **đã vá** — chạy song song để so sánh |
| `internal-service` | *không map* | `server.py` | Mạng nội bộ `internal-net`, không truy cập trực tiếp được |

Web app: http://localhost:5000 (lỗ hổng) · http://localhost:5001 (đã vá)

Cài dependency cho script khai thác:

```bash
pip install -r exploits/requirements.txt
```

## Challenge 1 — Lấy FLAG1 (SSRF cơ bản + bypass blacklist)

```bash
cd exploits
python3 exploit_ch1_bypass.py --target http://localhost:5000
# quan sát request thật do server thực hiện qua Burp Suite:
python3 exploit_ch1_bypass.py --target http://localhost:5000 --proxy http://127.0.0.1:8080
```

Script thử 6 cách biểu diễn khác nhau của `127.0.0.1` mà blacklist dạng so khớp
chuỗi không bắt được (`127.1`, octal, decimal, hex, zero-padding).

## Challenge 2 — Lấy FLAG2 (SSRF Pivoting sang internal-service)

```bash
cd exploits
python3 exploit_ch2_scanner.py --target http://localhost:5000 \
    --subnet 172.21.0.0/24 --port 8080 --threads 64
```

Script quét **đa luồng** dải `internal-net` qua endpoint `/fetch`, dừng ngay khi
thấy banner `internal-metadata-service`, sau đó khai thác:

- `/latest/meta-data/` → danh mục metadata
- `/latest/meta-data/iam/security-credentials/` → "credentials" giả lập (mô phỏng AWS IMDS)
- `/admin/flag2` → **FLAG2**

## Demo bản vá (Patching)

Không cần sửa file nào: `docker compose` đã dựng sẵn bản vá ở cổng **5001**
(`command: ["python", "app_patched.py"]` override CMD trong `Dockerfile`).

```bash
cd exploits
# Kiểm bản ĐÃ VÁ -> kỳ vọng PASS (exit code 0)
python3 test_patch.py --target http://localhost:5001

# Negative control: chạy trên bản LỖ HỔNG -> kỳ vọng FAIL (exit code 1),
# chứng minh bộ test thực sự phát hiện được lỗ hổng.
python3 test_patch.py --target http://localhost:5000

# Lab không có internet -> bỏ qua test false-positive
python3 test_patch.py --target http://localhost:5001 --skip-safe
```

`test_patch.py` kiểm 4 nhóm:

| Nhóm | Nội dung | Kỳ vọng |
|---|---|---|
| A | 8 payload bypass loopback (CH1) | 403 |
| B | 5 đích private/link-local (CH2, gồm `169.254.169.254`) | 403 |
| C | `file://`, `gopher://`, URL có credential nhúng | 403 |
| D | URL công khai hợp lệ (`https://example.com`) | **không** bị chặn |

Nhóm D là **test false-positive**: nếu bản vá chặn tất cả URL thì nó đã vô hiệu
hoá tính năng chứ không phải vá đúng lỗ hổng.