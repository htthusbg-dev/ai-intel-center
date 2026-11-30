"""Sổ bằng chứng — KBC: nghiên cứu doanh nghiệp (Ca 3) + phân tích tài chính (Ca 5). 30/11/2026."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aiic.build import Builder  # noqa: E402
from aiic.finance import compute  # noqa: E402
from aiic.ledger import update_claim  # noqa: E402
from aiic.sanctions import load as sl_load, screen as sl_screen  # noqa: E402

b = Builder(HERE)
KBC = "KBC — Tổng Công ty Phát triển Đô thị Kinh Bắc"
ACBS_TXT = HERE / "evidence/docs/KBC_Cap-nhat_9.3.2026.txt"
ACBS_URL = "https://acbs.com.vn/acbsmedia/2026/03/KBC_Cap-nhat_9.3.2026.pdf"
ACBS = "ACBS — Cập nhật KBC (09/03/2026), báo cáo phân tích"

b.add_page("K01", "https://doanhnhan.baophapluat.vn/kinh-bac-kbc-lai-rong-nam-2025-lap-dinh-lich-su-tong-tai-san-tiem-can-moc-70-000-ty-dong.html",
           "Doanh Nhân — Kinh Bắc: lãi ròng 2025 lập đỉnh lịch sử, tổng tài sản tiệm cận 70.000 tỷ đồng", "K01-dn-lairong2025")
b.add_page("K02", "https://doanhnhan.baophapluat.vn/do-thi-kinh-bac-kbc-lai-rong-2025-but-pha-421-thau-tom-thanh-cong-du-an-dat-vang-lang-ha.html",
           "Doanh Nhân — KBC lãi ròng 2025 bứt phá 421%, thâu tóm dự án Láng Hạ", "K02-dn-langha")
b.add_page("K03", "https://vnexpress.net/kinh-bac-6-nam-lien-khong-dat-ke-hoach-5012284.html",
           "VnExpress — Kinh Bắc 6 năm liền không đạt kế hoạch", "K03-vnexpress-6nam")
b.add_page("K05", "https://cafef.vn/kbc.html", "CafeF — trang tin doanh nghiệp KBC", "K05-cafef-kbc")


def acbs(entity, statement, quote, **kw):
    return b.doc(ACBS_TXT, ACBS_URL, ACBS, entity, statement, quote, tier="B", **kw)


# ================= Ca 3: Doanh nghiệp =================
d1 = b.page("K03", KBC, "Ông Đặng Thành Tâm là Chủ tịch HĐQT Kinh Bắc",
            "Kinh Bắc, công ty do ông Đặng Thành Tâm làm Chủ tịch HĐQT", period="2026", confidence="high", topic="co.leaders")
d2 = b.page("K05", KBC, "CafeF: ông Đặng Thành Tâm là Chủ tịch KBC",
            "Chủ tịch KBC Đặng Thành Tâm", period="2026", confidence="high", status="VERIFIED", corr=d1, topic="co.leaders")
d3 = acbs(KBC, "Tổng diện tích đất công nghiệp của KBC hơn 6.400 ha; đất thương phẩm còn lại 2.845 ha (cuối năm 2025)",
          "tổng diện tích đất công nghiệp của KBC tăng lên hơn 6.400 ha", value="6400", unit="ha", period="Cuối 2025",
          confidence="medium", topic="co.business")
d4 = acbs(KBC, "Năm 2025 KBC bàn giao gần 123 ha đất KCN, chủ yếu 94 ha tại 3 cụm công nghiệp Hưng Yên và 26 ha tại KCN Nam Sơn Hạp Lĩnh",
          "tổng cộng gần 123 ha trong năm 2025, trong đó chủ yếu bao gồm 94 ha tại 3 cụm", value="123", unit="ha", period="2025",
          confidence="medium", topic="co.business")
d5 = b.page("K05", KBC, "CTCP Đầu tư hạ tầng Kinh Bắc Quảng Trị trở thành công ty con do KBC sở hữu gián tiếp 97,87%",
            "Công ty cổ phần Đầu tư hạ tầng Kinh Bắc Quảng Trị trở thành công ty con do KBC sở hữu gián tiếp 97,87%.",
            value="97.87", unit="%", period="Theo công bố (ngày chưa rõ)", confidence="medium", topic="co.shareholders")
d6 = acbs(KBC, "Công ty con Sài Gòn – Bắc Giang (KBC sở hữu 96,5%) được Gia Lai phê duyệt làm chủ đầu tư 2 dự án điện gió Vân Canh 1 và 2, tổng mức đầu tư 14.676 tỷ đồng, 340 MW",
          "được UBND tỉnh Gia Lai phê", value="14676", unit="tỷ đồng", period="2025–2026", confidence="medium", topic="co.business")
d7 = b.page("K01", KBC, "Doanh Nhân: UBND Gia Lai phê duyệt chủ trương cho công ty con KBC làm điện gió Vân Canh 1 và 2, tổng vốn gần 14.700 tỷ đồng",
            "UBND tỉnh Gia Lai đã phê duyệt chủ trương cho công ty con của KBC thực hiện dự án Nhà máy điện gió Vân Canh 1 và Vân Canh 2 với tổng vốn gần 14.700 tỷ đồng",
            value="14700", unit="tỷ đồng", period="2026", confidence="high", status="VERIFIED", corr=d6, topic="co.business")
d8 = b.page("K02", KBC, "KBC mua 3H Việt Nam và Logistics A&E, hai công ty sở hữu 99% CTCP Đầu tư Láng Hạ (dự án 1A, 1C, 1D Láng Hạ); tài sản thuần nhóm mua lại khoảng 2.535 tỷ đồng",
            "Hai đơn vị này đang sở hữu tổng cộng 99% vốn tại Công ty Cổ phần Đầu tư Láng Hạ.", period="2025", confidence="medium",
            topic="co.business")

# Sàng lọc trừng phạt (dùng bộ danh sách gốc đã tải ở Giai đoạn 3)
sl_meta = json.loads((ROOT / "knowledge/sanctions/meta.json").read_text(encoding="utf-8"))
RECS = sl_load(ROOT / "knowledge/sanctions")
names = ["Kinh Bac City Development", "Kinh Bac City", "Dang Thanh Tam"]
controls = {"UN": "Al-Qaida", "EU": "Bank Melli Iran", "UK": "Bank Melli Iran"}
scr, sl_claims = {}, []
for lst in ("UN", "EU", "UK"):
    recs = [r for r in RECS if r["list"] == lst]
    res = {n: sl_screen(n, recs) for n in names + [controls[lst]]}
    scr[lst] = {k: [{x: h[x] for x in ("id", "name", "programme", "score", "why")} for h in v] for k, v in res.items()}
    if not res[controls[lst]]:
        raise SystemExit(f"Đối chứng dương thất bại: {lst}")
    m = sl_meta[lst]
    sl_claims.append(b._base(entity=KBC, statement=f"Sàng lọc {m['title']} (ngày tạo {m['generated'][:10]}): "
                             + "; ".join(f"{n}: {len(res[n])} kết quả" for n in names)
                             + f". Đối chứng dương '{controls[lst]}': {len(res[controls[lst]])} kết quả",
                             value=str(sum(len(res[n]) for n in names)), unit="kết quả", period=f"Danh sách ngày {m['generated'][:10]}",
                             source_url=m["url"], source_title=m["title"], source_tier="A", language="en",
                             accessed_at=m["accessed_at"], evidence_path="evidence/sanctions.json", collected_via="document",
                             status="VERIFIED", confidence="high", topic="dd.sanctions"))
(HERE / "evidence/sanctions.json").write_text(json.dumps(scr, ensure_ascii=False, indent=1), encoding="utf-8")

# ================= Ca 5: Tài chính =================
f1 = acbs(KBC, "Doanh thu thuần 2025 đạt 6.687 tỷ đồng (+140,9%); 2024: 2.776 tỷ đồng; 2023: 5.618 tỷ đồng",
          "Doanh thu thuần 5.618 2.776 6.687 10.530 11.186", value="6687", unit="tỷ đồng", period="FY2025 (chưa kiểm toán theo ACBS)",
          confidence="high", topic="co.revenue")
f2 = b.page("K02", KBC, "Doanh Nhân dẫn BCTC kiểm toán 2025: doanh thu thuần 6.687 tỷ đồng, tăng 140%",
            "doanh thu thuần đạt 6.687 tỷ đồng, tăng 140% so với năm trước", value="6687", unit="tỷ đồng", period="FY2025 (kiểm toán)",
            confidence="high", status="VERIFIED", corr=f1, topic="co.revenue")
f3 = acbs(KBC, "LNST 2025 (ACBS, số chưa kiểm toán): 2.307 tỷ đồng; LNST của cổ đông công ty mẹ 2.227 tỷ đồng (2024: 423 tỷ đồng)",
          "LNST của cổ đông công ty mẹ 2.245 423 2.227 2.912 2.904", value="2227", unit="tỷ đồng", period="FY2025U",
          confidence="medium", topic="co.profit")
f4 = b.page("K02", KBC, "Doanh Nhân dẫn BCTC kiểm toán 2025: lợi nhuận sau thuế 2.208 tỷ đồng, tăng 421%",
            "Lợi nhuận sau thuế đạt 2.208 tỷ đồng, tương ứng mức tăng trưởng ấn tượng 421%", value="2208", unit="tỷ đồng",
            period="FY2025 (kiểm toán)", confidence="medium", topic="co.profit")
f5 = b.page("K01", KBC, "Doanh Nhân (bài khác): lãi ròng 2025 gần 2.147 tỷ đồng (gấp 5,6 lần)",
            "lãi ròng gần 2.147 tỷ đồng (gấp 5,6 lần năm trước)", value="2147", unit="tỷ đồng", period="FY2025 (nguồn số liệu chưa rõ)",
            confidence="low", topic="co.profit")
update_claim(b.lg, f3, notes=f"MÂU THUẪN với {f4} (2.208 tỷ, bài dẫn BCTC kiểm toán) và {f5} (2.147 tỷ). ACBS ghi '2025U' = chưa kiểm toán.")
update_claim(b.lg, f4, notes=f"MÂU THUẪN với {f3} và {f5}. Chưa rõ là LNST hợp nhất hay của cổ đông công ty mẹ.")
update_claim(b.lg, f5, notes=f"MÂU THUẪN với {f3} và {f4}. Có thể là số trước kiểm toán.")
f6 = acbs(KBC, "Tổng tài sản cuối 2025: 69.751 tỷ đồng (2024: 44.730 tỷ đồng)", "Tổng tài sản 33.434 44.730 69.751 74.352 80.127",
          value="69751", unit="tỷ đồng", period="31/12/2025", confidence="high", topic="co.assets")
f7 = b.page("K03", KBC, "VnExpress: tổng tài sản tăng hơn 25.000 tỷ, lên gần 70.000 tỷ đồng; nợ phải trả 43.000 tỷ đồng (tăng 19.000 tỷ)",
            "Tổng tài sản tăng hơn 25.000 tỷ đồng, lên gần 70.000 tỷ đồng.", value="70000", unit="tỷ đồng", period="31/12/2025",
            confidence="high", status="VERIFIED", corr=f6, topic="co.assets")
f8 = b.page("K03", KBC, "Nợ phải trả 43.000 tỷ đồng, trong đó 15.000 tỷ đồng nợ ngắn hạn",
            "Công ty hiện nợ 43.000 tỷ đồng, tăng 19.000 tỷ đồng so với thời điểm đầu năm. Trong số đó có 15.000 tỷ đồng nợ ngắn hạn",
            value="43000", unit="tỷ đồng", period="31/12/2025", confidence="medium")
f9 = acbs(KBC, "Tổng dư nợ vay tăng hơn 18.500 tỷ lên 28.638 tỷ đồng; nợ ròng/VCSH tăng từ 8,2% lên 68,6%; nợ ròng/EBITDA từ 1,9 lên 7,0 lần",
          "vay tăng hơn 18.500 tỷ đồng lên 28.638 tỷ đồng. Do đó, tỷ lệ Nợ ròng/Vốn chủ sở hữu", value="28638", unit="tỷ đồng",
          period="31/12/2025", confidence="medium")
f10 = acbs(KBC, "Vốn chủ sở hữu cuối 2025: 26.745 tỷ đồng (2024: 20.645 tỷ đồng)", "Vốn CSH 20.221 20.645 26.745 29.552 32.352",
           value="26745", unit="tỷ đồng", period="31/12/2025", confidence="medium")
f11 = acbs(KBC, "Dòng tiền tự do 2025: âm 20.810 tỷ đồng; nợ ròng cuối năm 18.335 tỷ đồng; phát hành cổ phiếu 4.164 tỷ đồng",
           "Dòng tiền tự do 2.560 -736 -20.810 -1.794 -2.975", value="-20810", unit="tỷ đồng", period="FY2025U", confidence="medium")
f12 = acbs(KBC, "Chi phí lãi vay ròng 2025: 1.424 tỷ đồng (2024: 143 tỷ đồng)", "Chi phí lãi vay ròng 364 143 1424 2461 2665",
           value="1424", unit="tỷ đồng", period="FY2025U", confidence="medium")
f13 = acbs(KBC, "LNST 2025 hoàn thành 70% kế hoạch lợi nhuận (kế hoạch 3.200 tỷ đồng)", "Lợi nhuận sau thuế 26 664 2478% 423 2.227 426% 3.200 70%",
           value="70", unit="% kế hoạch", period="FY2025", confidence="medium")
f14 = b.page("K03", KBC, "VnExpress: Kinh Bắc 6 năm liền không đạt kế hoạch lợi nhuận",
             "Kinh Bắc 6 năm liền không đạt kế hoạch", value="6", unit="năm", period="2020–2025", confidence="high")
f15 = acbs(KBC, "ROE 2025: 9,9% (2024: 2,1%); ROA 3,9%", "ROE 11,9% 2,1% 9,9% 10,7% 9,7%", value="9.9", unit="%", period="FY2025U",
           confidence="medium")
f16 = acbs(KBC, "Biên lợi nhuận gộp mảng KCN giảm xuống 58% từ 68% năm 2024, do biên của 3 CCN Hưng Yên thấp (ước khoảng 55%)",
           "gộp (BLNG) mảng này giảm xuống 58% so với 68% năm 2024", value="58", unit="%", period="FY2025", confidence="medium")
f17 = b.page("K02", KBC, "Thu nhập khác 2025 khoảng 333 tỷ đồng, chủ yếu từ lãi mua rẻ hai công ty con (3H Việt Nam, Logistics A&E)",
             "Phần lớn khoản thu này được ghi nhận từ thương vụ mua rẻ hai công ty con", period="FY2025", confidence="medium")

fin = {r["ratio"]: r for r in compute({"periods": {"FY2024": {"revenue": [2776, f1], "net_income": [423, f3], "equity": [20645, f10]},
                                                   "FY2025": {"revenue": [6687, f1], "net_income": [2227, f3], "equity": [26745, f10],
                                                              "total_assets": [69751, f6]}}})}
a1 = b.analysis(KBC, "Ba con số lợi nhuận 2025 (2.147 / 2.208 / 2.227 tỷ đồng) khác nhau do khác thời điểm (trước/sau kiểm toán) và phạm vi (hợp nhất hay cổ đông công ty mẹ); cần bản BCTC kiểm toán gốc để chốt — báo cáo dùng 2.208 tỷ (theo bài dẫn BCTC kiểm toán) làm con số tham chiếu nhưng giữ ⚠️",
                f"{f3};{f4};{f5}", conf="medium")
a2 = b.analysis(KBC, f"Tăng trưởng doanh thu 2025 khoảng {fin['revenue_growth']['value']:.0%}".replace(".", ",") + f"; biên lợi nhuận ròng (theo LNST cổ đông mẹ, ACBS) khoảng {[r for r in compute({'periods': {'FY2025': {'revenue': [6687, f1], 'net_income': [2227, f3]}}}) if r['ratio']=='net_margin'][0]['value']:.1%}".replace(".", ",")
                + " — lợi nhuận phụ thuộc vào tiến độ bàn giao đất KCN, dao động mạnh giữa các năm (2024 chỉ 423 tỷ)",
                f"{f1};{f3}", conf="high")
a3 = b.analysis(KBC, "🚩 Đòn bẩy tăng nhanh: dư nợ vay lên 28.638 tỷ đồng, nợ ròng/VCSH 68,6%, nợ ròng/EBITDA 7,0 lần; chi phí lãi vay ròng tăng gấp khoảng 10 lần lên 1.424 tỷ đồng",
                f"{f9};{f12};{f10}", conf="high")
a4 = b.analysis(KBC, "🚩 Dòng tiền tự do 2025 âm khoảng 20.800 tỷ đồng, được tài trợ bằng vay và phát hành cổ phiếu — mở rộng quỹ đất và dự án (Láng Hạ, Tràng Cát, điện gió) tạo rủi ro thanh khoản nếu bàn giao đất chậm",
                f"{f11};{f9};{d8};{d6}", conf="medium")
a5 = b.analysis(KBC, "🚩 Năm thứ 6 liên tiếp không đạt kế hoạch lợi nhuận (2025 đạt khoảng 70%) — kế hoạch của KBC nên được chiết khấu khi đánh giá",
                f"{f13};{f14}", conf="high")
a6 = b.analysis(KBC, "Chất lượng lợi nhuận: khoảng 333 tỷ đồng thu nhập khác từ lãi mua rẻ công ty con là khoản không lặp lại; biên gộp mảng KCN giảm từ 68% xuống 58%",
                f"{f17};{f16}", conf="medium")
a7 = b.analysis(KBC, "Không tìm thấy KBC, 'Kinh Bac City' hay ông Đặng Thành Tâm trên danh sách trừng phạt UN, EU, UK (có đối chứng dương); OFAC chưa tra trong nhiệm vụ này",
                ";".join(sl_claims), conf="high")
b.finish()
for cid, tp in {f6: "co.assets", f10: "co.assets"}.items():
    update_claim(b.lg, cid, topic=tp)
