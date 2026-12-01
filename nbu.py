import requests

url = "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?valcode=USD&json"
response = requests.get(url, timeout=10)
data = response.json()

print(data)