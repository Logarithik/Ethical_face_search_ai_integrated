#!/usr/bin/env python3
"""
Setup script for Ethical Face Search & Privacy Alert System
Automates the installation and setup process
"""

import os
import sys
import subprocess
import platform

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def check_python_version():
    """Check if Python version is 3.8 or higher"""
    print_header("Checking Python Version")
    version = sys.version_info
    print(f"Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Error: Python 3.8 or higher is required")
        print("Please install Python 3.8+ and try again")
        return False
    print("✓ Python version is compatible")
    return True

def create_virtual_environment():
    """Create virtual environment"""
    print_header("Creating Virtual Environment")
    
    if os.path.exists('venv'):
        print("Virtual environment already exists")
        response = input("Do you want to recreate it? (y/n): ").lower()
        if response != 'y':
            print("Using existing virtual environment")
            return True
        print("Removing old virtual environment...")
        if platform.system() == 'Windows':
            os.system('rmdir /s /q venv')
        else:
            os.system('rm -rf venv')
    
    print("Creating new virtual environment...")
    try:
        subprocess.run([sys.executable, '-m', 'venv', 'venv'], check=True)
        print("✓ Virtual environment created successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to create virtual environment")
        return False

def get_pip_command():
    """Get the appropriate pip command based on OS"""
    if platform.system() == 'Windows':
        return os.path.join('venv', 'Scripts', 'pip.exe')
    return os.path.join('venv', 'bin', 'pip')

def install_dependencies():
    """Install required packages"""
    print_header("Installing Dependencies")
    
    pip_cmd = get_pip_command()
    
    print("Upgrading pip...")
    try:
        subprocess.run([pip_cmd, 'install', '--upgrade', 'pip'], check=True)
        print("✓ pip upgraded")
    except subprocess.CalledProcessError:
        print("⚠️  Warning: Could not upgrade pip")
    
    print("\nInstalling required packages...")
    try:
        subprocess.run([pip_cmd, 'install', '-r', 'requirements.txt'], check=True)
        print("✓ All dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False

def create_directories():
    """Create necessary directories"""
    print_header("Creating Directories")
    
    directories = ['uploads', 'templates', 'static']
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✓ Created {directory}/ directory")
        else:
            print(f"  {directory}/ directory already exists")
    
    # Create .gitkeep in uploads to track empty directory
    gitkeep_path = os.path.join('uploads', '.gitkeep')
    if not os.path.exists(gitkeep_path):
        with open(gitkeep_path, 'w') as f:
            pass
        print("✓ Created uploads/.gitkeep")
    
    return True

def print_next_steps():
    """Print instructions for running the application"""
    print_header("Setup Complete! 🎉")
    
    if platform.system() == 'Windows':
        activate_cmd = 'venv\\Scripts\\activate'
        python_cmd = 'python'
    else:
        activate_cmd = 'source venv/bin/activate'
        python_cmd = 'python3'
    
    print("Next steps:")
    print(f"\n1. Activate the virtual environment:")
    print(f"   {activate_cmd}")
    print(f"\n2. Run the application:")
    print(f"   {python_cmd} app.py")
    print(f"\n3. Open your browser and go to:")
    print(f"   http://127.0.0.1:5000")
    print("\n" + "="*60)
    print("\n💡 Tips:")
    print("   • Create an account to get started")
    print("   • Upload a clear photo with your face visible")
    print("   • Check the README.md for more information")
    print("\n" + "="*60 + "\n")

def main():
    """Main setup function"""
    print_header("Ethical Face Search & Privacy Alert System - Setup")
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create virtual environment
    if not create_virtual_environment():
        print("\n⚠️  Setup failed at virtual environment creation")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("\n⚠️  Setup failed at dependency installation")
        print("Try running: pip install -r requirements.txt")
        sys.exit(1)
    
    # Create directories
    if not create_directories():
        print("\n⚠️  Setup failed at directory creation")
        sys.exit(1)
    
    # Print next steps
    print_next_steps()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        sys.exit(1)
