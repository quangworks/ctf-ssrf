#!/usr/bin/env bash
# =============================================================================
# docs/report/build_pdf.sh
# Xuất báo cáo Markdown -> HTML (in ra PDF được) hoặc PDF trực tiếp.
#
# Cách dùng:
#   bash docs/report/build_pdf.sh            # build HTML (khuyên dùng)
#   bash docs/report/build_pdf.sh --check    # chỉ kiểm tra trước khi nộp
#   bash docs/report/build_pdf.sh --pdf      # thử xuất PDF trực tiếp (cần pandoc)
#
# Đầu ra:
#   docs/report/report.html   -> mở bằng Edge/Chrome, Ctrl+P, chọn A4,
#                                bật "Headers and footers" để có SỐ TRANG.
# =============================================================================
set -uo pipefail

cd "$(dirname "$0")" || exit 1

MD="MSSV_UETCN3124_CTF_Report.md"
CSS="report.css"
OUT_HTML="report.html"
OUT_PDF="MSSV_UETCN3124_CTF_Report.pdf"
MODE="${1:-}"

die() { printf '\n[LOI] %s\n' "$*" >&2; exit 1; }

[ -f "$MD" ]  || die "Khong tim thay $MD"
[ -f "$CSS" ] || die "Khong tim thay $CSS"

