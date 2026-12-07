import requests
import time
from datetime import datetime, timedelta

# Định nghĩa các lĩnh vực và truy vấn tìm kiếm tương ứng trên GitHub
CATEGORIES = {
    "🗺️ Quy hoạch & Bản đồ (GIS / Urban Planning)": '(topic:gis OR topic:geospatial OR topic:urban-planning OR topic:openstreetmap OR "spatial analysis" OR "urban planning")',
    "📄 Xử lý Văn bản & Tài liệu (NLP / OCR / Docs)": '(topic:ocr OR topic:document-parsing OR topic:pdf OR topic:nlp OR "document processing" OR "text extraction")',
    "🎨 Đồ họa & Trực quan hóa (Graphics / 3D / DataViz)": '(topic:computer-graphics OR topic:3d OR topic:webgl OR topic:data-visualization OR topic:gis-visualization OR "procedural generation")',
    "📈 Dự báo & Mô phỏng (Forecasting / Simulation)": '(topic:forecasting OR topic:time-series OR topic:simulation OR topic:predictive-modeling OR "weather forecast" OR "traffic simulation")'
}

# Lấy các repo được cập nhật/hoạt động trong 30 ngày qua để đảm bảo dự án còn sống
recent_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

def fetch_repos_by_category(query, limit=7):
    # Tìm kiếm kết hợp từ khóa + điều kiện hoạt động gần đây, sắp xếp theo số sao (stars)
    full_query = f"{query} pushed:>{recent_date} stars:>50"
    url = "https://api.github.com/search/repositories"
    params = {
        "q": full_query,
        "sort": "stars",
        "order": "desc",
        "per_page": limit
    }
    headers = {"Accept": "application/vnd.github.v3+json"}
    
    response = requests.get(url, params=params, headers=headers)
    if response.status_code == 200:
        return response.json().get("items", [])
    else:
        print(f"Lỗi API ({response.status_code}): {response.text}")
        return []

def generate_readme():
    now_str = datetime.now().strftime('%d/%m/%Y %H:%M')
    lines = [
        f"# 📌 Top GitHub Repositories Theo Lĩnh Vực\n",
        f"*Tự động quét và cập nhật lần cuối: **{now_str}***\n\n",
        "Danh sách các công cụ, thư viện mã nguồn mở nổi bật nhất (đang hoạt động trong 30 ngày qua).\n\n---\n"
    ]

    for category_name, query in CATEGORIES.items():
        lines.append(f"## {category_name}\n\n")
        repos = fetch_repos_by_category(query, limit=7)
        
        if not repos:
            lines.append("*Không tìm thấy dữ liệu mới trong đợt quét này.*\n\n")
            continue

        lines.append("| Dự án | Số sao | Ngôn ngữ | Mô tả |\n")
        lines.append("| :--- | :---: | :---: | :--- |\n")
        
        for repo in repos:
            name = f"**[{repo['full_name']}]({repo['html_url']})**"
            stars = f"⭐ {repo['stargazers_count']:,}"
            lang = repo['language'] or "N/A"
            # Làm sạch mô tả để không làm vỡ bảng Markdown
            desc = (repo['description'] or "Không có mô tả").replace("|", "-").replace("\n", " ")
            if len(desc) > 120:
                desc = desc[:117] + "..."
                
            lines.append(f"| {name} | {stars} | `{lang}` | {desc} |\n")
        
        lines.append("\n")
        # Tạm nghỉ 2 giây giữa các lần gọi để tránh bị GitHub chặn giới hạn tốc độ (Rate Limit)
        time.sleep(2)

    with open("README.md", "w", encoding="utf-8") as f:
        f.writelines(lines)
    print("Đã cập nhật README.md thành công!")

if __name__ == "__main__":
    generate_readme()
