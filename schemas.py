"""Tool schemas: what the model reads to decide when to call a NetAPI tool."""


def _tool(name, description, properties=None, required=None):
    return {"name": name, "description": description,
            "parameters": {"type": "object", "properties": properties or {}, "required": required or []}}


CHECK_COMPROMISED = _tool(
    "netapi_check_compromised",
    "Is a domain name or IP address in the NetAPI compromised feed (phishing, sinkholed malware domains, attacking IPs)? "
    "Returns whether a domain is in the current list, an IP was seen in the last 48 hours (listed_now), or was listed "
    "earlier (listed_ever, an IP within the last 30 days), first and last seen dates, the block reason, the threat type of "
    "a domain and its registrar. Subdomains are matched against their parent domains too. Free, no account needed.",
    {"value": {"type": "string", "minLength": 1, "maxLength": 255, "description": "Domain name (example.com, also a URL or host name) or an IPv4 / IPv6 address"}},
    ["value"])

CHECK_ADULT = _tool(
    "netapi_check_adult",
    "Content filtering: is a domain on the NetAPI lists of adult websites (used by DNS blockers, routers, parental control "
    "and school or office networks)? Returns listed (true / false), the list (strict = strong evidence, safe to block "
    "without a review, or extended = the broader, less certain part; extended contains strict) and the matched name "
    "(a subdomain is matched by its parent domain). Domain names only, no IP addresses. Free, no account needed.",
    {"value": {"type": "string", "minLength": 3, "maxLength": 255, "description": "Domain or host name, e.g. example.com (also a URL)"}},
    ["value"])

SEARCH_NEW_DOMAINS = _tool(
    "netapi_search_new_domains",
    "Find domain names registered in the last 1-7 days that contain (or start with) a string: brand monitoring, "
    "typosquatting, phishing campaigns, keyword trends. Covers every TLD NetAPI updates daily (.com, .net, .org, .ru, .fr, "
    ".ch and 1,100+ more). Free with limits: up to 100 results per call without a token, 500 with a free account.",
    {"query": {"type": "string", "minLength": 4, "maxLength": 100, "description": "Text to look for in the domain name (letters, digits, dots, hyphens; at least 4 characters)"},
     "days": {"type": "integer", "minimum": 1, "maximum": 7, "description": "How many days back, 1-7 (default 1 = the latest daily list)"},
     "tld": {"type": "string", "maxLength": 100, "description": "Limit to one TLD, e.g. com"},
     "match": {"type": "string", "enum": ["contains", "starts"], "description": "contains (default) or starts (the domain name starts with the query)"},
     "limit": {"type": "integer", "minimum": 1, "maximum": 5000, "description": "Maximum results (default 50; the cap depends on the access level)"}},
    ["query"])

DOMAIN_RANK = _tool(
    "netapi_domain_rank",
    "Position of a domain in the NetAPI Top 1 Million most popular domains (1 = most popular) and its rank inside its own "
    "TLD. Rebuilt daily from link-graph and traffic signals. Free.",
    {"domain": {"type": "string", "minLength": 3, "maxLength": 255, "description": "Domain name, e.g. github.com"}},
    ["domain"])

TOP_1M = _tool(
    "netapi_top_1m",
    "A slice of the NetAPI Top 1 Million most popular domains, ordered by rank. The complete list is a free daily CSV "
    "(https://netapi.com/netapi_top1mln.csv, CC BY 4.0). Free.",
    {"limit": {"type": "integer", "minimum": 1, "maximum": 1000, "description": "Rows to return (default 10, max 100 without a token)"},
     "offset": {"type": "integer", "minimum": 0, "maximum": 999999, "description": "Rank to start after (default 0)"}})

