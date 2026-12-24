"""Targeted Firebird 2.5 service status and user-triggered forced restart."""

import ctypes
import os
import subprocess
import time
from ctypes import wintypes


SERVER = "FirebirdServerDefaultInstance"
GUARDIAN = "FirebirdGuardianDefaultInstance"
SERVICE_IMAGES = {SERVER: "fbserver.exe", GUARDIAN: "fbguard.exe"}


class ServiceError(RuntimeError):
    pass


def is_windows_admin():
    if os.name != "nt":
        return False
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except (AttributeError, OSError):
        return False


class _SERVICE_STATUS_PROCESS(ctypes.Structure):
    _fields_ = [(name, wintypes.DWORD) for name in (
        "dwServiceType", "dwCurrentState", "dwControlsAccepted",
        "dwWin32ExitCode", "dwServiceSpecificExitCode", "dwCheckPoint",
        "dwWaitHint", "dwProcessId", "dwServiceFlags")]


def query_service(name):
    """Use Windows Service API so Korean/English sc output needs no parsing."""
    if os.name != "nt":
        return {"installed": False, "state": "UNKNOWN", "pid": 0}
    api = ctypes.WinDLL("Advapi32", use_last_error=True)
    api.OpenSCManagerW.argtypes = (wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD)
    api.OpenSCManagerW.restype = wintypes.HANDLE
    api.OpenServiceW.argtypes = (wintypes.HANDLE, wintypes.LPCWSTR, wintypes.DWORD)
    api.OpenServiceW.restype = wintypes.HANDLE
    api.QueryServiceStatusEx.argtypes = (wintypes.HANDLE, wintypes.DWORD,
                                        ctypes.c_void_p, wintypes.DWORD,
                                        ctypes.POINTER(wintypes.DWORD))
    api.QueryServiceStatusEx.restype = wintypes.BOOL
    api.CloseServiceHandle.argtypes = (wintypes.HANDLE,)
    api.CloseServiceHandle.restype = wintypes.BOOL
    scm = api.OpenSCManagerW(None, None, 0x0001)
    if not scm:
        return {"installed": False, "state": "UNKNOWN", "pid": 0,
                "error": ctypes.get_last_error()}
    try:
        service = api.OpenServiceW(scm, name, 0x0004)
        if not service:
            return {"installed": False, "state": "UNKNOWN", "pid": 0,
                    "error": ctypes.get_last_error()}
        try:
            status = _SERVICE_STATUS_PROCESS()
            needed = wintypes.DWORD(0)
            ok = api.QueryServiceStatusEx(service, 0, ctypes.byref(status),
                                          ctypes.sizeof(status), ctypes.byref(needed))
            if not ok:
                return {"installed": True, "state": "UNKNOWN", "pid": 0,
                        "error": ctypes.get_last_error()}
            states = {1: "STOPPED", 2: "START_PENDING", 3: "STOP_PENDING",
                      4: "RUNNING", 5: "CONTINUE_PENDING", 6: "PAUSE_PENDING",
                      7: "PAUSED"}
            return {"installed": True,
                    "state": states.get(status.dwCurrentState, "UNKNOWN"),
                    "pid": int(status.dwProcessId)}
        finally:
            api.CloseServiceHandle(service)
    finally:
        api.CloseServiceHandle(scm)


def run_command(args, timeout=30):
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        result = subprocess.run(args, capture_output=True, timeout=timeout,
                                creationflags=flags, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ServiceError("서비스 명령 실행 실패: {}".format(exc))
    data = (result.stdout or b"") + (result.stderr or b"")
    return result.returncode, data.decode("cp949", errors="replace")[-600:]


def process_running(name):
    try:
        code, output = run_command(["tasklist.exe", "/FI", "IMAGENAME eq " + name,
                                    "/FO", "CSV", "/NH"])
    except ServiceError:
        return None
    if code != 0:
        return None
    return ('"' + name.lower() + '"') in output.lower()


def get_snapshot():
    return {"services": {SERVER: query_service(SERVER), GUARDIAN: query_service(GUARDIAN)},
            "processes": {"fbserver.exe": process_running("fbserver.exe"),
                          "fbguard.exe": process_running("fbguard.exe")}}


def _wait_for(name, target, seconds=12, on_snapshot=None):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if on_snapshot:
            on_snapshot(get_snapshot())
        if query_service(name)["state"] == target:
            return True
        time.sleep(0.5)
    return query_service(name)["state"] == target


def _pid_matches_image(pid, expected_image):
    code, output = run_command(["tasklist.exe", "/FI", "PID eq " + str(pid),
                                "/FO", "CSV", "/NH"])
    return code == 0 and ('"' + expected_image.lower() + '"') in output.lower()


def force_restart(notify=None, on_snapshot=None):
    """Stop known services, kill only their verified PIDs if needed, start again."""
    if not is_windows_admin():
        raise ServiceError("Windows 관리자 권한이 필요합니다. EXE를 관리자 권한으로 실행하세요.")
    report = notify or (lambda message: None)
    publish = on_snapshot or (lambda snapshot: None)
    before = {name: query_service(name) for name in (GUARDIAN, SERVER)}
    if not any(item["installed"] for item in before.values()):
        raise ServiceError("Firebird Server/Guardian 서비스를 찾지 못했습니다.")
    publish(get_snapshot())
    for name in (GUARDIAN, SERVER):
        if not before[name]["installed"]:
            continue
        if query_service(name)["state"] != "STOPPED":
            report(name + " 중지 요청")
            code, output = run_command(["sc.exe", "stop", name])
            if code != 0:
                report(name + " 중지 요청 결과: " + output[:180])
        if _wait_for(name, "STOPPED", 6, publish):
            publish(get_snapshot())
            continue
        current = query_service(name)
        pid = current["pid"]
        if pid <= 0 or not _pid_matches_image(pid, SERVICE_IMAGES[name]):
            raise ServiceError(name + "의 실행 PID를 확인할 수 없어 강제 종료를 중단했습니다.")
        report("{} PID {} 강제 종료".format(name, pid))
        code, output = run_command(["taskkill.exe", "/PID", str(pid), "/F", "/T"])
        if code != 0 or not _wait_for(name, "STOPPED", 6, publish):
            raise ServiceError(name + " 강제 종료 실패: " + output[:180])
        publish(get_snapshot())
    for name in (GUARDIAN, SERVER):
        if not before[name]["installed"]:
            continue
        current_state = query_service(name)["state"]
        if current_state == "RUNNING":
            continue
        if current_state == "START_PENDING":
            report(name + " 시작 진행 중")
            if not _wait_for(name, "RUNNING", 15, publish):
                raise ServiceError(name + "가 실행 상태로 전환되지 않았습니다.")
            publish(get_snapshot())
            continue
        report(name + " 시작 요청")
        code, output = run_command(["sc.exe", "start", name])
        if code != 0 and query_service(name)["state"] != "RUNNING":
            raise ServiceError(name + " 시작 실패: " + output[:180])
        if not _wait_for(name, "RUNNING", 15, publish):
            raise ServiceError(name + "가 실행 상태로 전환되지 않았습니다.")
        publish(get_snapshot())
    after = get_snapshot()
    for name in (GUARDIAN, SERVER):
        if after["services"][name]["installed"]:
            if after["services"][name]["state"] != "RUNNING":
                raise ServiceError(name + " 서비스가 실행 상태가 아닙니다.")
            if not after["processes"][SERVICE_IMAGES[name]]:
                raise ServiceError(SERVICE_IMAGES[name] + " 프로세스가 실행 중이 아닙니다.")
    return after
