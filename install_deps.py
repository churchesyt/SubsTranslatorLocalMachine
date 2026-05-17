#!/usr/bin/env python3
"""
Dependency Installer — Handles googletrans installation edge cases
Runs after start_translator.bat to ensure all packages are properly installed
"""

import subprocess
import sys

def install_package(package_name, version=None):
    """Install a package with enhanced error handling"""
    try:
        if version:
            full_name = f"{package_name}=={version}"
        else:
            full_name = package_name

        print(f"Installing {full_name}...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--upgrade", full_name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        print(f"✓ {full_name} installed")
        return True
    except Exception as e:
        print(f"✗ Failed to install {full_name}: {e}")
        return False

def verify_import(module_name):
    """Verify that a module can be imported"""
    try:
        __import__(module_name)
        print(f"✓ {module_name} verified")
        return True
    except ImportError:
        print(f"✗ {module_name} not available")
        return False

if __name__ == "__main__":
    print("\n" + "="*50)
    print("  DEPENDENCY INSTALLER")
    print("="*50 + "\n")

    packages = [
        ("flask", "3.0.0"),
        ("flask-cors", None),  # Required for browser CORS support
        ("googletrans", None),  # Install latest stable version
        ("requests", None),
    ]

    all_ok = True

    for pkg, ver in packages:
        if not install_package(pkg, ver):
            all_ok = False

    print("\n" + "="*50)
    print("  VERIFICATION")
    print("="*50 + "\n")

    if not verify_import("flask"):
        all_ok = False
    if not verify_import("flask_cors"):  # Note: import name is flask_cors
        all_ok = False
    if not verify_import("googletrans"):
        all_ok = False
        print("\n⚠️  googletrans missing. Trying alternative installation...")
        subprocess.call([sys.executable, "-m", "pip", "install", "--force-reinstall", "--no-cache-dir", "googletrans"])
        if not verify_import("googletrans"):
            print("\n❌ CRITICAL: googletrans could not be installed")
            print("Try manual install: pip install --force-reinstall --no-cache-dir googletrans")
            sys.exit(1)
    if verify_import("requests"):
        pass

    print("\n" + "="*50)
    if all_ok:
        print("✓ All dependencies ready!")
    else:
        print("⚠️  Some dependencies had issues")
    print("="*50 + "\n")
