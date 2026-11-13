"""
web-dmz/app_patched.py
========================
Phiên bản đã vá lỗi SSRF của app.py — dùng để demo phần "Defense / Patching"
trong báo cáo. So sánh song song với app.py để chỉ rõ từng điểm khác biệt.

Chiến lược vá lỗi áp dụng (đúng best practice chống SSRF):
  1. ALLOWLIST thay vì BLACKLIST cho scheme (chỉ cho http/https) -> loại luôn
     file://, gopher://, dict://... và URL có credential nhúng (user:pass@host).
  2. Resolve DNS TRƯỚC khi request, kiểm tra TOÀN BỘ IP trả về (IPv4 + IPv6)
     và chặn nếu bất kỳ IP nào nằm trong dải private/loopback/link-local.
  3. Tắt redirect tự động (allow_redirects=False) -> tránh bị redirect sau khi
     đã pass kiểm tra tới một IP nội bộ.
  4. Giới hạn số byte thực sự đọc từ socket (stream=True) -> chống DoS bằng
     response cực lớn.
  5. Ghi log mọi lần chặn -> tạo "dấu hiệu nhận biết" phục vụ phát hiện/demo.
  6. Route /admin/flag1 giữ nguyên để minh hoạ: sau khi vá /fetch, SSRF không
     còn khai thác được dù route admin vẫn "tin theo IP nguồn".

HẠN CHẾ CÒN LẠI (dùng cho phần phản biện của báo cáo — xem `validate_url`):
  Bản vá vẫn có cửa sổ TOCTOU giữa lúc validate và lúc requests.get() resolve
  lại DNS, nên về lý thuyết vẫn có thể bị DNS rebinding. Xem docstring của
  `validate_url()` để biết hướng khắc phục triệt để.
"""

import ipaddress
import socket
from pathlib import Path
from urllib.parse import urlparse

from flask import Flask, request, render_template, jsonify
import requests

app = Flask(__name__)

FLAG1 = Path(__file__).with_name("flag1.txt").read_text(encoding="utf-8").strip()

ALLOWED_SCHEMES = {"http", "https"}

# Giới hạn số byte tối đa thực sự được ĐỌC từ socket. Chỉ cắt chuỗi sau khi
# requests đã tải xong toàn bộ body (cách của bản chưa vá) không chống được
# DoS: server đích có thể trả về hàng trăm MB và làm tràn RAM của web-dmz.
MAX_PREVIEW_BYTES = 2000


def resolve_all_ips(hostname: str):
    """Resolve toàn bộ địa chỉ IP (IPv4 + IPv6) mà hostname trỏ tới."""
    infos = socket.getaddrinfo(hostname, None)
    return {info[4][0] for info in infos}


def is_safe_ip(ip_str: str) -> bool:
    ip = ipaddress.ip_address(ip_str)
    return not (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def validate_url(url: str):
    """Trả về (ok: bool, reason: str).

    LƯU Ý (điểm cần phản biện trong báo cáo): hàm này resolve DNS rồi kiểm tra,
    nhưng `requests.get()` ở dưới sẽ resolve DNS LẦN NỮA. Giữa 2 lần resolve có
    một cửa sổ TOCTOU -> về lý thuyết vẫn có thể bị DNS rebinding (TTL=0, lần
    1 trả IP public, lần 2 trả IP nội bộ). Muốn triệt để thì phải "pin" IP sau
    khi validate (connect thẳng tới IP đã pin và giữ nguyên header Host), hoặc
    chặn ở tầng network bằng egress policy. Đây là hạn chế đã biết của bản vá.
    """
    parsed = urlparse(url)

    if parsed.scheme not in ALLOWED_SCHEMES:
        return False, f"Scheme '{parsed.scheme}' không được phép"

    hostname = parsed.hostname
    if not hostname:
        return False, "Không xác định được hostname"

    # Chặn URL có credential nhúng (http://user:pass@host/) để tránh việc
    # thông tin đăng nhập bị ghi vào log / bị chuyển tiếp sang host khác.
    if parsed.username or parsed.password:
        return False, "URL chứa thông tin đăng nhập nhúng (user:pass@host)"

    try:
        ips = resolve_all_ips(hostname)
    except socket.gaierror:
        return False, "Không resolve được DNS cho hostname"

    # Mọi IP mà hostname có thể trỏ tới đều phải an toàn -> chặn DNS rebinding
    # và chặn trường hợp domain có nhiều bản ghi A/AAAA khác nhau.
    for ip in ips:
        if not is_safe_ip(ip):
            return False, f"IP đích '{ip}' nằm trong dải bị chặn (private/loopback/link-local)"

    return True, "OK"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/fetch", methods=["POST", "GET"])
def fetch_url():
    target_url = request.values.get("url", "")

    if not target_url:
        return jsonify({"error": "Thiếu tham số 'url'"}), 400

    ok, reason = validate_url(target_url)
    if not ok:
        # Log lại mọi lần bị chặn -> đây là "dấu hiệu nhận biết" (detection
        # signal) dùng cho phần phân tích phòng thủ của báo cáo: một IP nguồn
        # liên tục gửi URL loopback/private là dấu hiệu đang bị dò SSRF.
        app.logger.warning(
            "SSRF bị chặn | ip=%s | url=%r | lý do=%s",
            request.remote_addr,
            target_url,
            reason,
        )
        return jsonify({"error": f"URL bị từ chối: {reason}"}), 403

    try:
        # allow_redirects=False: nếu server đích trả 3xx, ta KHÔNG tự follow,
        # tránh trường hợp redirect sau kiểm tra trỏ về IP nội bộ.
        # stream=True: chỉ đọc tối đa MAX_PREVIEW_BYTES từ socket thay vì tải
        # toàn bộ body vào RAM (chống DoS bằng response cực lớn).
        resp = requests.get(target_url, timeout=3, allow_redirects=False, stream=True)
        with resp:
            if resp.is_redirect:
                return jsonify({"error": "URL đích trả về redirect - bị từ chối để an toàn"}), 403

            raw = resp.raw.read(MAX_PREVIEW_BYTES + 1, decode_content=True) or b""
            encoding = resp.encoding or "utf-8"
            content = raw[:MAX_PREVIEW_BYTES].decode(encoding, errors="replace")

        return jsonify(
            {
                "status_code": resp.status_code,
                "content": content,
                "truncated": len(raw) > MAX_PREVIEW_BYTES,
            }
        )
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Không thể kết nối tới URL: {str(e)}"}), 502


@app.route("/admin/flag1")
def admin_flag1():
    if request.remote_addr not in ("127.0.0.1", "::1"):
        return jsonify({"error": "Forbidden - chỉ truy cập được từ localhost"}), 403
    return jsonify({"flag": FLAG1})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
