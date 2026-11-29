"""SK-02 multilingual-query: biến thể tên VI/简体/繁體/EN và gợi ý truy vấn."""
from __future__ import annotations

import json
import re
import sys

import opencc

_S2T = opencc.OpenCC("s2t")
_T2S = opencc.OpenCC("t2s")
CJK = re.compile(r"[一-鿿]")

# Hậu tố pháp lý phổ biến → dạng rút gọn để tìm kiếm rộng hơn
SUFFIXES = ["股份有限公司", "有限责任公司", "有限公司", "集团", "集團", "Co., Ltd.", "Co.,Ltd", "Ltd.", "JSC",
            "Group", "Corporation", "Công ty Cổ phần", "Công ty TNHH", "Tập đoàn", "CTCP"]


def variants(name: str) -> dict:
    out = {"input": name}
    if CJK.search(name):
        out["zh_Hans"] = _T2S.convert(name)
        out["zh_Hant"] = _S2T.convert(out["zh_Hans"])
    core = name
    for s in SUFFIXES:
        core = core.replace(s, "").strip(" ,")
    out["core"] = core
    if CJK.search(core):
        out["core_Hans"], out["core_Hant"] = _T2S.convert(core), _S2T.convert(core)
    return out


def queries(name: str, topic: str = "") -> list[str]:
    v = variants(name)
    q = [f'"{name}" {topic}'.strip()]
    if "zh_Hans" in v:
        q += [f'"{v["core_Hans"]}" 公告', f'"{v["core_Hans"]}" 年度报告', f'"{v["core_Hant"]}" 公告 hkexnews',
              f'"{v["core_Hans"]}" 越南']
    else:
        q += [f'"{v["core"]}" official', f'"{v["core"]}" annual report', f'"{v["core"]}" giấy chứng nhận đầu tư']
    return q


if __name__ == "__main__":
    n = sys.argv[1]
    print(json.dumps({"variants": variants(n), "queries": queries(n, " ".join(sys.argv[2:]))},
                     ensure_ascii=False, indent=2))
