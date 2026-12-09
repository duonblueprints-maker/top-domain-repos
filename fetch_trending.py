import os
import time
import requests
from datetime import datetime, timedelta

CATEGORIES = {
    "🏗️ CAD, Kiến trúc & Xây dựng (CAD / BIM / Architecture)": [
        "topic:cad",
        "topic:bim",
        "topic:architecture",
        "topic:ifc",
        "topic:freecad",
    ],
    "🗺️ Quy hoạch Đô thị & Bản đồ (Urban Planning / GIS)": [
        "topic:urban-planning",
        "topic:smart-city",
        "topic:gis",
        "topic:geospatial",
        "topic:openstreetmap",
    ],
    "🗄️ Quản lý & Kỹ thuật Dữ liệu (Data Management / Data Engineering)": [
        "topic:data-management",
        "topic:data-engineering",
        "topic:data-warehouse",
        "topic:etl",
        "topic:database",
    ],
    "📋 Quản lý Dự án & Cộng tác (Project Management / ERP)": [
        "topic:project-management",
        "topic:task-management",
        "topic:kanban",
        "topic:erp",
        "topic:workflow",
    ],
    "💰 Quản lý Tài chính & Kế toán (Finance / Accounting)": [
        "topic:personal-finance",
        "topic:finance",
        "topic:accounting",
        "topic:fintech",
        "topic:budgeting",
    ],
    "📄 Xử lý Văn bản & Tài liệu (NLP / OCR / Docs)": [
        "topic:ocr",
        "topic:nlp",
        "topic:pdf",
        "topic:document-parsing",
    ],
    "🎨 Đồ họa & Trực quan hóa (Graphics / 3D / DataViz)": [
        "topic:computer-graphics",
        "topic:3d",
        "topic:webgl",
        "topic:data-visualization",
    ],
    "📈 Dự báo & Mô phỏng (Forecasting / Simulation)": [
        "topic:forecasting",
        "topic:time-series",
        "topic:simulation",
    ],
}

recent_date = (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d")


def fetch_category_repos(queries, limit=7):
    seen = {}
    headers = {"Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    for q in queries:
        params = {
            "q": f"{q} pushed:>{recent_date} stars:>=20",
            "sort": "stars",
            "order": "desc",
            "per_page": 10,
        }
        res = requests.get(
            "https://api.github.com/search/repositories",
            params=params,
            headers=headers,
            timeout=20,
        )
        print(f"Query [{params['q']}] -> status {res.status_code}")
        if res.status_code == 200:
            for item in res.json().get("items", []):
                seen[item["full_name"]] = item
        elif res.status_code == 403:
            print("⚠️ Chạm giới hạn API (Rate Limit), tạm nghỉ 15 giây...")
            time.sleep(15)
        time.sleep(3)

    ranked = sorted(
        seen.values(), key=lambda x: x.get("stargazers_count", 0), reverse=True
    )
    return ranked[:limit]


def generate_readme():
    now_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    lines = [
        "# 📌 Top GitHub Repositories Theo Lĩnh Vực\n\n",
        f"*Tự động quét và cập nhật lần cuối: **{now_str}***\n\n",
        "Các kho lưu trữ nổi bật có hoạt động cập nhật trong 90 ngày qua.\n\n---\n\n",
    ]

    for title, queries in CATEGORIES.items():
        lines.append(f"## {title}\n\n")
        repos = fetch_category_repos(queries, limit=7)
        if not repos:
            lines.append("*Không tìm thấy dữ liệu phù hợp.*\n\n")
            continue

        lines.append("| Dự án | Số sao | Ngôn ngữ | Mô tả |\n")
        lines.append("| :--- | :---: | :---: | :--- |\n")
        for r in repos:
            name = f"**[{r['full_name']}]({r['html_url']})**"
            stars = f"⭐ {r['stargazers_count']:,}"
            lang = r.get("language") or "N/A"
            desc = (
                (r.get("description") or "Không có mô tả")
                .replace("|", "-")
                .replace("\n", " ")
                .strip()
            )
            if len(desc) > 120:
                desc = desc[:117] + "..."
            lines.append(f"| {name} | {stars} | `{lang}` | {desc} |\n")
        lines.append("\n")

    with open("README.md", "w", encoding="utf-8") as f:
        f.writelines(lines)
    print("Cập nhật README.md xong!")


if __name__ == "__main__":
    generate_readme()
