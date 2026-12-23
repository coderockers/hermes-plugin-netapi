"""Thin client for the NetAPI JSON API (https://netapi.com/api-json/). Standard library only."""

import json
import urllib.error
import urllib.parse
import urllib.request

API_URL = "https://netapi.com/api-json/"
USER_AGENT = "hermes-netapi/1.0.0 (+https://github.com/coderockers/hermes-plugin-netapi)"
TIMEOUT = 30
TOKEN_ENV = "NETAPI_API_TOKEN"


class SecretUnavailable(Exception):
    """Hermes's secret store could not be read: never fall back to an anonymous call silently."""


def token() -> str:
    """The user's NetAPI token from Hermes's secret store, or '' when none is set (catalog rule 11: never read files)."""
    try:
        from agent.secret_scope import get_secret
        value = get_secret(TOKEN_ENV)
    except Exception as e:
        raise SecretUnavailable(f"could not read {TOKEN_ENV} from the Hermes secret store ({e})") from e
    return value.strip() if isinstance(value, str) else ""


def _strip_plans(value):
    """API answers to agents carry no purchase links: drop the "plans" keys (same as the NetAPI MCP server)."""
    if isinstance(value, list):
        return [_strip_plans(v) for v in value]
    if isinstance(value, dict):
        return {k: _strip_plans(v) for k, v in value.items() if k != "plans"}
    return value


def call(method: str, params: dict) -> dict:
    """One GET request to the JSON API. Returns the parsed answer, or {"error": {...}} on any failure."""
    query = {"method": method}
    for key, val in params.items():
        if val is None or val == "":
            continue
        query[key] = ("1" if val else "0") if isinstance(val, bool) else str(val)
    req = urllib.request.Request(API_URL + "?" + urllib.parse.urlencode(query),
                                 headers={"Accept": "application/json", "User-Agent": USER_AGENT})
    tok = token()
    if tok:
        # not repeated on a redirect, so the token never reaches another host
        req.add_unredirected_header("Authorization", "Bearer " + tok)
    status = 200
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            body = resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        # 4xx / 5xx: the API answers with a JSON error object (invalid token, rate limit, ...)
        status = e.code
        with e:
            body = e.read().decode("utf-8", "replace")
    except Exception as e:  # network error, timeout
        return {"error": {"code": "unavailable", "message": f"NetAPI did not answer ({e}). Try again in a moment."}}
    try:
        data = json.loads(body)
    except ValueError:
        return {"error": {"code": "bad_response", "message": f"Unexpected answer from the NetAPI API (HTTP {status}).",
                          "body": body[:300]}}
    if status >= 400 and not (isinstance(data, dict) and "error" in data):
        data = {"error": {"code": "http_error", "message": f"NetAPI answered HTTP {status}."}, "body": data}
    return _strip_plans(data)
