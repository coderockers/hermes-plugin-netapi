"""NetAPI plugin for Hermes: domain and IP data from https://netapi.com/ through its JSON API."""

from . import schemas, tools

_TOOLS = [
    (schemas.CHECK_COMPROMISED, tools.check_compromised),
    (schemas.CHECK_ADULT, tools.check_adult),
    (schemas.SEARCH_NEW_DOMAINS, tools.search_new_domains),
    (schemas.DOMAIN_RANK, tools.domain_rank),
    (schemas.TOP_1M, tools.top_1m),
    (schemas.TOP_WEBSITES, tools.top_websites),
    (schemas.TLD_STATS, tools.tld_stats),
    (schemas.LIST_ZONES, tools.list_zones),
    (schemas.REGISTRAR_INFO, tools.registrar_info),
    (schemas.DNS_PROVIDER_INFO, tools.dns_provider_info),
    (schemas.LOOKUP_DOMAIN, tools.lookup_domain),
    (schemas.LOOKUP_IP, tools.lookup_ip),
    (schemas.ACCOUNT_INFO, tools.account_info),
]


def register(ctx):
    for schema, handler in _TOOLS:
        ctx.register_tool(name=schema["name"], toolset="netapi", schema=schema, handler=handler)
