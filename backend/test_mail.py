import requests

url = "http://localhost:5000/api/send_email"

files = {
    "image": open(r"C:\FixMyStreet\backend\test.jpg", "rb")
}


data = {
    "to": "mukeshmodel08@gmail.com",
    "desc": "Photo attachment test",
    "locationText": "Test Location",
    "mapsLink": "https://maps.google.com"
}

res = requests.post(url, data=data, files=files)
print(res.json())
