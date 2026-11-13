# Tài liệu đồ án (docs/)

Thư mục này chứa **toàn bộ sản phẩm tài liệu** của đồ án thực hành CTF
(UET.CN3124). Xem `../README.md` để biết cách chạy lab.

---

## Cấu trúc

```
docs/
├── README.md                     ← bạn đang ở đây
├── logbook.md                    ← nhật ký làm việc + phân bổ 30 giờ (mục 5.4)
├── rubric-checklist.md           ← ánh xạ TC1–TC4 → mục báo cáo + checklist nộp (mục 9)
├── references.md                 ← IEEE + hướng dẫn trích dẫn + liêm chính học thuật
└── report/
    ├── MSSV_UETCN3124_CTF_Report.md   ← BÁO CÁO CHÍNH (12 mục, bản nháp đã có nội dung)
    ├── report.css                     ← CSS in A4 (font, bảng, ngắt trang, số trang)
    ├── build_pdf.sh                   ← script kiểm tra + xuất HTML/PDF
    ├── report.html                    ← (sinh tự động) mở bằng Edge/Chrome để in PDF
    └── evidence/
        ├── README.md                  ← danh sách ảnh cần chụp + cách chụp
        └── *.png                      ← (bạn bỏ ảnh vào đây)
```

---

## Bắt đầu nhanh

### Bước 1 — Điền thông tin cá nhân

Mở `report/MSSV_UETCN3124_CTF_Report.md`, thay các placeholder:

| Placeholder | Thay bằng |
|---|---|
| `[Họ và tên]` | Họ tên đầy đủ của bạn |
| `[MSSV]` | Mã số sinh viên |
| `[Lớp]` | Lớp / khoá |
| `[dd/mm/yyyy]` | Ngày nộp, hạn nộp |
| `[tháng/năm]` | Tháng/năm trên bìa |

### Bước 2 — Chụp ảnh bằng chứng

Đọc `report/evidence/README.md`, chạy lab rồi chụp **5 ảnh bắt buộc** với đúng
tên file. Báo cáo đã tham chiếu sẵn đường dẫn.

### Bước 3 — Cá nhân hoá phần nhận xét

Báo cáo hiện có sẵn nội dung kỹ thuật (số liệu, log, phân tích đều là kết quả chạy
thật). Nhưng các câu ở mục **9.3 (bài học rút ra)** và `logbook.md` **cần là lời
của chính bạn** — hãy đọc lại, chỉnh sửa, bổ sung trải nghiệm thật của bạn.

### Bước 4 — Kiểm tra và xuất PDF

```bash
# Kiểm tra trước khi nộp (placeholder, hình thiếu, đủ 12 mục, độ dài, số tài liệu)
bash docs/report/build_pdf.sh --check

# Xuất HTML -> mở bằng Edge/Chrome -> Ctrl+P -> Save as PDF
bash docs/report/build_pdf.sh
```

Hoặc nếu có `pandoc` + `weasyprint`/`wkhtmltopdf`:

```bash
bash docs/report/build_pdf.sh --pdf
```

> **Lưu ý về số trang:** khi in bằng Chrome/Edge phải **bật "Headers and footers"**
> trong hộp thoại in thì mới có số trang (Chrome không hỗ trợ đánh số trang bằng
> CSS `@page`). Nếu dùng `pandoc --pdf-engine=weasyprint` thì số trang tự động.

---

## Nguồn thông tin nào dùng để viết báo cáo

| Cần gì | Xem ở đâu |
|---|---|
| Số liệu, output, log thật | Phụ lục B của báo cáo (đã có sẵn, lấy từ lần chạy thực tế) |
| Thời gian làm việc, lỗi gặp phải | `logbook.md` |
| Báo cáo đang phục vụ tiêu chí nào | `rubric-checklist.md` §1 |
| Trích dẫn nguồn nào cho phần nào | `references.md` §2 |
| Cần chụp ảnh gì | `report/evidence/README.md` |

---

## Thứ tự hoàn thành đề xuất

1. `report/evidence/README.md` → chụp 5 ảnh (khoảng 30 phút).
2. Điền placeholder trong báo cáo (5 phút).
3. Đọc lại mục 9.3 + `logbook.md`, viết lại bằng lời của bạn (30 phút).
4. `bash docs/report/build_pdf.sh --check` → sửa các mục còn cảnh báo.
5. Xuất PDF, kiểm tra ≤ 15 trang + có số trang + hình hiển thị đúng.
6. Đổi tên file theo `rubric-checklist.md` §4 và đóng gói zip.
