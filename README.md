# NetAPI plugin for Hermes

Domain and IP data from [NetAPI](https://netapi.com/) as Hermes tools: is a domain or IP address on a compromised
list, is a domain on an adult website list, which domains containing a word were registered in the last days, how
popular a domain is, and figures on TLDs, registrars and DNS providers. With a free NetAPI account it adds domain
lookups and reverse IP lookups.

## Tools

| Tool | What it answers | Token |
|---|---|---|
| `netapi_check_compromised` | Is a domain or IP in the NetAPI compromised feed (phishing, sinkholed malware domains, attacking IPs): listed now or earlier, dates, reason | no |
| `netapi_check_adult` | Is a domain on the NetAPI adult website lists (strict or extended) | no |
| `netapi_search_new_domains` | Domains registered in the last 1-7 days that contain or start with a string (brand monitoring, typosquatting) | no |
| `netapi_domain_rank` | Position of a domain in the NetAPI Top 1M and inside its TLD | no |
| `netapi_top_1m` | A slice of the NetAPI Top 1M by rank | no |
| `netapi_top_websites` | The most visited websites of a country | no |
| `netapi_tld_stats` | Size, growth, new and deleted domains, abuse rate, registry and RDAP server of a TLD | no |
| `netapi_list_zones` | All TLDs with their size and daily new / deleted counts | no |
| `netapi_registrar_info` | Size, rank and abuse rate of a registrar | no |
| `netapi_dns_provider_info` | Domains, market share and trend of a DNS provider | no |
| `netapi_lookup_domain` | Nameservers, host, IP, country, network, registration and expiry dates, registrar of a domain | yes |
| `netapi_lookup_ip` | Domains hosted on an IPv4 address (reverse IP) | yes |
| `netapi_account_info` | Plan and limits of the account behind the token | yes |

Without a token the free tools work with the anonymous limits of the [NetAPI JSON API](https://netapi.com/help/api/),
per IP address:

| Tools | Per minute | Per day |
|---|---|---|
| `netapi_check_compromised`, `netapi_check_adult`, `netapi_domain_rank`, `netapi_list_zones` | 30 | 1,000 |
| `netapi_top_1m`, `netapi_top_websites` | 10 | 200 |
| `netapi_tld_stats`, `netapi_registrar_info`, `netapi_dns_provider_info` | 10 | 20 |
| `netapi_search_new_domains` | 6 | 50 |

A free account gives a token that raises them (60 a minute; 5,000 checks, 1,000 list calls, 50 statistics calls and
100 searches a day) and enables the two lookups (50 a day). Paid plans raise them further; `netapi_account_info`
shows the limits of the token.

## Install

```bash
hermes plugins install coderockers/hermes-plugin-netapi
```

The token is optional. To add one:

```bash
hermes plugins config netapi
```

It is stored by Hermes as `NETAPI_API_TOKEN` and read through Hermes's secret store; the plugin never reads files.

## What the plugin does on your machine

- A tool call sends one HTTPS GET request to `https://netapi.com/api-json/` with the tool's arguments (a domain, an
  IP address, a search string). The three token tools send nothing while no token is set. NetAPI logs API requests with the client IP address to apply rate limits; see the
  [privacy policy](https://netapi.com/privacy/).
- When a token is set, it is sent in the `Authorization` header of those requests and nowhere else.
- No other network calls, no files read or written, no shell commands, no background processes, no telemetry.
- Standard library only, no Python dependencies.

## License

MIT
