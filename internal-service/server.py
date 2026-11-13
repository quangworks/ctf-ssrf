"""
internal-service/server.py
============================
Mô phỏng một "Internal Admin / Cloud Metadata Service" — kiểu dịch vụ chỉ
tồn tại trong mạng nội bộ của cloud provider (tương tự AWS IMDS
169.254.169.254) và vì nằm trong mạng nội bộ nên THƯỜNG KHÔNG CÓ XÁC THỰC,
dẫn tới hậu quả nghiêm trọng khi bị SSRF pivoting reach tới.

Container này KHÔNG map port ra host (xem docker-compose.yml) -> chỉ có thể
bị truy cập từ container khác trong cùng 'internal-net', ví dụ từ web-dmz
bị khai thác SSRF.
"""

from flask import Flask, jsonify

app = Flask(__name__)

with open("flag2.txt") as f:
    FLAG2 = f.read().strip()


@app.route("/")
def banner():
    # Banner đặc trưng giúp exploit_ch2_scanner.py nhận diện đúng service
    # trong lúc quét dải IP nội bộ.
    return jsonify({"service": "internal-metadata-service", "version": "1.0"})


@app.route("/latest/meta-data/")
def meta_data_index():
    return jsonify(["iam/", "hostname", "instance-id"])


@app.route("/latest/meta-data/iam/security-credentials/")
def fake_credentials():
    # Dữ liệu giả lập minh hoạ mức độ nghiêm trọng nếu SSRF chạm tới được
    # metadata service thật trên cloud (lộ access key/secret key).
    return jsonify(
        {
            "AccessKeyId": "FAKE-DEMO-ACCESS-KEY",
            "SecretAccessKey": "FAKE-DEMO-SECRET-KEY",
            "Token": "FAKE-DEMO-SESSION-TOKEN",
        }
    )


@app.route("/admin/flag2")
def admin_flag2():
    # KHÔNG CÓ XÁC THỰC - vì service "tin tưởng" rằng chỉ máy trong mạng
    # nội bộ mới gọi tới được đây. Đây chính là giả định bị phá vỡ bởi
    # SSRF pivoting.
    return jsonify({"flag": FLAG2})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=False)
