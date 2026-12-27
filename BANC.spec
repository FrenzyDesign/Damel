# -*- mode: python ; coding: utf-8 -*-
# BANC.exe = le banc de test (outils/banc_test.py) dans la fenêtre de DAMEL.exe, avec les mêmes données/sons/voix.
# Compiler :  pyinstaller --noconfirm BANC.spec      →  dist\BANC.exe   (la fenêtre de DAMEL, avec le banc dedans)

a = Analysis(
    ['outils/banc_test.py'],
    pathex=['.', 'outils'],
    binaries=[],
    datas=[
        ('data',   'data'),
        ('music',  'music'),
        ('sounds', 'sounds'),
        ('voix',   'voix'),
        ('damel.ico', '.'),
    ],
    hiddenimports=[
        'pygame', 'pygame.mixer', 'colorama', 'tkinter', 'json', 'threading', 'traceback', 'carte', 'queue',
        'unicodedata', 'msvcrt', 'ctypes', 'select', 'subprocess',
        'banc_histoire', 'histoire_scripts',
        'jeu', 'combat', 'monde', 'personnage', 'pnj', 'quetes', 'sauvegarde', 'temps', 'utils', 'music', 'ui', 'interface',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='BANC',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='damel.ico',
)
