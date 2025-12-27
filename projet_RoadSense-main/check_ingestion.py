import requests
try:
    resp = requests.get("http://localhost:8080/health", timeout=2)
    print(f"Ingestion health: {resp.status_code} - {resp.text}")
except Exception as e:
    print(f"Ingestion check failed: {e}")
