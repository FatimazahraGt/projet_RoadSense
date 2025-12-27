import requests

SERVICE_URL = "http://localhost:8080/video/upload"
ORIGIN = "http://localhost:5174"

print(f"Testing CORS on {SERVICE_URL} from {ORIGIN}")

try:
    # 1. Test Preflight (OPTIONS)
    print("\n--- Sending OPTIONS request ---")
    headers = {
        "Origin": ORIGIN,
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "content-type"
    }
    resp = requests.options(SERVICE_URL, headers=headers)
    print(f"Status: {resp.status_code}")
    print("Headers:", resp.headers)
    
    if "Access-Control-Allow-Origin" in resp.headers:
        print("✅ Access-Control-Allow-Origin present in OPTIONS")
    else:
        print("❌ Access-Control-Allow-Origin MISSING in OPTIONS")

    # 2. Test POST (Actual upload)
    print("\n--- Sending POST request with dummy file ---")
    files = {'file': ('test.txt', b'dummy content')}
    headers = {"Origin": ORIGIN}
    resp = requests.post(SERVICE_URL, files=files, headers=headers)
    print(f"Status: {resp.status_code}")
    print("Headers:", resp.headers)
    print("Content:", resp.text)

    if "Access-Control-Allow-Origin" in resp.headers:
        print("✅ Access-Control-Allow-Origin present in POST")
    else:
        print("❌ Access-Control-Allow-Origin MISSING in POST")

except Exception as e:
    print(f"Error: {e}")
