"""Tạo 10 danh thiếp mẫu (người và công ty HƯ CẤU) + đáp án chuẩn để kiểm thử P3-03.

Chạy: .venv/bin/python tests/fixtures/cards/make_cards.py
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
LATIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
CJK = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"

CARDS = [
    {"name": "Nguyễn Minh Khang", "title": "Giám đốc Phát triển Dự án", "company": "Công ty Cổ phần Đầu tư Sao Mai Xanh",
     "phone": "+84912345601", "email": "khang.nm@saomaixanh-demo.vn", "web": "www.saomaixanh-demo.vn", "tax": "0109990001"},
    {"name": "Trần Thu Hà", "title": "Trưởng phòng Xúc tiến Đầu tư", "company": "Tập đoàn Phương Nam Demo",
     "phone": "0903456702", "email": "ha.tt@phuongnam-demo.com.vn", "web": "www.phuongnam-demo.com.vn", "tax": "0319990002"},
    {"name": "王志强", "title": "总经理", "company": "华晨精密制造有限公司",
     "phone": "+8613812345603", "email": "wangzq@huachen-demo.cn", "web": "www.huachen-demo.cn", "tax": None},
    {"name": "李雅婷", "title": "董事长", "company": "新海智能科技集团",
     "phone": "+8613912345604", "email": "liyt@xinhai-demo.com", "web": "www.xinhai-demo.com", "tax": None},
    {"name": "陳家豪", "title": "總經理", "company": "台灣鼎新電子有限公司",
     "phone": "+886912345605", "email": "chen@dingxin-demo.com.tw", "web": "www.dingxin-demo.com.tw", "tax": None},
    {"name": "David Lee", "title": "Investment Director", "company": "Harborview Capital Partners Ltd.",
     "phone": "+85291234506", "email": "david.lee@harborview-demo.hk", "web": "www.harborview-demo.hk", "tax": None},
    {"name": "Sarah Collins", "title": "Head of Asia Expansion", "company": "Northbridge Industrial Corporation",
     "phone": "+6591234507", "email": "s.collins@northbridge-demo.com", "web": "www.northbridge-demo.com", "tax": None},
    {"name": "Phạm Quốc Bảo", "title": "Phó Tổng Giám đốc", "company": "Công ty TNHH Khu công nghiệp Bình Minh Demo",
     "phone": "0987654308", "email": "bao.pq@binhminh-demo.vn", "web": "www.binhminh-demo.vn", "tax": "2309990008"},
    {"name": "张丽", "title": "海外投资部经理", "company": "远航汽车零部件股份有限公司",
     "phone": "+8615012345609", "email": "zhangli@yuanhang-demo.cn", "web": "www.yuanhang-demo.cn", "tax": None},
    {"name": "Lê Hoàng Nam", "title": "Chủ tịch Hội đồng Quản trị", "company": "Công ty Cổ phần Logistics Cửu Long Demo",
     "phone": "0281234510", "email": "nam.lh@cuulong-demo.vn", "web": "www.cuulong-demo.vn", "tax": "0319990010"},
]


def font(text, size):
    return ImageFont.truetype(CJK if any("一" <= ch <= "鿿" for ch in text) else LATIN, size)


def render(i, c):
    img = Image.new("RGB", (1050, 600), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1049, 599], outline=(40, 70, 120), width=6)
    d.rectangle([0, 0, 1049, 90], fill=(40, 70, 120))
    d.text((40, 22), c["company"], font=font(c["company"], 38), fill="white")
    d.text((40, 140), c["name"], font=font(c["name"], 56), fill=(20, 20, 20))
    d.text((40, 220), c["title"], font=font(c["title"], 34), fill=(80, 80, 80))
    y = 320
    lines = [f"Tel: {c['phone']}", f"Email: {c['email']}", f"Web: {c['web']}"]
    if c["tax"]:
        lines.append(f"MST: {c['tax']}")
    for l in lines:
        d.text((40, y), l, font=font(l, 30), fill=(30, 30, 30))
        y += 55
    img.save(HERE / f"card{i:02d}.png")


if __name__ == "__main__":
    for i, c in enumerate(CARDS, 1):
        render(i, c)
    (HERE / "truth.json").write_text(json.dumps(CARDS, ensure_ascii=False, indent=1), encoding="utf-8")
    # Ghép 2 trang tổng hợp để đọc nhanh
    for page, rng in ((1, range(1, 6)), (2, range(6, 11))):
        sheet = Image.new("RGB", (1050, 600 * 5), "white")
        for k, i in enumerate(rng):
            sheet.paste(Image.open(HERE / f"card{i:02d}.png"), (0, 600 * k))
        sheet.resize((700, 2000)).save(HERE / f"sheet{page}.png")
    print("OK")
