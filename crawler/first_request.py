import requests

url = "https://ssc.gov.in"

response = requests.get(url, timeout=10)

print(response.status_code)
print(response.url)

with open("data/J1.html", "w", encoding="utf-8") as file:
    file.write(response.text)