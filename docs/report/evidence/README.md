# Thư mục bằng chứng (screenshot)

Đặt **ảnh chụp màn hình** vào chính thư mục này với **đúng tên file** dưới đây.
Báo cáo `docs/report/MSSV_UETCN3124_CTF_Report.md` đã tham chiếu sẵn các đường dẫn
`evidence/<tên file>` — chỉ cần bỏ ảnh vào là hình sẽ hiện khi xuất PDF.

## Danh sách ảnh bắt buộc

| Tên file | Chụp gì | Cách chụp |
|---|---|---|
| `h4-1-architecture.png` | Sơ đồ kiến trúc: 2 network (`dmz-net` 172.20.0.0/24, `internal-net` 172.21.0.0/24) và 3 container với IP đã gán | Vẽ bằng draw.io/diagrams.net → Export PNG (200 DPI). Xem mẫu mô tả trong mục 4.1 của báo cáo |
| `h5-1-ch1-flag.png` | Terminal chạy `exploit_ch1_bypass.py` và hiện dòng `[+] FLAG1: FLAG{...}` | Chụp **cả prompt lệnh** + output, để thấy được lệnh nào đã chạy |
| `h5-2-ch2-metadata.png` | Terminal chạy `exploit_ch2_scanner.py`: dòng "Dừng sớm", metadata, credentials, `[+] FLAG2: FLAG{...}` | Chụp cả cửa sổ, không cắt mất phần đầu output |
| `h6-1-test-patch-pass.png` | `test_patch.py --target http://localhost:5001` → 16 dòng `OK (bị chặn)` + dòng `OK (vẫn fetch được)` + `TẤT CẢ test đạt` | Nên chụp thêm `echo $?` ra `0` |
| `h6-2-test-patch-fail.png` | `test_patch.py --target http://localhost:5000` (bản lỗ hổng) → các dòng `FAIL` + `echo $?` ra `1` | Đây là **negative control**, rất quan trọng cho phần phản biện |

## Ảnh khuyến khích (càng tốt cho điểm "tài liệu hoá")

| Tên file | Chụp gì |
|---|---|
| `h6-3-logs.png` | `docker compose logs --no-color web-dmz-patched \| grep "SSRF bị chặn" \| head` |
| `h7-1-burp.png` | Request do **server** thực hiện, bắt bằng Burp (`--proxy http://127.0.0.1:8080`) — chứng minh request thật sự đi ra từ container |
| `h4-2-compose-ps.png` | `docker compose ps` với 3 service `(healthy)` |
| `h5-3-patch-diff.png` | Diff `app.py` vs `app_patched.py` (VS Code) |

## Quy ước đặt tên

`h<chương>-<số thứ tự>-<mô-tả-ngắn>.png`

Ví dụ: `h5-2-ch2-metadata.png` = Hình ở chương 5, hình thứ 2.

## Yêu cầu kỹ thuật

- Định dạng **PNG** (không dùng JPG để tránh nhoè chữ trên terminal).
- Độ phân giải đủ đọc được chữ: chụp ở 100% zoom, hoặc 150–200 DPI.
- **Không crop mất prompt / tên lệnh** — phần quan trọng nhất của bằng chứng là
  chứng minh *lệnh nào đã được chạy*, không chỉ kết quả.
- Có thể dùng Windows + `Win + Shift + S` (Snipping Tool) hoặc `Alt + PrtScr`.

## Cách chụp nhanh (PowerShell / Windows Terminal)

Chạy lab rồi chạy lần lượt từng lệnh dưới, chụp lại sau mỗi lệnh:

```bash
docker compose up --build -d --wait
docker compose ps
python3 exploits/exploit_ch1_bypass.py --target http://localhost:5000
python3 exploits/exploit_ch2_scanner.py --target http://localhost:5000 \
    --subnet 172.21.0.0/24 --port 8080 --threads 64
python3 exploits/test_patch.py --target http://localhost:5001 ; echo "exit=$?"
python3 exploits/test_patch.py --target http://localhost:5000 ; echo "exit=$?"
docker compose logs --no-color web-dmz-patched | grep "SSRF bị chặn" | head
```

> Kiểm tra nhanh ảnh nào còn thiếu: `bash docs/report/build_pdf.sh --check`
