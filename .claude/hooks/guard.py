#!/usr/bin/env python3
"""PreToolUse guard: chặn các lệnh có thể gửi dữ liệu ra ngoài, mua dịch vụ
hoặc thay đổi quyền truy cập, theo Hiến chương mục 5.

Exit code 2 = chặn lệnh, thông điệp stderr được trả về cho agent.
"""
import json
import re
import sys

BLOCK_PATTERNS = [
    # Gửi dữ liệu ra ngoài bằng curl/wget
    (r"\bcurl\b[^|;&]*\s(-d|--data\S*|-F|--form\S*|-T|--upload-file|-X\s*(POST|PUT|PATCH|DELETE))\b",
     "curl gửi dữ liệu ra ngoài (POST/PUT/upload)"),
    (r"\bwget\b[^|;&]*--(post|body|method)", "wget gửi dữ liệu ra ngoài"),
    # Python/Node requests POST viết inline
    (r"requests\.(post|put|patch)\(", "HTTP POST/PUT inline"),
    # Thay đổi quyền/visibility trên GitHub
    (r"\bgh\s+repo\s+(edit|delete)\b", "thay đổi/xóa repo GitHub"),
    (r"--visibility\s*[= ]\s*public", "đổi repo sang công khai"),
    (r"\bgh\s+api\b.*\b(collaborators|permissions|visibility)\b", "thay đổi quyền GitHub"),
    # Gửi email
    (r"\b(sendmail|mailx?|smtplib)\b", "gửi email"),
]


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0
    if payload.get("tool_name") != "Bash":
        return 0
    cmd = (payload.get("tool_input") or {}).get("command", "")
    for pattern, reason in BLOCK_PATTERNS:
        if re.search(pattern, cmd, re.IGNORECASE):
            print(
                f"[AIIC guard] Bị chặn: {reason}. Theo Hiến chương mục 5, "
                "hành động này cần chủ dự án đồng ý rõ ràng trước.",
                file=sys.stderr,
            )
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
