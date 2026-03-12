"""
Sahayak AI Teaching Assistant Installation Script
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"📦 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def main():
    """Main installation process"""
    print("🚀 Installing Sahayak AI Teaching Assistant")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Install core dependencies
    core_packages = [
        "fastapi",
        "uvicorn",
        "python-multipart", 
        "jinja2",
        "pydantic",
        "pydantic-settings",
        "python-dotenv",
        "langdetect",
        "googletrans==4.0.0rc1"
    ]
    
    print("\n📦 Installing core dependencies...")
    for package in core_packages:
        if not run_command(f"pip install {package}", f"Installing {package}"):
            print(f"❌ Failed to install {package}")
            sys.exit(1)
    
    # Optional: Install AI dependencies
    print("\n🤖 Installing AI dependencies (optional)...")
    ai_packages = [
        "google-generativeai",
        "requests",
        "numpy"
    ]
    
    for package in ai_packages:
        run_command(f"pip install {package}", f"Installing {package}")
    
    # Create .env file if it doesn't exist
    if not os.path.exists(".env"):
        print("\n📝 Creating .env file...")
        with open(".env", "w") as f:
            f.write("""# Google Gemini API Configuration
GOOGLE_API_KEY=your_api_key_here

# Application Configuration
APP_NAME=Sahayak AI Teaching Assistant
DEBUG=True
HOST=0.0.0.0
PORT=8000
""")
        print("✅ .env file created")
    
    # Run setup test
    print("\n🧪 Running setup test...")
    if run_command("python test_setup.py", "Setup verification"):
        print("\n🎉 Installation completed successfully!")
        print("\nNext steps:")
        print("1. Add your Google Gemini API key to the .env file")
        print("2. Run: python main.py")
        print("3. Open http://localhost:8000 in your browser")
    else:
        print("\n⚠️ Installation completed with warnings. Check the test output above.")

if __name__ == "__main__":
    main()
