import os
import httpx
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('HF_API_KEY')
api_url = 'https://router.huggingface.co/hf-inference/models/BAAI/bge-small-en-v1.5'

payload = {'inputs': 'Test query'}
headers = {'Authorization': f'Bearer {api_key}'}

try:
    response = httpx.post(api_url, headers=headers, json=payload, timeout=10.0)
    print("Status:", response.status_code)
    data = response.json()
    if isinstance(data, list):
        print("Length:", len(data))
    else:
        print("Output:", data)
except Exception as e:
    print("Error:", e)
