# -*- mode: python ; coding: utf-8 -*-
import os
import sys

block_cipher = None

PROJECT = os.path.dirname(os.path.abspath(SPECPATH))

a = Analysis(
    ['src/app.py'],
    pathex=[os.path.join(PROJECT, 'src')],
    binaries=[],
    datas=[
        (os.path.join(PROJECT, 'static'), 'static'),
    ],
    hiddenimports=[
        'flask',
        'flask_cors',
        'sqlite3',
        'hashlib',
        'webbrowser',
        'threading',
        'api.user_api',
        'api.goods_api',
        'api.category_api',
        'api.order_api',
        'api.comment_api',
        'api.favorite_api',
        'api.admin_api',
        'api.report_api',
        'utils.auth',
        'utils.response',
        'init_db_sqlite',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['pymysql', 'cryptography'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='校园二手交易平台',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)