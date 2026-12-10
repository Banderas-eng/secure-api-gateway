import base64, json, sys

payload = sys.argv[1].split(".")[1]
payload += "=" * (-len(payload) % 4)  # base64 needs padding
print(json.dumps(json.loads(base64.urlsafe_b64decode(payload)), indent=2))