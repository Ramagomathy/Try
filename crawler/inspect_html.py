import requests
from bs4 import BeautifulSoup

url= "https://ssc.gov.in/"

response = requests.get(url, timeout=10)

topic = BeautifulSoup(response.text, "html.parser")
# print(topic)

links = topic.find_all("href")

print("Number of links:", len(links))

for link in links:
    print(link.get_text(strip=True))
    print(link.get("href"))
    print("---")