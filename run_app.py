import subprocess
import time
import sys
import os

def launch_application_suite():
    print("🚀 Starting Mectro AI Customer Support Suite...")
    
    # 1. Spin up the FastAPI Backend as a silent background process
    print("⚙️ Booting FastAPI Backend Server on Port 8000...")
    backend_cmd = [sys.executable, "-m", "uvicorn", "main:app", "--port", "8000"]
    
    # stdout=subprocess.DEVNULL keeps our main terminal clean from routine API logs
    backend_process = subprocess.Popen(backend_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    
    # Pause briefly to allow the FastAPI Uvicorn engine to bind to its port
    time.sleep(2)
    
    # Check if the process died instantly (e.g., port already in use)
    if backend_process.poll() is not None:
        _, stderr_msg = backend_process.communicate()
        print(f"❌ Failed to start FastAPI Backend: {stderr_msg.decode()}")
        return

    # 2. Launch the Streamlit Frontend on the main threat
    print("🖥️ Starting Streamlit Web Portal...")
    frontend_cmd = [sys.executable, "-m", "streamlit", "run", "app_frontend.py"]
    
    try:
        # Running this directly pipes control inputs seamlessly
        subprocess.run(frontend_cmd, check=True)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down application suite gracefully...")
    finally:
        # Guarantee cleanup: Terminate the background backend when you close Streamlit
        backend_process.terminate()
        backend_process.wait()
        print("✅ Backend process killed successfully. Goodbye!")

if __name__ == "__main__":
    launch_application_suite()