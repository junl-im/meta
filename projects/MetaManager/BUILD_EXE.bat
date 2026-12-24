@echo off
setlocal EnableExtensions
set "ROOT=%~dp0"
set "MAP_DRIVE="
for %%D in (Z Y X W V) do if not defined MAP_DRIVE if not exist %%D:\NUL set "MAP_DRIVE=%%D:"
if not defined MAP_DRIVE (
    echo [ERROR] No free drive letter for the Unicode-path build workaround.
    exit /b 1
)

for %%F in (MetaManager_v1.47.py MetaManager_v1.47.spec MetaManager.ico SS_OPTION.txt DB_CONNECTION_TEST.py MposDbRecovery_v0.41.exe) do (
    if not exist "%ROOT%%%F" (
        echo [ERROR] Missing build input: %%F
        exit /b 1
    )
)

subst %MAP_DRIVE% "%ROOT%"
if errorlevel 1 (
    echo [ERROR] Could not map the project folder to an ASCII drive path.
    exit /b 1
)
pushd %MAP_DRIVE%\
set "BUILD_PY=%MAP_DRIVE%\.venv-build\Scripts\python.exe"
if not exist "%BUILD_PY%" py -3.8-32 -m venv .venv-build
if not exist "%BUILD_PY%" goto :fail

"%BUILD_PY%" -c "import importlib.metadata as m,sys; expected={'firebirdsql':'1.2.0','pyqt5':'5.15.9','pyinstaller':'5.13.2'}; installed={d.metadata['Name'].lower():d.version for d in m.distributions()}; sys.exit(0 if all(installed.get(k)==v for k,v in expected.items()) else 1)"
if errorlevel 1 (
    "%BUILD_PY%" -m pip install --disable-pip-version-check "firebirdsql==1.2.0" "PyQt5==5.15.9" "pyinstaller==5.13.2"
    if errorlevel 1 goto :fail
)

"%BUILD_PY%" -m py_compile MetaManager_v1.47.py DB_CONNECTION_TEST.py
if errorlevel 1 goto :fail
"%BUILD_PY%" -m PyInstaller --clean --noconfirm MetaManager_v1.47.spec
if errorlevel 1 goto :fail
if not exist "dist\MetaManager.exe" goto :fail

"%BUILD_PY%" -c "import struct,sys; p=r'dist\MetaManager.exe'; f=open(p,'rb'); f.seek(0x3c); off=struct.unpack('<I',f.read(4))[0]; f.seek(off+4); machine=struct.unpack('<H',f.read(2))[0]; f.close(); print('PE machine: 0x%%04X'%%machine); sys.exit(0 if machine==0x14c else 1)"
if errorlevel 1 goto :fail
echo [OK] %ROOT%dist\MetaManager.exe
popd
subst %MAP_DRIVE% /D
exit /b 0

:fail
echo [ERROR] MetaManager v1.47 build failed.
popd
subst %MAP_DRIVE% /D
exit /b 1
