@echo off
setlocal EnableExtensions
set "ROOT=%~dp0"
set "MAP_DRIVE="
for %%D in (Z Y X W V) do if not defined MAP_DRIVE if not exist %%D:\NUL set "MAP_DRIVE=%%D:"
if not defined MAP_DRIVE exit /b 1

for %%F in (MetaManager_v1.47.py MetaManager_Win7.spec MetaManager.ico SS_OPTION.txt MposDbRecovery_v0.41.exe) do (
    if not exist "%ROOT%%%F" exit /b 1
)

subst %MAP_DRIVE% "%ROOT%"
if errorlevel 1 exit /b 1
pushd %MAP_DRIVE%\
set "BUILD_PY=%MAP_DRIVE%\.venv-build\Scripts\python.exe"
if not exist "%BUILD_PY%" goto :fail

"%BUILD_PY%" -m py_compile MetaManager_v1.47.py
if errorlevel 1 goto :fail
"%BUILD_PY%" -m PyInstaller --clean --noconfirm --workpath "%TEMP%\MetaManager_v1.47_win7_build" --distpath dist_win7 MetaManager_Win7.spec
if errorlevel 1 goto :fail
"%BUILD_PY%" -c "import pefile,sys; p=pefile.PE(r'dist_win7\MetaManager_Win7.exe',fast_load=True); ok=p.FILE_HEADER.Machine==0x14c; print('PE machine: 0x%%04X'%%p.FILE_HEADER.Machine); sys.exit(0 if ok else 1)"
if errorlevel 1 goto :fail
echo [OK] %ROOT%dist_win7\MetaManager_Win7.exe
popd
subst %MAP_DRIVE% /D
exit /b 0

:fail
echo [ERROR] MetaManager Windows 7 build failed.
popd
subst %MAP_DRIVE% /D
exit /b 1
