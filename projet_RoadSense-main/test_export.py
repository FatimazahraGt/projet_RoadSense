import requests
try:
    print("Testing Export SIG API...")
    r = requests.get("http://localhost:9006/health")
    print(f"Health check: {r.status_code} - {r.text}")
    
    r = requests.get("http://localhost:9006/export?format=geojson")
    print(f"Export check: {r.status_code}")
    print(f"Content preview: {r.text[:200]}")
except Exception as e:
    print(f"Error: {e}")
