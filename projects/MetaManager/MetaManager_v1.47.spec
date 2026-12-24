# -*- mode: python ; coding: utf-8 -*-

import os
from PyInstaller.utils.hooks import collect_submodules

block_cipher = None
hidden_imports = collect_submodules('firebirdsql')
extra_datas = []
for _src, _dst in [('MetaManager.ico', '.'), ('MposDbRecovery_v0.41.exe', '.')]:
    if os.path.exists(_src):
        extra_datas.append((_src, _dst))

a = Analysis(
    ['MetaManager_v1.47.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('SS_OPTION.txt', '.'),
        ('mpos_recovery/schema_reference.json', 'mpos_recovery'),
        ('mpos_recovery/recovery_knowledge.sqlite', 'mpos_recovery'),
        ('mpos_recovery/incident_cases.json', 'mpos_recovery'),
        ('mpos_recovery/auto_decision_rules.json', 'mpos_recovery'),
        ('mpos_recovery/recovery_playbooks.json', 'mpos_recovery'),
        ('mpos_recovery/recovery_strategies.json', 'mpos_recovery'),
        ('mpos_recovery/recovery_workflows.json', 'mpos_recovery'),
    ] + extra_datas,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['passlib'],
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
    name='MetaManager',
    icon='MetaManager.ico' if os.path.exists('MetaManager.ico') else None,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    uac_admin=True,
)
