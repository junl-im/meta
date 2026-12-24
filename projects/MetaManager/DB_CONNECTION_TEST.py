# -*- coding: utf-8 -*-
"""MetaManager 빌드 전 Firebird 2.5 접속 확인용 독립 테스트입니다."""
import os
import sys
import re
import socket
import threading
import unicodedata
import firebirdsql as fb

_CONNECT_LOCK = threading.RLock()
_IDENTITY_KEYS = ("USERNAME", "USER", "LOGNAME", "COMPUTERNAME", "HOSTNAME")


def ascii_safe(value, fallback, max_length=80):
    try:
        value = unicodedata.normalize("NFKD", str(value or ""))
    except Exception:
        value = str(value or "")
    value = value.encode("ascii", errors="ignore").decode("ascii")
    value = re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("._-")
    return (value or fallback)[:max_length]


def connect_ascii_safe(**kwargs):
    with _CONNECT_LOCK:
        old_env = {key: os.environ.get(key) for key in _IDENTITY_KEYS}
        had_argv0 = bool(sys.argv)
        old_argv0 = sys.argv[0] if had_argv0 else None
        try:
            user = old_env.get("USERNAME") or old_env.get("USER") or old_env.get("LOGNAME")
            host = old_env.get("COMPUTERNAME") or old_env.get("HOSTNAME")
            if not host:
                try:
                    host = socket.gethostname()
                except Exception:
                    host = ""
            user = ascii_safe(user, "MPOS_User", 63)
            host = ascii_safe(host, "MPOS-PC", 63)
            for key in ("USERNAME", "USER", "LOGNAME"):
                os.environ[key] = user
            for key in ("COMPUTERNAME", "HOSTNAME"):
                os.environ[key] = host
            if had_argv0:
                name = str(old_argv0 or "").replace("\\", "/").rsplit("/", 1)[-1]
                sys.argv[0] = ascii_safe(name, "MetaManager.exe", 120)
            return fb.connect(**kwargs)
        finally:
            if had_argv0:
                sys.argv[0] = old_argv0
            for key, value in old_env.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value


def read_lines(path):
    for encoding in ("utf-8", "cp949"):
        try:
            with open(path, "r", encoding=encoding) as handle:
                return handle.readlines()
        except UnicodeDecodeError:
            continue
        except OSError:
            return []
    return []


def find_alias_path():
    bases = [
        r"C:\Program Files\Firebird\Firebird_2_5",
        r"C:\Program Files (x86)\Firebird\Firebird_2_5",
    ]
    for env_name in ("ProgramW6432", "ProgramFiles", "ProgramFiles(x86)"):
        value = os.environ.get(env_name)
        if value:
            bases.append(os.path.join(value, "Firebird", "Firebird_2_5"))

    seen = set()
    for base in bases:
        base = os.path.normpath(base)
        if base.lower() in seen:
            continue
        seen.add(base.lower())
        aliases = os.path.join(base, "aliases.conf")
        for line in read_lines(aliases):
            raw = line.strip()
            if not raw or raw.startswith(("#", ";")) or "=" not in raw:
                continue
            name, value = raw.split("=", 1)
            if name.strip().upper() != "MPOS_SVR":
                continue
            value = value.strip().strip('"').strip("'")
            if value and not os.path.isabs(value):
                value = os.path.normpath(os.path.join(base, value))
            return value or None
    return None


def safe_error(exc):
    text = str(exc)
    for value in ("masterkey", "SYSDBA"):
        text = text.replace(value, "******").replace(value.lower(), "******")
    return text


def main():
    print("Python:", sys.version)
    print("Pointer size:", 8 * __import__("struct").calcsize("P"), "bit")
    try:
        import importlib.metadata as metadata
        print("firebirdsql:", metadata.version("firebirdsql"))
    except Exception:
        print("firebirdsql: version check unavailable")

    db_path = find_alias_path()
    attempts = [
        ("127.0.0.1 + MPOS_SVR", "127.0.0.1", "MPOS_SVR"),
        ("localhost + MPOS_SVR", "localhost", "MPOS_SVR"),
    ]
    if db_path:
        attempts.extend([
            ("127.0.0.1 + aliases.conf path", "127.0.0.1", db_path),
            ("localhost + aliases.conf path", "localhost", db_path),
        ])
        print("aliases.conf DB path:", db_path)
    else:
        print("aliases.conf MPOS_SVR path: not found")

    for label, host, database in attempts:
        con = None
        try:
            print("Trying:", label)
            con = connect_ascii_safe(
                host=host,
                port=3050,
                database=database,
                user="SYSDBA",
                password="masterkey",
                charset="WIN1252",
            )
            cur = con.cursor()
            cur.execute("SELECT CURRENT_TIMESTAMP FROM RDB$DATABASE")
            print("SUCCESS:", label, cur.fetchone())
            return 0
        except Exception as exc:
            print("FAILED:", label, safe_error(exc))
        finally:
            try:
                if con:
                    con.close()
            except Exception:
                pass

    print("All connection methods failed.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
