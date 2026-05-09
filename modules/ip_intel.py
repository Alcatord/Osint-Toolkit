# modules/ip_intel.py — IP Intelligence (free public APIs only)
import sys, os, socket, re
import requests
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

H = {"User-Agent": config.USER_AGENT}

def analyse_ip(ip: str) -> dict:
    result = {
        "ip": ip, "valid": False, "is_private": False,
        "geolocation": {}, "isp_info": {}, "asn_info": {},
        "rdns": "", "abuse_score": -1,
        "open_ports_hint": [], "error": ""
    }
    if not _valid_ip(ip):
        result["error"] = "Invalid IP address format"; return result
    result["valid"] = True
    result["is_private"] = _is_private(ip)

    # 1. ipinfo.io (free, no key)
    try:
        r = requests.get(f"{config.IPINFO_URL}/{ip}/json", headers=H, timeout=config.REQUEST_TIMEOUT)
        if r.status_code == 200:
            d = r.json()
            result["geolocation"] = {
                "city":     d.get("city",""),
                "region":   d.get("region",""),
                "country":  d.get("country",""),
                "loc":      d.get("loc",""),
                "timezone": d.get("timezone",""),
                "postal":   d.get("postal",""),
            }
            result["isp_info"]["org"]      = d.get("org","")
            result["isp_info"]["hostname"] = d.get("hostname","")
    except: pass

    # 2. ip-api.com (free, no key, more details)
    try:
        r = requests.get(f"{config.IPAPI_URL}/{ip}",
                         params={"fields": "status,message,continent,continentCode,country,countryCode,region,regionName,city,district,zip,lat,lon,timezone,offset,currency,isp,org,as,asname,reverse,mobile,proxy,hosting,query"},
                         headers=H, timeout=config.REQUEST_TIMEOUT)
        if r.status_code == 200:
            d = r.json()
            if d.get("status") == "success":
                result["geolocation"].update({
                    "continent":  d.get("continent",""),
                    "country":    d.get("country",""),
                    "region":     d.get("regionName",""),
                    "city":       d.get("city",""),
                    "lat":        d.get("lat",""),
                    "lon":        d.get("lon",""),
                    "zip":        d.get("zip",""),
                    "timezone":   d.get("timezone",""),
                    "currency":   d.get("currency",""),
                })
                result["isp_info"].update({
                    "isp":     d.get("isp",""),
                    "org":     d.get("org",""),
                    "is_mobile":  d.get("mobile", False),
                    "is_proxy":   d.get("proxy", False),
                    "is_hosting": d.get("hosting", False),
                })
                result["asn_info"]["as"]     = d.get("as","")
                result["asn_info"]["asname"] = d.get("asname","")
                result["rdns"] = d.get("reverse","")
    except: pass

    # 3. BGPView ASN details (free, no key)
    asn = _extract_asn(result["asn_info"].get("as",""))
    if asn:
        try:
            r = requests.get(f"{config.BGPVIEW_URL}/asn/{asn}",
                             headers=H, timeout=config.REQUEST_TIMEOUT)
            if r.status_code == 200:
                d = r.json().get("data",{})
                result["asn_info"].update({
                    "asn":         asn,
                    "name":        d.get("name",""),
                    "description": d.get("description_short",""),
                    "country":     d.get("country_code",""),
                    "website":     d.get("website",""),
                    "email":       d.get("email_contacts",[]),
                    "abuse_email": d.get("abuse_contacts",[]),
                    "rir":         d.get("rir_allocation",{}).get("rir_name",""),
                    "allocated":   d.get("rir_allocation",{}).get("date_allocated",""),
                })
        except: pass

        # BGPView prefixes
        try:
            r = requests.get(f"{config.BGPVIEW_URL}/asn/{asn}/prefixes",
                             headers=H, timeout=config.REQUEST_TIMEOUT)
            if r.status_code == 200:
                prefixes = r.json().get("data",{}).get("ipv4_prefixes",[])
                result["asn_info"]["ipv4_prefixes"] = [p.get("prefix","") for p in prefixes[:10]]
        except: pass

    # 4. Reverse DNS
    if not result["rdns"]:
        result["rdns"] = _rdns(ip)

    # 5. AbuseIPDB (free tier, key optional)
    if config.ABUSEIPDB_KEY:
        try:
            r = requests.get("https://api.abuseipdb.com/api/v2/check",
                             headers={**H, "Key": config.ABUSEIPDB_KEY, "Accept": "application/json"},
                             params={"ipAddress": ip, "maxAgeInDays": 90},
                             timeout=config.REQUEST_TIMEOUT)
            if r.status_code == 200:
                d = r.json().get("data",{})
                result["abuse_score"] = d.get("abuseConfidenceScore", -1)
                result["abuse_reports"] = d.get("totalReports", 0)
                result["abuse_last"]    = d.get("lastReportedAt","")
        except: pass

    return result

def _valid_ip(ip):
    pat4 = r"^(\d{1,3}\.){3}\d{1,3}$"
    pat6 = r"^([0-9a-fA-F]{0,4}:){2,7}[0-9a-fA-F]{0,4}$"
    return bool(re.match(pat4, ip) or re.match(pat6, ip))

def _is_private(ip):
    private = [
        r"^10\.", r"^192\.168\.", r"^172\.(1[6-9]|2\d|3[01])\.",
        r"^127\.", r"^::1$", r"^fc", r"^fd"
    ]
    return any(re.match(p, ip) for p in private)

def _rdns(ip):
    try: return socket.gethostbyaddr(ip)[0]
    except: return ""

def _extract_asn(as_str):
    m = re.search(r"AS(\d+)", as_str or "")
    return m.group(1) if m else ""
