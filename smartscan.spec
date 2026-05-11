# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for SmartScan single-file binary."""

a = Analysis(
    ["smartscan.py"],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=["hp_api"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="smartscan",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    target_arch=None,
)
