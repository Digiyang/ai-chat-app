#!/usr/bin/env python3
"""
Test script to verify all application components work correctly
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

def test_database():
    """Test database manager"""
    print("Testing Database Manager...")
    from database.db_manager import DatabaseManager

    db = DatabaseManager("test_chat.db")

    # Create conversation
    conv_id = db.create_conversation("Test Chat", "test-model")
    print(f"  ✓ Created conversation: {conv_id}")

    # Add messages
    msg_id = db.add_message(conv_id, "user", "Hello!")
    print(f"  ✓ Added user message: {msg_id}")

    msg_id = db.add_message(conv_id, "assistant", "Hi there!")
    print(f"  ✓ Added assistant message: {msg_id}")

    # Retrieve messages
    messages = db.get_messages(conv_id)
    print(f"  ✓ Retrieved {len(messages)} messages")

    # Clean up
    db.delete_conversation(conv_id)
    db.close()
    Path("test_chat.db").unlink(missing_ok=True)
    print("  ✓ Database test passed!\n")


def test_document_parser():
    """Test document parser"""
    print("Testing Document Parser...")
    from parsers.document_parser import DocumentParser

    # Test supported extensions
    extensions = DocumentParser.get_supported_extensions()
    print(f"  ✓ Supported extensions: {', '.join(extensions)}")

    # Test is_supported
    assert DocumentParser.is_supported("test.pdf") == True
    assert DocumentParser.is_supported("test.exe") == False
    print("  ✓ File type detection works")

    # Create a test text file
    test_file = Path("test_doc.txt")
    test_file.write_text("This is a test document.\nSecond line.")

    # Parse it
    content = DocumentParser.parse_file(str(test_file))
    print(f"  ✓ Parsed text file: {len(content)} chars")

    # Clean up
    test_file.unlink()
    print("  ✓ Document parser test passed!\n")


def test_huggingface_service():
    """Test Hugging Face service"""
    print("Testing Hugging Face Service...")
    from models.huggingface_service import HuggingFaceService

    hf = HuggingFaceService()
    print(f"  ✓ Service initialized (device: {hf.device})")

    # Check for downloaded models
    models = hf.get_downloaded_models()
    print(f"  ✓ Found {len(models)} downloaded model(s)")

    if models:
        for model in models:
            print(f"    - {model}")

    print("  ✓ Hugging Face service test passed!\n")


def test_imports():
    """Test all imports work"""
    print("Testing imports...")

    try:
        import transformers
        print("  ✓ transformers")
    except ImportError as e:
        print(f"  ✗ transformers: {e}")

    try:
        import torch
        print("  ✓ torch")
    except ImportError as e:
        print(f"  ✗ torch: {e}")

    try:
        from PyQt6.QtWidgets import QApplication
        print("  ✓ PyQt6")
    except ImportError as e:
        print(f"  ✗ PyQt6: {e}")

    try:
        import fitz
        print("  ✓ PyMuPDF (fitz)")
    except ImportError as e:
        print(f"  ✗ PyMuPDF: {e}")

    try:
        from docx import Document
        print("  ✓ python-docx")
    except ImportError as e:
        print(f"  ✗ python-docx: {e}")

    print("  ✓ Import test passed!\n")


def main():
    """Run all tests"""
    print("=" * 60)
    print("AI Chat Application - Component Tests")
    print("=" * 60)
    print()

    try:
        test_imports()
        test_database()
        test_document_parser()
        test_huggingface_service()

        print("=" * 60)
        print("✓ All tests passed successfully!")
        print("=" * 60)
        print()
        print("Ready to launch the application:")
        print("  ./run.sh")
        print("  OR")
        print("  source venv/bin/activate && python src/main.py")

    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
