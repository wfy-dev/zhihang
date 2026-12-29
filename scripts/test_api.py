#!/usr/bin/env python3
"""Test the learning recommendations API."""

import requests
import json

url = "http://localhost:5174/api/learning-recommendations"
payload = {
    "user_id": 2,
    "target_job_id": 401,
    "available_hours_per_week": 8,
    "target_weeks": 4,
    "persist": False
}

print(f"POST {url}")
print(f"Payload: {json.dumps(payload, indent=2)}")
print()

try:
    response = requests.post(url, json=payload)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
