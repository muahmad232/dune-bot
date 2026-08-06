import os
import httpx
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('HF_API_KEY')
api_url = 'https://router.huggingface.co/hf-inference/models/cross-encoder/ms-marco-MiniLM-L-6-v2'

payload = {'inputs': {'source_sentence': 'Test query', 'sentences': ['Test chunk 1', 'Test chunk 2']}}
headers = {'Authorization': f'Bearer {api_key}'}

try:
    response = httpx.post(api_url, headers=headers, json=payload, timeout=10.0)
    print("Status:", response.status_code)
    data = response.json()
    print("Output:", data)
except Exception as e:
    print("Error:", e)
