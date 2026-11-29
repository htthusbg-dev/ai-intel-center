# AI Business & Investment Intelligence Center (AIIC)

Hệ thống Multi-Agent nghiên cứu doanh nghiệp, ngành, tài chính, nhà đầu tư, khu công nghiệp, FDI, đối tác và doanh nghiệp Trung Quốc.

- Quy tắc vận hành: [CLAUDE.md](CLAUDE.md)
- Tiến độ & nghiệm thu: [docs/progress.md](docs/progress.md)

## Cài đặt
```bash
bash scripts/setup.sh          # tạo .venv, cài thư viện, kiểm tra môi trường
.venv/bin/python -m pytest -q  # chạy kiểm thử
```

## Cấu trúc
```
.claude/      agents, skills, hooks, settings (quyền hạn)
config/       danh mục nguồn, trọng số chấm điểm, mẫu báo cáo
src/aiic/     thư viện dùng chung (sổ bằng chứng, xuất báo cáo, ...)
knowledge/    kho tri thức (hồ sơ thực thể)
projects/     mỗi nhiệm vụ một thư mục: brief, plan, ledger, evidence, output
tests/        kiểm thử tự động
```
