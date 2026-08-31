import requests
from pathlib import Path

base_url = "https://ssc.gov.in/api/attachment/"

path = r"uploads\masterData\NoticeBoards\notice_12082026.pdf"

# API returns Windows-style backslashes
path = path.replace("\\", "/")

pdf_url = base_url + path

print("PDF URL:", pdf_url)

response = requests.get(pdf_url, timeout=20)
response.raise_for_status()

output_dir = Path("data/pdfs")
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "N1.pdf"

with open(output_file, "wb") as file:
    file.write(response.content)

print("Downloaded:", output_file)
print("Size:", output_file.stat().st_size, "bytes")