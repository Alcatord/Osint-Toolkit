# =============================================================================
# config.py — CyberOSINT Toolkit v1.0
# All sources used are FREE and require NO paid API keys by default.
# Optional keys improve results but are never required.
# =============================================================================

# ── Optional API keys (all have free tiers / no key needed) ─────────────────
HIBP_API_KEY   = ""          # https://haveibeenpwned.com/API/Key (~$3.5/mo)
GITHUB_TOKEN   = ""          # https://github.com/settings/tokens (free)
HUNTER_API_KEY = ""          # https://hunter.io (free tier available)
SHODAN_API_KEY = ""          # https://shodan.io (free tier available)
VIRUSTOTAL_KEY = ""          # https://virustotal.com (free tier available)
ABUSEIPDB_KEY  = ""          # https://abuseipdb.com (free tier available)

# ── Free public APIs (no key required) ──────────────────────────────────────
IPINFO_URL     = "https://ipinfo.io"            # IP geolocation (free, no key)
IPAPI_URL      = "https://ip-api.com/json"      # IP details (free)
IPWHO_URL      = "https://ipwho.is"             # IP whois (free)
BGPVIEW_URL    = "https://api.bgpview.io"       # ASN / BGP data (free)
HACKERTARGET_URL = "https://api.hackertarget.com"  # DNS tools (free)
CRTSH_URL      = "https://crt.sh"               # Certificate transparency (free)
URLSCAN_URL    = "https://urlscan.io/api/v1"    # URL scan (free)
VIRUSTOTAL_URL = "https://www.virustotal.com/vtapi/v2"

# ── HTTP ─────────────────────────────────────────────────────────────────────
REQUEST_TIMEOUT = 12
USER_AGENT      = "CyberOSINT-Toolkit/1.0 (Security Research)"

# ── Web UI ───────────────────────────────────────────────────────────────────
UI_HOST = "127.0.0.1"
UI_PORT = 7000
