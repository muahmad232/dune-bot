import os
import httpx
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('HF_API_KEY')
if not api_key:
    print('No API key')
    exit()
api_url = 'https://api-inference.huggingface.co/pipeline/feature-extraction/BAAI/bge-small-en-v1.5'

payload = {'inputs': 'Test query'}
headers = {'Authorization': f'Bearer {api_key}'}

response = httpx.post(api_url, headers=headers, json=payload)
data = response.json()
print('Type:', type(data))
if isinstance(data, list):
    print('Length:', len(data))
    if len(data) > 0:
        print('Type of first element:', type(data[0]))
        if isinstance(data[0], list):
            print('Length of first element:', len(data[0]))
            if len(data[0]) > 0:
                print('Type of first element of first element:', type(data[0][0]))
else:
    print(data)
