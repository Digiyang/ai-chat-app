#!/usr/bin/env python3
"""
Test script to verify all dependencies are installed correctly
"""

import sys


def test_imports():
    """Test that all required packages can be imported"""
    print("Testing package imports...")
    print("=" * 50)

    packages = [
        ("transformers", "Hugging Face Transformers"),
        ("torch", "PyTorch"),
        ("accelerate", "Accelerate"),
        ("huggingface_hub", "Hugging Face Hub"),
        ("PyQt6.QtWidgets", "PyQt6 GUI Framework"),
        ("PyQt6.QtCore", "PyQt6 Core"),
        ("fitz", "PyMuPDF (PDF parsing)"),
        ("docx", "python-docx (Word parsing)"),
        ("sqlite3", "SQLite (built-in)"),
    ]

    failed = []
    for package, description in packages:
        try:
            __import__(package)
            print(f"✓ {description}")
        except ImportError as e:
            print(f"✗ {description} - FAILED: {e}")
            failed.append(package)

    print("=" * 50)

    if failed:
        print(f"\n❌ {len(failed)} package(s) failed to import")
        return False
    else:
        print("\n✓ All packages imported successfully!")
        print("\nYour development environment is ready!")
        return True


def check_device():
    """Check available compute devices"""
    print("\n" + "=" * 50)
    print("Checking compute devices...")
    print("=" * 50)

    try:
        import torch

        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            print(f"✓ GPU available: {gpu_name}")
        else:
            print("⚠ No GPU detected, will use CPU")
            print("  (This is fine, but inference will be slower)")

    except ImportError:
        print("✗ PyTorch not installed")


if __name__ == "__main__":
    success = test_imports()
    check_device()

    sys.exit(0 if success else 1)
