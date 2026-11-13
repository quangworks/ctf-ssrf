# Tài liệu tham khảo và hướng dẫn trích dẫn

> Đề bài (mục 8) yêu cầu: *"Mọi nguồn bên ngoài không phải kiến thức phổ thông
> hoặc học liệu nội bộ môn học đều phải được trích dẫn. Sinh viên nên dùng một
> chuẩn trích dẫn nhất quán như Vancouver hoặc IEEE."*
>
> Đồ án này dùng **IEEE**. Danh sách dưới đây **trùng khớp** với mục 11 của báo
> cáo — nếu thêm/bớt nguồn, phải sửa **cả hai** nơi.

---

## 1. Danh sách theo chuẩn IEEE

[1] OWASP Foundation, "Server-Side Request Forgery Prevention Cheat Sheet," *OWASP
    Cheat Sheet Series*. [Online]. Available:
    https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html

[2] OWASP Foundation, "A10:2021 – Server-Side Request Forgery (SSRF)," *OWASP Top
    10*, 2021. [Online]. Available:
    https://owasp.org/Top10/A10_2021-Server-Side_Request_Forgery_%28SSRF%29/

[3] MITRE, "CWE-918: Server-Side Request Forgery (SSRF)," *Common Weakness
    Enumeration*. [Online]. Available:
    https://cwe.mitre.org/data/definitions/918.html

[4] PortSwigger, "What is SSRF (Server-Side Request Forgery)?" *Web Security
    Academy*. [Online]. Available: https://portswigger.net/web-security/ssrf

[5] Capital One, "Capital One Announces Data Security Incident," press release,
    Jul. 29, 2019. [Online]. Available:
    https://www.capitalone.com/about/newsroom/capital-one-announces-data-security-incident/

[6] Amazon Web Services, "Use IMDSv2," *Amazon EC2 User Guide*. [Online].
    Available:
    https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html

[7] CTFtime team, "All about CTF (Capture The Flag)." [Online]. Available:
    https://ctftime.org/ctf-what/

[8] Docker Inc., "Networking in Compose," *Docker Docs*. [Online]. Available:
    https://docs.docker.com/compose/how-tos/networking/

[9] T. Berners-Lee, R. Fielding, and L. Masinter, "Uniform Resource Identifier
    (URI): Generic Syntax," IETF RFC 3986, Jan. 2005. [Online]. Available:
    https://www.rfc-editor.org/rfc/rfc3986

[10] Flask, "Logging," *Flask Documentation*. [Online]. Available:
     https://flask.palletsprojects.com/en/stable/logging/

[11] Python Software Foundation, "ipaddress — IPv4/IPv6 manipulation library,"
     *Python 3 Documentation*. [Online]. Available:
     https://docs.python.org/3/library/ipaddress.html

[12] Học liệu học phần UET.CN3124 — An toàn và an ninh mạng, Trường Đại học Công
     nghệ, Đại học Quốc gia Hà Nội.

> ⚠️ **Trước khi nộp, hãy mở lại từng URL** để xác nhận vẫn truy cập được. Tài
> liệu OWASP/AWS/Capital One đôi khi đổi đường dẫn; nếu link chết, ghi ngày truy
> cập thay thế hoặc dùng URL gốc của trang chủ.

---

## 2. Nguồn nào trích dẫn cho phần nào

| Nội dung trong báo cáo | Nguồn |
|---|---|
| Định nghĩa SSRF, CWE-918 | [3] |
| SSRF thuộc OWASP Top 10 A10:2021 | [2] |
| Best practice phòng thủ SSRF (allowlist, resolve, redirect) | [1] |
| Kỹ thuật khai thác & lab thực hành SSRF | [4] |
| Ví dụ thực tế Capital One 2019 | [5] |
| IMDS, tại sao metadata service không xác thực, biện pháp IMDSv2 | [6] |
| Khái niệm/mô hình CTF Jeopardy | [7] |
| `internal: true`, DNS nội bộ của Docker network | [8] |
| Cú pháp URI, vì sao một đích có thể có nhiều biểu diễn | [9] |
| Ghi log trong Flask (`app.logger.warning`) | [10] |
| `ipaddress.is_private` / `is_loopback` / `is_link_local` | [11] |
| Chuẩn đầu ra, cấu trúc báo cáo, rubric | [12] |

**Không cần trích dẫn:** kiến thức phổ thông (HTTP là gì, IPv4 là gì), nội dung
học liệu đã được giảng dạy, kết quả tự chạy thực nghiệm của bạn.

---

## 3. Cách trích dẫn trong văn bản

### IEEE (đang dùng)

- Đặt số trong ngoặc vuông, **trước** dấu chấm: `... như mô tả trong [3].`
- Trích nhiều nguồn: `[1], [2]` hoặc `[1]–[3]`.
- Khi nhắc tên tác giả: `OWASP [1] khuyến nghị ...`
- Số thứ tự đánh theo **thứ tự xuất hiện** trong văn bản (không phải theo alphabet).

### Vancouver (nếu giảng viên yêu cầu)

Cùng nguồn [3] viết theo Vancouver:

```
3. MITRE. CWE-918: Server-Side Request Forgery (SSRF). Common Weakness
   Enumeration. Available from: https://cwe.mitre.org/data/definitions/918.html
```

> Chọn **một** chuẩn và giữ nhất quán trong toàn bộ báo cáo. Trộn hai chuẩn bị
> trừ điểm hình thức (mục 7.2 của đề bài: *"Các lỗi nhỏ về hình thức trình bày,
> chính tả, chú thích hình, đánh số hình hoặc trích dẫn có thể bị trừ điểm"*).

---

## 4. Quy tắc liêm chính học thuật cần nhớ

Đề bài (mục 4.1 và 8) nêu rõ các hành vi **bị 0 điểm toàn bộ đồ án**:

- Sao chép nguyên văn writeup / báo cáo / mã nguồn của người khác mà không trích
  dẫn và không có phần tái hiện, diễn giải, phân tích của riêng mình.
- Nộp kết quả cuối cùng (flag) mà không mô tả quy trình, không có bằng chứng
  trung gian, không có phân tích học thuật.
- Trình bày kết quả **không phải do bản thân trực tiếp tái hiện hoặc kiểm chứng**.
- Thực hiện tấn công/quét/khai thác trên hệ thống **không được phép truy cập**.

### Áp dụng cho đồ án này

| Tình huống | Đúng | Sai |
|---|---|---|
| Đọc writeup SSRF trên mạng | Ghi vào logbook "tham khảo [4]", rồi **tự dựng lại lab** và **tự chạy** | Copy payload + kết quả của người khác vào báo cáo |
| Dùng code mẫu từ Stack Overflow | Trích dẫn + giải thích lại bằng lời của mình | Dán nguyên vào báo cáo như code tự viết |
| Chạy lab | Chỉ trên `localhost` do mình dựng | Chạy payload SSRF lên website bất kỳ |
| Báo cáo kết quả | Chụp screenshot từ lần chạy **của mình**, có timestamp | Dùng ảnh của người khác |

> Lưu ý riêng: giảng viên **có thể yêu cầu bạn trình diễn lại** một phần lời giải,
> chạy lại script, giải thích lệnh đã dùng hoặc trả lời vấn đáp ngắn để xác minh
> tính xác thực. Vì vậy hãy chắc chắn bạn hiểu **từng dòng** trong script của mình
> — đặc biệt là `exploit_ch2_scanner.py` (phần đa luồng) và `app_patched.py`
> (phần `validate_url`).
