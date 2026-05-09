# modules/domain_intel.py — Domain & DNS Intelligence
import sys, os, socket, re
import requests
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

H = {"User-Agent": config.USER_AGENT}

def analyse_domain(domain: str) -> dict:
    domain = domain.strip().lower().replace("https://","").replace("http://","").split("/")[0]
    result = {
        "domain": domain, "whois": {}, "dns": {},
        "ssl_certs": [], "subdomains": [],
        "ip_addresses": [], "reverse_dns": [],
        "technologies": [], "error": ""
    }

    # 1. WHOIS
    try:
        import whois as pw
        w = pw.whois(domain)
        def s(v):
            if v is None: return ""
            if isinstance(v, list): v = v[0] if v else ""
            return str(v).strip()
        def d(v):
            if v is None: return ""
            if isinstance(v, list): v = v[0] if v else None
            if v is None: return ""
            try: return v.isoformat()
            except: return str(v).strip()
        def l(v):
            if not v: return []
            if isinstance(v, str): return [v.strip()]
            return [str(x).strip() for x in v if x]
        result["whois"] = {
            "registrar":       s(w.registrar),
            "creation_date":   d(w.creation_date),
            "expiration_date": d(w.expiration_date),
            "updated_date":    d(w.updated_date),
            "name_servers":    l(w.name_servers),
            "status":          l(w.status),
            "emails":          l(w.emails),
            "org":             s(w.org),
            "country":         s(w.country),
            "dnssec":          s(w.dnssec),
        }
    except Exception as e:
        result["whois"]["error"] = str(e)

    # 2. DNS Records via HackerTarget (free, no key)
    dns_types = {"A": "", "MX": "", "NS": "", "TXT": "", "AAAA": ""}
    for rtype in dns_types:
        try:
            r = requests.get(f"{config.HACKERTARGET_URL}/dnslookup/",
                             params={"q": domain, "type": rtype},
                             headers=H, timeout=config.REQUEST_TIMEOUT)
            if r.status_code == 200 and "error" not in r.text.lower():
                dns_types[rtype] = r.text.strip()
        except: pass
    result["dns"] = dns_types

    # 3. A records + IPs
    try:
        ips = socket.getaddrinfo(domain, None)
        result["ip_addresses"] = list({i[4][0] for i in ips})
    except: pass

    # 4. Subdomains via crt.sh (Certificate Transparency — 100% public)
    try:
        r = requests.get(f"{config.CRTSH_URL}/?q=%.{domain}&output=json",
                         headers=H, timeout=config.REQUEST_TIMEOUT)
        if r.status_code == 200:
            entries = r.json()
            subs = set()
            for e in entries:
                for name in e.get("name_value","").split("\n"):
                    name = name.strip().lower()
                    if name.endswith(domain) and name != domain:
                        subs.add(name)
            result["subdomains"] = sorted(list(subs))[:50]
            # Also extract SSL cert info
            seen = set()
            for e in entries[:20]:
                cn = e.get("common_name","")
                if cn and cn not in seen:
                    seen.add(cn)
                    result["ssl_certs"].append({
                        "common_name":  cn,
                        "issuer":       e.get("issuer_name",""),
                        "not_before":   e.get("not_before",""),
                        "not_after":    e.get("not_after",""),
                    })
    except: pass

    # 5. Reverse DNS for each IP
    for ip in result["ip_addresses"][:5]:
        try:
            rdns = socket.gethostbyaddr(ip)[0]
            result["reverse_dns"].append({"ip": ip, "rdns": rdns})
        except:
            result["reverse_dns"].append({"ip": ip, "rdns": ""})

    # 6. Zone transfer attempt (educational — almost always blocked)
    result["zone_transfer"] = _zone_transfer(domain, result["whois"].get("name_servers",[]))

    # 7. HTTP headers (tech fingerprinting)
    result["http_headers"] = _fetch_headers(domain)

    return result

def _zone_transfer(domain, nameservers):
    """Attempt AXFR — almost always refused, but educational to show."""
    try:
        import dns.resolver, dns.zone, dns.query
        for ns in (nameservers or [])[:2]:
            try:
                z = dns.zone.from_xfr(dns.query.xfr(ns, domain, timeout=5))
                return {"allowed": True, "records": [str(n) for n in z.nodes.keys()][:20]}
            except: pass
    except ImportError:
        pass
    return {"allowed": False, "records": []}

def _fetch_headers(domain):
    headers_info = {}
    for scheme in ["https", "http"]:
        try:
            r = requests.get(f"{scheme}://{domain}", headers=H,
                             timeout=8, allow_redirects=True, stream=True)
            interesting = ["server","x-powered-by","x-frame-options","content-security-policy",
                           "strict-transport-security","x-content-type-options",
                           "x-xss-protection","set-cookie","via","cf-ray","x-cache"]
            for h in interesting:
                if h in r.headers:
                    headers_info[h] = r.headers[h]
            headers_info["status_code"]    = r.status_code
            headers_info["final_url"]      = r.url
            headers_info["ssl"]            = scheme == "https"
            break
        except: pass
    return headers_info
