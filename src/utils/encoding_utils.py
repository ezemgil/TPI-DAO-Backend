from typing import Optional


def read_text_file(path: str, encoding: str = "utf-8") -> str:
    with open(path, "r", encoding=encoding, errors="strict") as fh:
        return fh.read()


def try_read_with_fallback(path: str, primary: str = "utf-8", fallback: Optional[str] = None) -> str:
    try:
        return read_text_file(path, encoding=primary)
    except Exception:
        if fallback:
            return read_text_file(path, encoding=fallback)
        raise
