import requests
from datetime import datetime
from pathlib import Path

url = "https://ssc.gov.in/api/general-website/portal/notice-boards"
BASE_ATTACHMENT_URL = "https://ssc.gov.in/api/attachment/"
params={
    "page": 2,
    "limit": 10,
    "contentType": "notice-boards",
    "key": "createdAt",
    "order": "DESC",
    "isAttachment": "true",
    "language": "english",
    "attributes": "id,headline,examId,contentType,redirectUrl,startDate,endDate,language,createdAt"
}

response = requests.get(url, params=params, timeout=20)
response.raise_for_status()

data = response.json()

notices = data["data"]
output_dir = Path("data/pdfs")
output_dir.mkdir(parents=True, exist_ok=True)

for n in notices:
    print("=" * 60)
    print("Title:", n["headline"])
    print("Created:",(datetime.fromisoformat((n["createdAt"]).replace('Z','+00:00'))).strftime("%Y-%m-%d %H:%M:%S"))
    attachments = n.get("attachments", [])
    for attachment in attachments:
        path = attachment["path"].replace("\\",'/')
        pdf_url = BASE_ATTACHMENT_URL + path
        filename = attachment["fileName"]
        output_file = output_dir / filename
        pdf_response = requests.get(
            pdf_url,
            timeout=30
        )
        pdf_response.raise_for_status()
        with open(output_file,"wb") as file:
            file.write(pdf_response.content)
        