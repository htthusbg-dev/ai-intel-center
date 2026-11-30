"""P3-03 Đọc danh thiếp: tách trường từ văn bản (do Claude đọc ảnh hoặc Tesseract OCR trả về).

Mọi thông tin trên danh thiếp là hạng C (tự khai) cho đến khi đối chiếu với nguồn hạng A.
"""
from __future__ import annotations

import re

COMPANY = re.compile(r"(công ty|tập đoàn|cong ty|tap doan|co\.,? ?ltd|\bltd\.?|limited|partners|holdings|company|corporation|corp\.|group|jsc|inc\.|"
                     r"有限公司|集团|集團|公司)", re.I)
TITLE = re.compile(r"(giám đốc|tổng giám đốc|chủ tịch|phó|trưởng phòng|trưởng ban|kế toán trưởng|"
                   r"director|manager|ceo|cfo|coo|president|chairman|head of|vice|"
                   r"总经理|總經理|董事长|董事長|经理|經理|总监|總監|主任|副总|副總|总裁|總裁)", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WEB = re.compile(r"(?:https?://)?(?:www\.)[\w-]+(?:\.[\w-]+)+|(?:https?://)[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"(?:\+\d{1,3}|0)[\s.\-()]*\d(?:[\s.\-()]*\d){6,12}")
TAX_VN = re.compile(r"(?:MST|MSDN|Mã số thuế|Tax\s*code)\s*[:：]?\s*(\d{10}(?:-\d{3})?)", re.I)
USCC = re.compile(r"\b([0-9A-HJ-NPQRTUWXY]{2}\d{6}[0-9A-HJ-NPQRTUWXY]{10})\b")
ADDR = re.compile(r"(địa chỉ|address|地址|số \d+|đường|phường|quận|huyện|tỉnh|thành phố|street|road|district|"
                  r"province|city|路|号|號|区|區|市|省)", re.I)
CJK = re.compile(r"[一-鿿]")


def parse(text: str) -> dict:
    lines = [l.strip(" |•·") for l in text.splitlines() if l.strip()]
    out = {"name": None, "titles": [], "companies": [], "emails": EMAIL.findall(text),
           "websites": [w for w in WEB.findall(text) if "@" not in w],
           "phones": [re.sub(r"[^\d+]", "", p) for l in text.splitlines() if not TAX_VN.search(l)
                      for p in PHONE.findall(l)],
           "tax_code_vn": TAX_VN.findall(text), "uscc_cn": USCC.findall(text), "addresses": [],
           "languages": sorted({"zh" if CJK.search(l) else "latin" for l in lines}), "source_tier": "C"}
    rest = []
    for l in lines:
        if EMAIL.search(l) or PHONE.search(l) and len(re.sub(r"\D", "", l)) >= 8 or WEB.search(l) or TAX_VN.search(l):
            continue
        if COMPANY.search(l):
            out["companies"].append(l)
        elif TITLE.search(l):
            out["titles"].append(l)
        elif ADDR.search(l) and (len(l) > 15 or CJK.search(l)):
            out["addresses"].append(l)
        else:
            rest.append(l)
    # Tên người: dòng ngắn còn lại (2–5 từ Latin hoặc 2–4 chữ Hán)
    for l in rest:
        if (CJK.search(l) and 2 <= len(l.replace(" ", "")) <= 4) or (not CJK.search(l) and 2 <= len(l.split()) <= 5
                                                                      and not re.search(r"\d", l)):
            out["name"] = l
            break
    domains = {e.split("@")[1].lower() for e in out["emails"]} | {re.sub(r"^(https?://)?(www\.)?", "", w).lower() for w in out["websites"]}
    out["domains"] = sorted(d for d in domains if d not in ("gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "qq.com", "163.com", "126.com"))
    out["research_queries"] = [c for c in out["companies"]] + out["tax_code_vn"] + out["uscc_cn"] + out["domains"]
    return out
