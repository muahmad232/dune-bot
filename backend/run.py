import subprocess
import sys
import os
import time

def main():
    print("Starting Dune API Server and Voice Agent...")
    
    # Run from the backend directory to ensure relative paths work
    backend_dir = os.path.dirname(os.path.abspath(__file__))
    
    # We use the python executable from the current environment (.venv)
    python_exe = sys.executable

    # Use PORT env variable if available (e.g., from Snapdeploy), fallback to 8000
    port = os.environ.get("PORT", "8000")

    # Start FastAPI server
    api_process = subprocess.Popen(
        [python_exe, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", port],
        cwd=backend_dir
    )

    # Give the API a moment to start before hitting it or spamming logs
    time.sleep(2)

    # Start LiveKit Voice Agent
    voice_process = subprocess.Popen(
        [python_exe, "voice_agent.py", "dev"],
        cwd=backend_dir
    )

    try:
        # Wait for both processes to run indefinitely
        api_process.wait()
        voice_process.wait()
    except KeyboardInterrupt:
        print("\nShutting down services...")
        api_process.terminate()
        voice_process.terminate()
        api_process.wait()
        voice_process.wait()
        print("Shutdown complete.")

if __name__ == "__main__":
    main()
