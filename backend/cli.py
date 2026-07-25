"""
Dune Chatbot — Terminal Client
An interactive CLI to chat with the Dune Oracle without needing a web frontend.
"""

import asyncio
import httpx
import sys
import uuid
import json

API_URL = "http://localhost:8000"

async def chat_loop():
    print("=" * 60)
    print("             THE DUNE ORACLE (CLI)             ")
    print("=" * 60)
    print("The spice must flow. Ask your question about Dune.")
    print("Type 'exit' or 'quit' to leave.\n")

    # Start a new session
    session_id = str(uuid.uuid4())
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        # Ping health endpoint to make sure server is up
        try:
            health = await client.get(f"{API_URL}/health")
            if health.status_code != 200:
                print("Warning: API health check failed. Is the server fully running?")
        except httpx.ConnectError:
            print("Error: Could not connect to the API.")
            print("Please run the backend server first:")
            print("  backend\\.venv\\Scripts\\uvicorn app.main:app --app-dir backend --reload")
            return

        while True:
            try:
                user_input = input("\nYou: ")
                if not user_input.strip():
                    continue
                if user_input.strip().lower() in ['exit', 'quit']:
                    print("Goodbye.")
                    break
                
                print("Oracle: ", end="", flush=True)
                
                payload = {
                    "message": user_input,
                    "session_id": session_id
                }
                
                # Use the streaming endpoint
                async with client.stream(
                    "POST", 
                    f"{API_URL}/chat/stream", 
                    json=payload
                ) as response:
                    if response.status_code != 200:
                        text = await response.aread()
                        print(f"\n[Error {response.status_code}]: {text.decode('utf-8')}")
                        continue
                        
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data = line[6:] # Strip "data: "
                            if data == "[DONE]":
                                break
                            print(data, end="", flush=True)
                
                print() # New line after stream finishes
                
            except KeyboardInterrupt:
                print("\nGoodbye.")
                break
            except Exception as e:
                print(f"\n[Client Error]: {e}")

if __name__ == "__main__":
    asyncio.run(chat_loop())
