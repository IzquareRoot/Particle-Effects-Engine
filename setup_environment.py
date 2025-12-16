"""
Setup script for development environment
"""

import subprocess
import sys
import os

def install_dependencies():
    """Install required dependencies"""
    print("Installing dependencies...")

    requirements = [
        'PyQt5==5.15.7',
        'PyOpenGL==3.1.5',
        'numpy==1.23.5',
        'scipy==1.9.3',
        'Pillow==9.3.0',
    ]

    for requirement in requirements:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", requirement])
            print(f"✓ Installed {requirement}")
        except subprocess.CalledProcessError:
            print(f"✗ Failed to install {requirement}")

def create_directories():
    """Create necessary directories"""
    directories = ['data', 'output', 'presets']

    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Created directory: {directory}")

def main():
    print("Setting up Particle Effects Engine...")
    print("-" * 50)

    create_directories()
    install_dependencies()

    print("-" * 50)
    print("Setup complete!")
    print("Run 'python main.py' to start the application")

if __name__ == "__main__":
    main()
