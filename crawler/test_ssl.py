import requests
import certifi

r=requests.get("https://www.ibps.in", verify=False, timeout=10)
print(r.status_code)
print(r.url)