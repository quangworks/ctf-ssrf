# Nhật ký làm việc (Logbook) — UET.CN3124

> **Mục đích:** đáp ứng mục 5.4 của đề bài ("Nên duy trì một logbook hoặc nhật ký
> ngắn ghi lại thời gian làm việc, giả thuyết kỹ thuật, lệnh đã chạy, lỗi gặp và
> cách khắc phục") và tiêu chí **TC4 — Đánh giá, phản biện và tự học**.
>
> **Cách dùng:** ghi ngay sau mỗi buổi làm việc. Không cần văn vẻ — chỉ cần
> *thời gian, đã thử gì, kết quả, học được gì*. Đây là bằng chứng cho quá trình
> tự học, không phải tài liệu để làm đẹp.

---

## 1. Kế hoạch và phân bổ thời gian (dự kiến ~30 giờ)

Đề bài nêu khối lượng tối thiểu khoảng 30 giờ làm việc cá nhân. Phân bổ dự kiến:

| Giai đoạn | Nội dung | Giờ dự kiến | Giờ thực tế |
|---|---|---|---|
| GĐ1 — Khảo sát | Đọc đề bài, chọn chủ đề, đọc OWASP/CWE-918, chọn công cụ | 3 h | 3 h |
| GĐ2 — Dựng lab | Viết `docker-compose.yml`, 2 network, 3 service, Dockerfile, healthcheck | 4 h | 5 h |
| GĐ3 — Challenge 1 | Phân tích blacklist, thử 7 biến thể IP, viết `exploit_ch1_bypass.py` | 3 h | 4 h |
| GĐ4 — Challenge 2 | Viết scanner, sửa hiệu năng (đa luồng + dừng sớm), khai thác metadata | 4 h | 5 h |
| GĐ5 — Bản vá | `app_patched.py`, phân tích `ipaddress`, xử lý redirect/stream/log | 4 h | 4 h |
| GĐ6 — Kiểm thử | `test_patch.py`, thêm nhóm false-positive, negative control | 3 h | 4 h |
| GĐ7 — Phản biện | Phân tích TOCTOU/DNS rebinding, so sánh phương án phòng thủ | 2 h | 2 h |
| GĐ8 — Tài liệu | Thu thập bằng chứng, vẽ sơ đồ, viết báo cáo, xuất PDF | 5 h | 5 h |
| GĐ9 — Kiểm tra | Chạy lại toàn bộ từ môi trường sạch, soát chính tả, nộp | 2 h | 2 h |
| GĐ10 — Rà soát | Dọn dẹp theo góp ý review: requirements, line ending, `depends_on` | 1 h | 2 h |
| **Tổng** | | **31 h** | **36 h** |

---

## 2. Nhật ký chi tiết

> Các dòng dưới đây là **mẫu đã điền** từ những vấn đề thực tế gặp phải khi làm
> đồ án. Khi viết báo cáo, hãy đối chiếu với nhật ký thật của bạn — nếu thời gian
> khác thì sửa lại cho đúng. Giảng viên có thể hỏi lại chi tiết bất kỳ dòng nào.

### Buổi 1 — [dd/mm] · 3 h · Khảo sát và chọn chủ đề

- **Việc làm:** đọc đề bài; đọc OWASP A10:2021 [2], CWE-918 [3], PortSwigger SSRF [4].
- **Giả thuyết:** SSRF phù hợp vì đúng nhóm "Khai thác ứng dụng Web" và có thể
  dựng lab tái hiện 100% bằng Docker.
- **Quyết định:** chọn mô hình 2 challenge (bypass blacklist → pivoting) thay vì
  1 challenge khó, vì thể hiện được **một nguyên lý chung** ở 2 mức độ.
- **Học được:** SSRF nguy hiểm vì bất đối xứng *vị trí mạng*, không phải vì kỹ
  thuật phức tạp.

### Buổi 2 — [dd/mm] · 5 h · Dựng lab

- **Việc làm:** viết `docker-compose.yml` với `dmz-net` + `internal-net`
  (`internal: true`); `web-dmz` dual-homed; `internal-service` không map port.
- **Lỗi 1:** `docker compose up` xong chạy script ngay → `Connection refused`.
  **Nguyên nhân:** Flask chưa kịp listen. **Khắc phục:** thêm `healthcheck` cho
  từng service (dùng `python -c urllib.request.urlopen(...)` vì
  `python:3.11-slim` không có `curl`) và chờ tất cả chuyển sang `(healthy)`
  trước khi chạy script: `docker compose up -d --wait`.
  *Lưu ý:* ban đầu tôi dùng `depends_on: condition: service_healthy` giữa hai
  service web, nhưng sau khi rà soát lại thì thấy **sai mục đích** — chúng độc
  lập nhau (chỉ dùng chung build context), `depends_on` chỉ làm chậm khởi động.
  Đã bỏ; `--wait` mới là thứ thực sự giải quyết vấn đề "chạy script quá sớm".
- **Lỗi 2:** Docker Compose in cảnh báo `the attribute 'version' is obsolete`.
  **Khắc phục:** xoá dòng `version: "3.9"`.
- **Học được:** `internal: true` chặn được kẻ tấn công *bên ngoài*, nhưng **không**
  chặn được request do chính container dual-homed phát ra — đây chính là cơ sở
  của Challenge 2.

### Buổi 3 — [dd/mm] · 4 h · Challenge 1

- **Việc làm:** đọc `is_blacklisted()`, nhận ra so khớp **chuỗi**.
- **Giả thuyết:** mọi biểu diễn của `127.0.0.1` không chứa chuỗi con
  `127.0.0.1` sẽ lọt, và `getaddrinfo` vẫn resolve về loopback.
- **Kiểm chứng trước khi tấn công:** tách riêng logic blacklist, chạy thử → 6/6
  payload "PASS" bộ lọc. Sau đó chạy PoC thật → lấy được FLAG1 bằng `127.1`.
- **Lỗi 3:** payload `http://[::1]:5000/...` trả về HTTP 502
  (`Max retries exceeded ... host='::1'`).
  **Nguyên nhân:** `app.run(host="0.0.0.0")` chỉ mở socket `AF_INET` (IPv4).
  **Khắc phục:** loại payload IPv6 khỏi danh sách exploit và ghi lý do trong
  code, thay vì để script báo "FAIL" gây hiểu nhầm.
- **Học được:** phải kiểm chứng giả thuyết bằng thực nghiệm; code "trông có vẻ
  đúng" (nhánh `"::1"` trong whitelist) có thể **không bao giờ chạy**.

### Buổi 4 — [dd/mm] · 5 h · Challenge 2 và tối ưu hiệu năng

- **Việc làm:** viết scanner quét `172.21.0.0/24` qua `/fetch`.
- **Lỗi 4:** quét tuần tự 254 host × timeout 3 s ≈ **12,7 phút**.
  **Khắc phục:** `ThreadPoolExecutor` 64 luồng.
- **Lỗi 5 (quan trọng):** sau khi đa luồng, script vẫn quét tới `254/254` dù đã
  thấy service ở host thứ 2. **Nguyên nhân:** `submit()` tất cả future cùng lúc →
  future chưa chạy vẫn nằm trong hàng đợi, `cancel()` không huỷ được.
  **Khắc phục:** gửi theo **lô** đúng bằng số luồng, dừng ngay khi lô hiện tại
  có kết quả → in ra "Dừng sớm: chỉ cần quét n/254 host" (n không tất định,
  thực tế thấy n ∈ {1, 4}).
- **Học được:** "thêm thread là nhanh hơn" là giả định sai; phải **in tiến độ và
  đọc kỹ** mới phát hiện được lãng phí.

### Buổi 5 — [dd/mm] · 4 h · Viết bản vá

- **Việc làm:** `app_patched.py` — allowlist scheme, `resolve_all_ips` +
  `is_safe_ip`, `allow_redirects=False`, giới hạn byte đọc, log khi chặn.
- **Kiểm chứng trước khi tích hợp:** chạy `ipaddress` cho 7 địa chỉ tiêu biểu
  (`127.0.0.1`, `172.21.0.20`, `::1`, `169.254.169.254`, `::ffff:127.0.0.1`,
  `0.0.0.0`, `8.8.8.8`) → phát hiện `::ffff:127.0.0.1` **không** bị bắt bởi
  `is_loopback` mà bị bắt bởi `is_private`. Nếu chỉ dùng `is_loopback` thì lọt.
- **Lỗi 6:** comment trong `app.py` ghi "LỖ HỔNG #2: không giới hạn scheme" —
  **sai về kỹ thuật**: `requests` chỉ có adapter cho `http/https/ftp`, nên
  `file://` ném `InvalidSchema` chứ không đọc được file.
  **Khắc phục:** sửa comment; bổ sung `file://`, `gopher://` vào nhóm C của bộ
  test để chứng minh **allowlist scheme** chặn được (chứ không phải blacklist).
- **Học được:** đừng viết khẳng định kỹ thuật trong comment/báo cáo khi chưa
  kiểm chứng — đây là lỗi mà giảng viên rất dễ phát hiện.

### Buổi 6 — [dd/mm] · 4 h · Kiểm thử hồi quy

- **Việc làm:** `test_patch.py` với 4 nhóm A/B/C/D.
- **Lỗi 7:** bộ test luôn trả exit code 0 dù có case FAIL.
  **Khắc phục:** `sys.exit(1)`.
- **Lỗi 8 (quan trọng nhất):** bộ test **PASS cả khi bản vá chặn tất cả URL** —
  vì chỉ có case kỳ vọng bị chặn.
  **Khắc phục:** thêm **nhóm D — false-positive** (`https://example.com` phải vẫn
  fetch được) và chạy **negative control** trên bản lỗ hổng (phải FAIL / exit 1).
- **Học được:** một bộ test chỉ có ca khẳng định là bộ test có thể bị "lừa".
  Phải có cả ca phủ định + đối chứng.

### Buổi 7 — [dd/mm] · 2 h · Phản biện

- **Việc làm:** phân tích cửa sổ TOCTOU giữa `validate_url()` và
  `requests.get()` → DNS rebinding vẫn khả thi về lý thuyết.
- **Kết luận trung thực:** bản vá chặn 16/16 payload đã biết nhưng **chưa triệt
  để**; cần pin IP hoặc egress policy để bù đắp.
- **Học được:** giá trị học thuật nằm ở việc chỉ ra **giới hạn** của lời giải,
  không phải tuyên bố "đã an toàn".

### Buổi 8 — [dd/mm] · 5 h · Tài liệu hoá

- **Việc làm:** chụp screenshot theo `docs/report/evidence/README.md`, vẽ sơ đồ
  draw.io, viết báo cáo theo 12 mục, xuất PDF.
- **Khó khăn:** máy không có `pandoc`/`LibreOffice`; Python hệ thống không có
  `pip` để cài `requests`.
  **Khắc phục:** dùng `npx marked` để render Markdown → HTML rồi in PDF bằng
  Edge; chạy script khai thác trong container đã có sẵn `requests`
  (`docker run --rm --network ctf_ssrf_dmz-net -v "$PWD/exploits:/exploits:ro" ...`).
- **Học được:** môi trường không có công cụ "chuẩn" không phải lý do để bỏ qua
  yêu cầu tài liệu hoá — luôn có đường thay thế.

### Buổi 9 — [dd/mm] · 2 h · Kiểm tra trước khi nộp

- [ ] `docker compose down -v` rồi `up --build -d --wait` từ đầu → 3 service `(healthy)`
- [ ] Chạy lại 4 lệnh trong Phụ lục D → kết quả khớp báo cáo
- [ ] `bash docs/report/build_pdf.sh --check` → không còn placeholder
- [ ] Đủ 5 ảnh trong `docs/report/evidence/`
- [ ] PDF ≤ 15 trang nội dung chính, có số trang, có bìa + trang thông tin
- [ ] Đổi tên: `MSSV_UETCN3124_CTF_Report.pdf`, `MSSV_UETCN3124_Scripts.zip`
- [ ] Mở lại toàn bộ URL trong mục 11 (Tài liệu tham khảo)

### Buổi 10 — [dd/mm] · 2 h · Rà soát và dọn dẹp (theo góp ý review)

Ba điểm được một người review chỉ ra. Cả ba đều đúng và đáng ghi lại vì chúng
thuộc loại lỗi mà **tự đọc code của mình rất khó thấy**:

- **Điểm 1 — `exploits/requirements.txt` khai báo thừa `Flask`.** Kiểm chứng
  bằng `grep -hE '^(import|from) ' exploits/*.py | sort -u`: chỉ có `argparse`,
  `ipaddress`, `re`, `sys`, `urllib.parse`, `concurrent.futures`, `requests`.
  Không có `Flask` → đã xoá, kèm comment giải thích Flask chỉ cần cho
  `web-dmz/` và `internal-service/`.
  *Bài học:* requirements phải suy ra từ **import thật**, không copy từ service
  khác.

- **Điểm 2 — file có line ending CRLF.** Kiểm bằng `file`: 11 file bị CRLF
  (`.gitignore`, `flag1.txt`, `exploits/requirements.txt` và toàn bộ `docs/`).
  Tưởng chỉ là chuyện thẩm mỹ, nhưng `file` cho thấy
  **`docs/report/build_pdf.sh` cũng bị CRLF** — đây là **lỗi thật**: trên
  Linux/WSL, bash sẽ báo `\r: command not found` và script chết ngay dòng đầu.
  Đã chuẩn hoá toàn bộ về LF và thêm `.gitattributes` (`* text=auto eol=lf`)
  để Git tự giữ LF bất kể ai clone trên hệ điều hành nào.
  *Bài học:* thứ trông như "vấn đề thẩm mỹ" có thể là lỗi chức năng trên nền
  tảng khác. Phải thử trên môi trường đích, không chỉ trên máy mình.

- **Điểm 3 — `web-dmz-patched` có `depends_on: web-dmz: service_healthy` thừa.**
  Hai service độc lập nhau (chỉ dùng chung build context), nên bắt service vá
  chờ service lỗ hổng khỏe mạnh là vô nghĩa và chỉ làm `up` chậm hơn. Đã bỏ.
  **Đồng thời phát hiện một chỗ sai trong logbook của chính mình:** ở Buổi 2 tôi
  đã ghi "khắc phục `Connection refused` bằng `depends_on`" — thực ra
  `depends_on` chỉ điều khiển **thứ tự container**, không giúp gì cho việc
  **script trên host** chạy đúng lúc. Cách đúng là `docker compose up -d --wait`
  (chờ tất cả healthy) → đã sửa lại logbook.
  *Bài học:* đừng ghi "đã khắc phục bằng X" nếu chưa kiểm tra X có thật sự tác
  động đúng chỗ. Một giải thích sai trong logbook còn nguy hiểm hơn không có
  giải thích.

- **Học được (tổng):** cả ba điểm đều **không ảnh hưởng kết quả khai thác** —
  nghĩa là bộ test `test_patch.py` không thể phát hiện chúng. Đây là giới hạn
  của kiểm thử tự động: nó kiểm **hành vi**, không kiểm **tính nhất quán của
  mã nguồn và tài liệu**. Phải có review chéo hoặc checklist thủ công.

---

## 3. Bảng tổng hợp lỗi và bài học

Bảng này dùng trực tiếp cho mục 5.7 và 9.3 của báo cáo.

| # | Lỗi | Loại | Bài học |
|---|---|---|---|
| 1 | Script chạy trước khi service sẵn sàng | Hạ tầng | `healthcheck` + `docker compose up -d --wait` |
| 2 | Cảnh báo `version` obsolete | Hạ tầng | Đọc cảnh báo của tool, đừng bỏ qua |
| 3 | Payload IPv6 không chạy | Kỹ thuật | Kiểm chứng giả thuyết; `0.0.0.0` là IPv4-only |
| 4 | Quét tuần tự quá chậm | Hiệu năng | Đo trước, tối ưu sau |
| 5 | Đa luồng nhưng không dừng sớm | Hiệu năng | Đọc kỹ output tiến độ |
| 6 | Comment khẳng định sai về `file://` | **Phương pháp** | Không viết khẳng định chưa kiểm chứng |
| 7 | Bộ test luôn exit 0 | **Phương pháp** | Exit code phải phản ánh kết quả |
| 8 | Bộ test không có ca phủ định | **Phương pháp** | Cần false-positive test + negative control |
| 9 | `::ffff:127.0.0.1` lọt `is_loopback` | Kỹ thuật | Hiểu rõ thư viện trước khi tin nó "đủ" |

Lỗi 6, 7, 8 là ba lỗi **về phương pháp** — đáng giá nhất vì chúng có thể khiến
báo cáo đưa ra kết luận sai dù mọi thứ "chạy được".
