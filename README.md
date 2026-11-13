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

## Tài liệu đồ án (thư mục `docs/`)

| File | Nội dung |
|---|---|
| `docs/report/MSSV_UETCN3124_CTF_Report.md` | **Báo cáo chính** — đủ 12 mục theo mục 6.3 của đề bài, đã có nội dung kỹ thuật + số liệu thật |
| `docs/report/report.css` | CSS in A4 (font, bảng, ngắt trang) |
| `docs/report/build_pdf.sh` | Kiểm tra trước khi nộp + xuất HTML/PDF |
| `docs/report/evidence/README.md` | Danh sách 5 ảnh bắt buộc cần chụp + cách chụp |
| `docs/logbook.md` | Nhật ký làm việc, phân bổ 30 giờ, 9 lỗi & bài học (mục 5.4) |
| `docs/rubric-checklist.md` | Ánh xạ TC1–TC4 → mục báo cáo, checklist nộp bài, quy ước đặt tên file |
| `docs/references.md` | 12 tài liệu IEEE + hướng dẫn trích dẫn + liêm chính học thuật |
| `docs/README.md` | Hướng dẫn sử dụng toàn bộ thư mục `docs/` |

Quy trình nộp bài:

```bash
bash docs/report/build_pdf.sh --check   # kiểm placeholder, hình thiếu, đủ 12 mục, độ dài
bash docs/report/build_pdf.sh           # xuất docs/report/report.html
# mở report.html bằng Edge/Chrome -> Ctrl+P -> Save as PDF (bật "Headers and footers")
```

## Dàn ý kỹ thuật (ánh xạ vào 12 mục của báo cáo)

> ⚠️ Cấu trúc **chính thức** phải theo mục 6.3 trong tài liệu hướng dẫn của giảng
> viên — **12 mục**: Tóm tắt · Giới thiệu · Bối cảnh & kiến thức nền · Môi trường
> & công cụ · Quy trình từng bước · Kết quả · Phân tích kỹ thuật & phòng thủ ·
> Tùy biến/mở rộng · Đánh giá & bài học · Kết luận · Tài liệu tham khảo · Phụ lục.
>
> Danh sách 7 gạch đầu dòng dưới đây chỉ là **bản nháp nội dung kỹ thuật**, đã
> được ánh xạ đầy đủ vào báo cáo trong `docs/report/`. Giữ lại đây để tra nhanh.

1. Giới thiệu SSRF: định nghĩa, OWASP Top 10 (A10:2021), tác động thực tế
   (vd. Capital One 2019 breach qua SSRF tới AWS metadata service).
2. Mô hình lab: sơ đồ kiến trúc 2 network, vai trò từng container.
3. Challenge 1: phân tích code lỗ hổng trong `app.py`, liệt kê payload
   bypass, PoC từng bước (có screenshot/log request-response).
4. Challenge 2: khái niệm SSRF pivoting, quá trình quét dải IP nội bộ, PoC
   lấy FLAG2 + metadata/credentials, phân tích mức độ nghiêm trọng.
5. Vá lỗi: so sánh `app.py` vs `app_patched.py` theo từng lỗ hổng, giải thích
   vì sao allowlist + resolve DNS + chặn redirect xử lý được root cause thay
   vì chỉ patch triệu chứng. Nêu rõ **hạn chế còn lại**: cửa sổ TOCTOU / DNS
   rebinding giữa lúc `validate_url()` và `requests.get()` (xem docstring
   `validate_url` trong `app_patched.py`).
6. Kiểm thử lại: kết quả `test_patch.py` (nhóm A–C bị chặn, nhóm D là
   false-positive vẫn hoạt động), kèm **negative control** chạy trên bản lỗ hổng.
7. Kết luận & khuyến nghị tổng quát (áp dụng cho môi trường cloud thật: network
   policy, IMDSv2, egress filtering...).

