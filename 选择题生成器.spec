# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller 打包配置文件
用于将选择题生成器打包为 macOS 应用
"""

import os
import sys
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(SPECPATH)

# CustomTkinter 路径（需要包含其资源文件）
import customtkinter
ctk_path = Path(customtkinter.__file__).parent

block_cipher = None

a = Analysis(
    ['src/main.py'],
    pathex=[str(PROJECT_ROOT)],
    binaries=[],
    datas=[
        # 包含 templates 目录（LaTeX 模板和底纹）
        (str(PROJECT_ROOT / 'templates'), 'templates'),
        # 包含示例题库
        (str(PROJECT_ROOT / '选择题题库'), '选择题题库'),
        # 包含 CustomTkinter 资源文件
        (str(ctk_path), 'customtkinter'),
    ],
    hiddenimports=[
        'customtkinter',
        'tkinter',
        'tkinter.filedialog',
        'tkinter.messagebox',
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
    name='选择题生成器',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # 不显示终端窗口
    disable_windowed_traceback=False,
    argv_emulation=True,  # macOS 需要
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(PROJECT_ROOT / 'assets' / 'icon.icns'),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='选择题生成器',
)

app = BUNDLE(
    coll,
    name='选择题生成器.app',
    icon=str(PROJECT_ROOT / 'assets' / 'icon.icns'),
    bundle_identifier='com.questiongenerator.app',
    info_plist={
        'CFBundleName': '选择题生成器',
        'CFBundleDisplayName': '选择题生成器',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'NSHighResolutionCapable': True,
        'NSRequiresAquaSystemAppearance': False,  # 支持深色模式
        'LSMinimumSystemVersion': '10.15',
    },
)

