import time

import httpx

from ping.security import is_safe_url


def check_url(url: str) -> dict:
    result = {"ok": False, "status_code": None, "response_ms": None, "error": None}

    if not is_safe_url(url):
        result["error"] = "UnsafeURL"
        return result

    start = time.perf_counter()
    try:
        with httpx.stream("GET", url, timeout=10, follow_redirects=False) as response:
            result["status_code"] = response.status_code
            result["ok"] = response.is_success
            result["response_ms"] = int((time.perf_counter() - start) * 1000)
    except httpx.HTTPError as error:
        result["error"] = type(error).__name__

    return result