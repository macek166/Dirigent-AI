"""
Setup script for Dirigent AI project
"""

import subprocess
import sys
from pathlib import Path


def install_requirements():
    """Install required dependencies."""
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    if not requirements_file.exists():
        print("Requirements file not found!")
        return False
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
        ])
        print("Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Failed to install dependencies: {e}")
        return False


def create_env_template():
    """Create a template .env file."""
    env_template = Path(__file__).parent.parent / ".env.template"
    
    template_content = """# Dirigent AI Environment Variables Template
# Copy this file to .env and fill in your API keys

# Required for OpenAI/CrewAI functionality
OPENAI_API_KEY=your_openai_api_key_here

# Optional but recommended for web search functionality
SERPER_API_KEY=your_serper_api_key_here

# Optional: Logging level (DEBUG, INFO, WARNING, ERROR)
DIRIGENT_LOG_LEVEL=INFO
"""
    
    try:
        with open(env_template, 'w') as f:
            f.write(template_content)
        print(f"Environment template created at: {env_template}")
        return True
    except Exception as e:
        print(f"Failed to create environment template: {e}")
        return False


def main():
    """Main setup function."""
    print("Setting up Dirigent AI project...")
    
    # Install dependencies
    if not install_requirements():
        sys.exit(1)
    
    # Create environment template
    create_env_template()
    
    print("\nSetup complete!")
    print("Next steps:")
    print("1. Copy .env.template to .env and fill in your API keys")
    print("2. Run the main application with: python -m dirigent_ai.main")


if __name__ == "__main__":
    main()