"""
web-dmz/app.py
================
Ứng dụng demo "URL Preview Service" — tính năng rất phổ biến trong thực tế
(fetch thumbnail, preview link, webhook validator...) và cũng là nguồn gốc
kinh điển của lỗ hổng SSRF (Server-Side Request Forgery).

CẢNH BÁO: File này CỐ TÌNH chứa lỗ hổng bảo mật, chỉ dùng trong môi trường
lab Docker cô lập phục vụ mục đích học tập / báo cáo CTF.
"""

from pathlib import Path

from flask import Flask, request, render_template, jsonify
import requests

app = Flask(__name__)

# Flag giả lập cho Challenge 1 - chỉ lộ ra qua route nội bộ /admin/flag1.
# Để trong file riêng (giống internal-service/flag2.txt) thay vì hardcode:
# (1) nhất quán giữa 2 challenge, (2) không lộ flag khi chỉ đọc source code.
FLAG1 = Path(__file__).with_name("flag1.txt").read_text(encoding="utf-8").strip()

# ---------------------------------------------------------------------------
# LỖ HỔNG #1: Blacklist dựa trên so khớp chuỗi (string matching) — dễ bị bypass
# bằng các cách biểu diễn IP loopback khác nhau (dạng rút gọn 127.1, octal,
# decimal, hex, zero-padding, hoặc domain được cấu hình trỏ về 127.0.0.1).
# ---------------------------------------------------------------------------
BLACKLIST_KEYWORDS = ["localhost", "127.0.0.1", "0.0.0.0"]


def is_blacklisted(url: str) -> bool:
    lowered = url.lower()
    return any(bad in lowered for bad in BLACKLIST_KEYWORDS)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/fetch", methods=["POST", "GET"])
def fetch_url():
    """Tính năng 'preview URL' — server tự thực hiện request thay cho user.
    Đây chính là nguồn gốc của SSRF: server trở thành proxy mù cho attacker."""
    target_url = request.values.get("url", "")

    if not target_url:
        return jsonify({"error": "Thiếu tham số 'url'"}), 400

    if is_blacklisted(target_url):
        return jsonify({"error": "URL bị chặn bởi blacklist nội bộ"}), 403

    try:
        # LỖ HỔNG #2: KHÔNG kiểm tra IP đích sau khi resolve (chỉ blacklist theo
        # chuỗi ở trên) và cho phép redirect tự do (allow_redirects=True mặc
        # định) -> server có thể bị điều hướng sang một URL khác sau khi đã đi
        # qua blacklist, kể cả URL trỏ vào mạng nội bộ.
        #
        # Ghi chú kỹ thuật (để báo cáo không bị bắt lỗi): thư viện `requests`
        # chỉ có adapter cho http/https/ftp, nên các scheme như file:// hoặc
        # gopher:// sẽ ném InvalidSchema chứ không đọc được file/thao tác được
        # Redis. Muốn demo đúng luận điểm "không giới hạn scheme" thì phải tự
        # viết socket client thay vì dùng requests.
        resp = requests.get(target_url, timeout=3)
        return jsonify(
            {
                "status_code": resp.status_code,
                "content": resp.text[:2000],  # giới hạn độ dài để tránh spam
            }
        )
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Không thể kết nối tới URL: {str(e)}"}), 502


# ---------------------------------------------------------------------------
# Route "admin" chỉ tin tưởng theo IP nguồn (Trust-by-source-IP) — đây là
# LỖ HỔNG #3 nằm ở thiết kế: route này nghĩ rằng chỉ có chính server mới có
# thể request tới 127.0.0.1 của chính nó, nhưng SSRF ở /fetch cho phép
# attacker ép server tự gọi chính route này giúp mình.
#
# "::1" được giữ trong whitelist cho đúng ngữ nghĩa IPv6, NHƯNG server bên dưới
# bind host="0.0.0.0" (AF_INET, IPv4-only) nên thực tế không có kết nối nào tới
# từ ::1. Vì vậy các payload dạng http://[::1]:5000/... sẽ bị "connection
# refused" chứ không khai thác được trong lab này — exploit_ch1_bypass.py đã
# loại các payload đó ra để không báo sai kết quả.
# ---------------------------------------------------------------------------
@app.route("/admin/flag1")
def admin_flag1():
    if request.remote_addr not in ("127.0.0.1", "::1"):
        return jsonify({"error": "Forbidden - chỉ truy cập được từ localhost"}), 403
    return jsonify({"flag": FLAG1})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
