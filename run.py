import subprocess
import sys
import time

def main():
    print("Starting FastAPI backend on port 8000...")
    backend = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:app", "--port", "8000"])
    
    
    time.sleep(2)
    
    print("Starting Streamlit frontend on port 8501...")
    frontend = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "ui.py"])
    
    try:
        
        backend.wait()
        frontend.wait()
    except KeyboardInterrupt:
        print("\nShutting down both servers...")
        backend.terminate()
        frontend.terminate()
        backend.wait()
        frontend.wait()
        print("✅ Shutdown complete.")

if __name__ == "__main__":
    main()