# -----------------------------------------------------------------------------
# 1. Pre-flight: kiểm tra placeholder và hình ảnh còn thiếu
# -----------------------------------------------------------------------------
check() {
  local fail=0

  printf '=== KIEM TRA TRUOC KHI NOP ===\n\n'

  printf -- '-- 1. Placeholder chua dien --\n'
  local ph
  for ph in '[Ho va ten]' '[Họ và tên]' '[MSSV]' '[Lớp]' '[dd/mm/yyyy]' '[tháng/năm]'; do
    if grep -qF -- "$ph" "$MD"; then
      printf '   [ ] CON SOT: %s\n' "$ph"
      fail=1
    fi
  done
  [ "$fail" -eq 0 ] && printf '   [x] Da dien het\n'

  printf -- '\n-- 2. Hinh anh duoc tham chieu --\n'
  local img missing=0
  while IFS= read -r img; do
    if [ -f "$img" ]; then
      printf '   [x] %s\n' "$img"
    else
      printf '   [ ] THIEU: %s\n' "$img"
      missing=1
    fi
  done < <(grep -oE '\]\(evidence/[^)]+\)' "$MD" | sed 's/^](//; s/)$//' | sort -u)
  [ "$missing" -eq 0 ] || printf '   -> Xem docs/report/evidence/README.md de biet can chup gi\n'

  printf -- '\n-- 3. Cau truc 12 muc (theo muc 6.3 cua de bai) --\n'
  local miss="" k
  for k in 1 2 3 4 5 6 7 8 9 10 11 12; do
    grep -qE "^# ${k}\. " "$MD" || miss="$miss $k"
  done
  if [ -z "$miss" ]; then
    printf '   [x] Du 12 muc (1..12)\n'
  else
    printf '   [ ] THIEU muc:%s\n' "$miss"
    fail=1
  fi

  printf -- '\n-- 4. Tai lieu tham khao --\n'
  local refs
  refs=$(grep -cE '^\[[0-9]+\] ' "$MD")
  if [ "$refs" -ge 8 ]; then
    printf '   [x] %s muc (>= 8)\n' "$refs"
  else
    printf '   [ ] Chi co %s muc (nen >= 8)\n' "$refs"
  fi

  printf -- '\n-- 5. Do dai phan noi dung chinh (gioi han 15 trang) --\n'
  awk '
    BEGIN { in_code = 0 }
    /^[[:space:]]*```/ {
      in_code = !in_code
      if (!done && sec != "") cnt[sec]++
      next
    }
    in_code {
      if (!done && sec != "") cnt[sec]++
      next
    }
    /^# 1[12]\. / { done = 1; next }
    /^# ([1-9]|10)\. / {
      sec = $2
      sub(/\.$/, "", sec)
      if (!(sec in cnt)) order[++n] = sec
      cnt[sec] = 0
      next
    }
    !done && sec != "" { cnt[sec]++ }
    END {
      total = 0
      for (i = 1; i <= n; i++) {
        s = order[i]
        printf "   Muc %-2s: %4d dong\n", s, cnt[s]
        total += cnt[s]
      }
      printf "   ------------------------------------\n"
      printf "   Tong muc 1-10: %d dong  ->  ~%d trang A4 (uoc tinh)\n", total, (total * 85 / 100) / 48
    }
  ' "$MD"
  printf '   (Muc 11 - Tai lieu tham khao va muc 12 - Phu luc KHONG tinh vao 15 trang)\n'

  printf '\n'
  if [ "$fail" -ne 0 ]; then
    printf '=> CHUA SAN SANG: con placeholder can dien.\n'
    return 1
  fi
  printf '=> San sang build. (Nho chup du hinh anh!) -> bash docs/report/build_pdf.sh\n'
  return 0
}

if [ "$MODE" = "--check" ]; then
  check
  exit $?
fi

# -----------------------------------------------------------------------------
# 2. Nếu có pandoc: thử xuất PDF trực tiếp
# -----------------------------------------------------------------------------
if [ "$MODE" = "--pdf" ]; then
  if command -v pandoc >/dev/null 2>&1; then
    echo "[*] Dung pandoc de xuat PDF..."
    for engine in weasyprint wkhtmltopdf xelatex; do
      command -v "$engine" >/dev/null 2>&1 || continue
      if pandoc "$MD" -o "$OUT_PDF" \
           --css="$CSS" --metadata title="Do an CTF - SSRF" \
           --pdf-engine="$engine" 2>/dev/null; then
        echo "[+] Da tao: docs/report/$OUT_PDF (engine=$engine)"
        exit 0
      fi
      echo "[!] Engine $engine that bai, thu engine khac..."
    done
    echo "[!] pandoc khong co pdf-engine phu hop (can weasyprint / wkhtmltopdf / xelatex)."
  else
    echo "[!] Khong tim thay pandoc."
  fi
  echo "[*] Chuyen sang build HTML roi in bang trinh duyet."
fi

# -----------------------------------------------------------------------------
# 3. Build HTML (marked qua npx) -> in ra PDF bằng Edge/Chrome
# -----------------------------------------------------------------------------
check >/dev/null 2>&1 || printf '[!] Con placeholder/hinh thieu - van build de xem thu.\n'

TMP_BODY="$(mktemp 2>/dev/null || echo .body.tmp.html)"
command -v npx >/dev/null 2>&1 || die "Khong co npx. Cai Node.js hoac dung Typora/VS Code de xuat PDF."

echo "[*] Render Markdown -> HTML bang marked..."
if ! npx --yes marked -i "$MD" -o "$TMP_BODY" 2>/dev/null; then
  die "marked that bai. Thu: npx --yes marked -i $MD -o body.html"
fi

{
  printf '<!DOCTYPE html>\n<html lang="vi">\n<head>\n<meta charset="utf-8">\n'
  printf '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
  printf '<title>Do an thuc hanh CTF - SSRF (UET.CN3124)</title>\n<style>\n'
  cat "$CSS"
  printf '\n</style>\n</head>\n<body>\n'
  cat "$TMP_BODY"
  printf '\n</body>\n</html>\n'
} > "$OUT_HTML"

rm -f "$TMP_BODY"

echo "[+] Da tao: docs/report/$OUT_HTML"
cat <<'HINT'

BUOC TIEP THEO - xuat PDF:
  1. Mo docs/report/report.html bang Microsoft Edge hoac Google Chrome.
  2. Ctrl+P (In).
  3. Destination: "Save as PDF" (Luu duoi dang PDF).
  4. Paper size: A4. Margins: Default.
  5. BAT "Headers and footers" (Dau trang va chan trang)  <-- de co SO TRANG.
  6. BAT "Background graphics" (Do hoa nen)               <-- de bang co mau.
  7. Luu thanh: MSSV_UETCN3124_CTF_Report.pdf
HINT
