"""Tool handlers: each one is one call of the NetAPI JSON API and returns its answer as a JSON string."""

import functools
import json

from . import api


def _error(code, message):
    return json.dumps({"error": {"code": code, "message": message}})


def _safe(handler):
    """Handlers never raise: bad arguments and unexpected errors become an error answer."""
    @functools.wraps(handler)
    def wrapper(args, **kwargs):
        if not isinstance(args, dict):
            args = {}
        try:
            return handler(args, **kwargs)
        except api.SecretUnavailable as e:
            return _error("secret_unavailable", str(e))
        except Exception as e:
            return _error("plugin_error", str(e))
    return wrapper


def _required(args, name):
    value = args.get(name)
    if value is None or (isinstance(value, str) and not value.strip()):
        raise ValueError(f"missing required argument: {name}")
    return value.strip() if isinstance(value, str) else value


def _flag(value):
    """true / false from a JSON bool, a number or a string such as "false" or "0"; None when not given."""
    if value is None or value == "":
        return None
    if isinstance(value, str):
        return value.strip().lower() not in ("0", "false", "no", "off")
    return bool(value)


def _answer(method, params):
    return json.dumps(api.call(method, params), ensure_ascii=False)


def _no_token():
    return _error("token_required", "This tool needs a NetAPI API token. A free account at https://netapi.com/ gives "
                  "one; set it with: hermes plugins config netapi")


@_safe
def check_compromised(args, **kwargs):
    return _answer("compromised-check", {"value": _required(args, "value")})


@_safe
def check_adult(args, **kwargs):
    data = api.call("adult-check", {"value": _required(args, "value")})
    # one domain per call: the answer keeps the list page but not the direct links to the list files
    lists = data.get("lists") if isinstance(data, dict) else None
    if isinstance(lists, dict):
        lists.pop("strict", None)
        lists.pop("extended", None)
    return json.dumps(data, ensure_ascii=False)


@_safe
def search_new_domains(args, **kwargs):
    return _answer("search-new", {"q": _required(args, "query"), "days": args.get("days"), "tld": args.get("tld"),
                                  "match": args.get("match"), "limit": args.get("limit")})


@_safe
def domain_rank(args, **kwargs):
    return _answer("domain-rank", {"domain": _required(args, "domain")})


@_safe
def top_1m(args, **kwargs):
    return _answer("top-1m", {"limit": args.get("limit"), "offset": args.get("offset")})


@_safe
def top_websites(args, **kwargs):
    if not args.get("country") and not args.get("tld"):
        raise ValueError("pass country or tld")
    return _answer("top-websites", {"country": args.get("country"), "tld": args.get("tld"),
                                    "limit": args.get("limit"), "offset": args.get("offset")})


@_safe
def tld_stats(args, **kwargs):
    return _answer("tld-stats", {"tld": _required(args, "tld")})


@_safe
def list_zones(args, **kwargs):
    return _answer("zones", {"min_domains": args.get("min_domains"), "cctld": _flag(args.get("cctld"))})


@_safe
def registrar_info(args, **kwargs):
    return _answer("registrar-info", {"q": _required(args, "query")})


@_safe
def dns_provider_info(args, **kwargs):
    return _answer("dns-provider-info", {"q": _required(args, "query")})


@_safe
def lookup_domain(args, **kwargs):
    domain = _required(args, "domain")
    if not api.token():
        return _no_token()
    return _answer("lookup-domain", {"domain": domain})


@_safe
def lookup_ip(args, **kwargs):
    ip = _required(args, "ip")
    if not api.token():
        return _no_token()
    limit = args.get("limit")
    return _answer("lookup-ip", {"ip": ip, "limit": 25 if limit is None or limit == "" else limit, "page": args.get("page")})


@_safe
def account_info(args, **kwargs):
    if not api.token():
        return _no_token()
    return _answer("me", {})