TOP_WEBSITES = _tool(
    "netapi_top_websites",
    "Popular websites in one country: up to 1,000 domains used by visitors in that country, ranked by NetAPI, with their "
    "position in the NetAPI Top 1M. The list covers every domain zone, not only the country TLD. Use offset / limit to page. "
    "The answer links a free CSV of the whole list. Pass country, or tld with a two-letter country code. Free.",
    {"country": {"type": "string", "minLength": 2, "maxLength": 100, "description": "Country name in English (also German, French, Spanish) or a two-letter code, e.g. Germany, DE"},
     "tld": {"type": "string", "minLength": 1, "maxLength": 100, "description": "Two-letter country code TLD, e.g. de"},
     "limit": {"type": "integer", "minimum": 1, "maximum": 1000, "description": "Rows to return (default 10, max 100 without a token)"},
     "offset": {"type": "integer", "minimum": 0, "maximum": 999, "description": "Rows to skip (default 0)"}})

TLD_STATS = _tool(
    "netapi_tld_stats",
    "Everything NetAPI knows about one TLD: registry, number of active domains, new and deleted domains in the last 24 "
    "hours, growth over 7 / 30 / 90 / 365 days, rank among all zones, compromised domains and abuse rate, presence in the "
    "Top 1M, registry policies and RDAP server. Free.",
    {"tld": {"type": "string", "minLength": 1, "maxLength": 100, "description": "TLD without the dot, e.g. com, de, xn--p1ai"}},
    ["tld"])

LIST_ZONES = _tool(
    "netapi_list_zones",
    "Every TLD NetAPI tracks with its active domains, new and deleted domains in the last 24 hours, whether it is a ccTLD "
    "and whether it is updated daily. Filter by minimum size or ccTLD / gTLD. Free.",
    {"min_domains": {"type": "integer", "minimum": 0, "description": "Only zones with at least this many active domains"},
     "cctld": {"type": "boolean", "description": "true = country-code zones only, false = generic zones only"}})

REGISTRAR_INFO = _tool(
    "netapi_registrar_info",
    "Size, rank and abuse figures of a domain registrar: number of domains, rank by size, compromised domains and abuse "
    "rate versus the overall rate. Matches by brand (GoDaddy), legal name or numeric id. Free.",
    {"query": {"type": "string", "minLength": 1, "maxLength": 100, "description": "Registrar name, brand or id, e.g. Namecheap"}},
    ["query"])

DNS_PROVIDER_INFO = _tool(
    "netapi_dns_provider_info",
    "Number of domains using a DNS (nameserver) provider, its market share and rank, share change over 30 days and one "
    "year. Matches by alias (cloudflare), name or nameserver root (awsdns). Free.",
    {"query": {"type": "string", "minLength": 1, "maxLength": 100, "description": "Provider alias, name or nameserver root, e.g. cloudflare"}},
    ["query"])

LOOKUP_DOMAIN = _tool(
    "netapi_lookup_domain",
    "Domain lookup from the NetAPI dataset: nameservers and their DNS provider, host name, server IP with its country and "
    "network (AS), the number of domains on the same IP, registration and expiration dates, the registrar, the Top 1M rank "
    "and whether the domain is on the NetAPI adult lists. Needs a NetAPI token (a free account gives 50 lookups a day).",
    {"domain": {"type": "string", "minLength": 3, "maxLength": 200, "description": "Domain name, e.g. example.com"}},
    ["domain"])

LOOKUP_IP = _tool(
    "netapi_lookup_ip",
    "Reverse IP lookup: domains hosted on an IPv4 address, most popular first, with host name, nameservers, registrar, "
    "dates, Top 1M rank and whether each domain is in the compromised feed, plus the total, the network (AS), the country "
    "and the /24 of the address. Up to 100 per call (default 25), paged over the first 1,000 domains (the first 100 on a "
    "free account). Needs a NetAPI token (a free account gives 50 lookups a day, a plan raises the limits).",
    {"ip": {"type": "string", "minLength": 7, "maxLength": 45, "description": "IPv4 address"},
     "limit": {"type": "integer", "minimum": 1, "maximum": 100, "description": "Domains to return (default 25, max 100)"},
     "page": {"type": "integer", "minimum": 1, "description": "Page of limit domains, from 1"}},
    ["ip"])

ACCOUNT_INFO = _tool(
    "netapi_account_info",
    "The NetAPI account behind the configured token: plan, expiry date and the request limits that apply. Needs a token.")
