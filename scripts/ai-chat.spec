# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for AI Chat application
"""

import sys
from pathlib import Path

block_cipher = None

# Application metadata
APP_NAME = 'AI Chat'
APP_VERSION = '1.6.0-alpha'

a = Analysis(
    ['../src/main.py'],
    pathex=[],
    binaries=[],
    datas=[
        # Include README and documentation
        ('../README.md', '.'),
    ],
    hiddenimports=[
        'transformers',
        'torch',
        'accelerate',
        'huggingface_hub',
        'PyQt6',
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'fitz',  # PyMuPDF
        'docx',  # python-docx
        'sqlite3',
        'lxml',
        'lxml.etree',
        'lxml._elementpath',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='ai-chat',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # No console window (GUI app)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='ai-chat',
)

# For macOS .app bundle (uncomment if building on macOS)
# app = BUNDLE(
#     coll,
#     name='AI Chat.app',
#     icon=None,
#     bundle_identifier='com.aichat.app',
#     info_plist={
#         'NSPrincipalClass': 'NSApplication',
#         'NSHighResolutionCapable': 'True',
#     },
# )
