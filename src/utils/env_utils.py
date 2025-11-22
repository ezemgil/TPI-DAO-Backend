from __future__ import annotations

import os
from typing import Any, Callable, Optional

try:
    from dotenv import load_dotenv as _load_dotenv
except Exception:
    _load_dotenv = None


def load_env(path: str = ".env", override: bool = False) -> None:
    if _load_dotenv is not None:
        _load_dotenv(dotenv_path=path, override=override)
        return

    if not os.path.exists(path):
        return

    with open(path, "r", encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if override or key not in os.environ:
                os.environ[key] = val


def get_env(key: str, default: Optional[Any] = None, cast: Optional[Callable[[str], Any]] = None) -> Any:
    val = os.getenv(key, None)
    if val is None:
        return default
    if cast is None:
        return val
    try:
        return cast(val)
    except Exception:
        return default


__all__ = ["load_env", "get_env"]
