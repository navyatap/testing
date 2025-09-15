import requests
import json

url = "https://tatervision-qa-api.azurewebsites.net/api/Auth/login"

payload = json.dumps({
  "email": "admin@tatervision.com",
  "password": "admin123"
})
headers = {
  'accept': 'text/plain',
  'Content-Type': 'application/json'
}

response = requests.request("POST", url, headers=headers, data=payload)

print(response.text)


