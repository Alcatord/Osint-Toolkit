# modules/url_intel.py — URL & Website Intelligence
import sys, os, re, socket
import requests
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

H = {"User-Agent": config.USER_AGENT}

def analyse_url(url: str) -> dict:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    result = {
        "url": url, "domain": "", "ip": "",
        "http_info": {}, "ssl_info": {}, "headers": {},
        "redirects": [], "technologies": [],
        "security_headers": {}, "error": ""
    }
    from urllib.parse import urlparse
    parsed = urlparse(url)
    result["domain"] = parsed.netloc

    # 1. IP resolve
    try:
        result["ip"] = socket.gethostbyname(parsed.netloc)
    except: pass

    # 2. HTTP request — follow redirects, capture chain
    try:
        session = requests.Session()
        r = session.get(url, headers={**H, "Accept": "text/html,*/*"},
                        timeout=config.REQUEST_TIMEOUT, allow_redirects=True, stream=True)
        # Redirect chain
        result["redirects"] = [{"url": resp.url, "status": resp.status_code}
                                for resp in r.history]
        result["http_info"] = {
            "final_url":    r.url,
            "status_code":  r.status_code,
            "content_type": r.headers.get("content-type",""),
            "content_length": r.headers.get("content-length",""),
            "encoding":     r.encoding or "",
        }
        # All headers
        result["headers"] = dict(r.headers)

        # Security headers analysis
        sec = {}
        checks = {
            "Strict-Transport-Security": "HSTS",
            "Content-Security-Policy":   "CSP",
            "X-Frame-Options":           "Clickjacking Protection",
            "X-Content-Type-Options":    "MIME Sniffing Protection",
            "X-XSS-Protection":          "XSS Protection",
            "Referrer-Policy":           "Referrer Policy",
            "Permissions-Policy":        "Permissions Policy",
        }
        for header, label in checks.items():
            if header in r.headers:
                sec[label] = {"present": True, "value": r.headers[header]}
            else:
                sec[label] = {"present": False, "value": ""}
        result["security_headers"] = sec
        result["security_score"] = _security_score(sec)

        # Technology fingerprinting from headers
        result["technologies"] = _detect_tech(r.headers, r.url)

        # SSL info
        if r.url.startswith("https://"):
            result["ssl_info"] = _ssl_info(parsed.netloc)

    except requests.exceptions.SSLError:
        result["ssl_info"] = {"error": "SSL certificate error"}
    except requests.exceptions.ConnectionError:
        result["error"] = "Connection refused / host unreachable"
    except Exception as e:
        result["error"] = str(e)

    # 3. urlscan.io (free, no key for search)
    result["urlscan"] = _urlscan_search(result["domain"])

    return result


def _security_score(sec: dict) -> dict:
    present = sum(1 for v in sec.values() if v["present"])
    total   = len(sec)
    pct     = round(present / total * 100)
    if pct >= 80:   grade = "A"
    elif pct >= 60: grade = "B"
    elif pct >= 40: grade = "C"
    elif pct >= 20: grade = "D"
    else:           grade = "F"
    return {"score": pct, "grade": grade,
            "present": present, "total": total}


def _detect_tech(headers, url: str) -> list:
    techs = []
    h = {k.lower(): v for k, v in headers.items()}

    rules = {
        "server": {
            "nginx":   "Nginx",  "apache":  "Apache",
            "iis":     "Microsoft IIS", "cloudflare": "Cloudflare",
            "lighttpd":"LightHTPD", "gunicorn": "Gunicorn",
            "caddy":   "Caddy",
        },
        "x-powered-by": {
            "php":     "PHP", "asp.net": "ASP.NET",
            "express": "Express.js", "next.js": "Next.js",
        },
        "via": {"varnish": "Varnish Cache"},
        "x-generator": {"wordpress": "WordPress", "drupal": "Drupal", "joomla": "Joomla"},
    }
    for header, mapping in rules.items():
        val = h.get(header, "").lower()
        for keyword, tech in mapping.items():
            if keyword in val and tech not in techs:
                techs.append(tech)

    if "cf-ray" in h:       techs.append("Cloudflare CDN")
    if "x-amz-" in str(h):  techs.append("Amazon AWS")
    if "x-azure-" in str(h): techs.append("Microsoft Azure")
    if "x-goog-" in str(h): techs.append("Google Cloud")
    if "fastly-" in str(h): techs.append("Fastly CDN")
    if "x-wp-" in str(h):   techs.append("WordPress")

    return list(set(techs))


def _ssl_info(hostname: str) -> dict:
    import ssl, datetime
    ctx = ssl.create_default_context()
    try:
        with ctx.wrap_socket(socket.create_connection((hostname, 443), timeout=8),
                              server_hostname=hostname) as s:
            cert = s.getpeercert()
            subject = dict(x[0] for x in cert.get("subject", []))
            issuer  = dict(x[0] for x in cert.get("issuer", []))
            return {
                "subject":      subject.get("commonName",""),
                "issuer":       issuer.get("organizationName",""),
                "issuer_cn":    issuer.get("commonName",""),
                "not_before":   cert.get("notBefore",""),
                "not_after":    cert.get("notAfter",""),
                "san":          [v for _, v in cert.get("subjectAltName",[])],
                "version":      cert.get("version", 0),
                "serial":       str(cert.get("serialNumber","")),
            }
    except Exception as e:
        return {"error": str(e)}


def _urlscan_search(domain: str) -> dict:
    """Search urlscan.io public results (no key needed for search)."""
    try:
        r = requests.get(f"{config.URLSCAN_URL}/search/",
                         params={"q": f"domain:{domain}", "size": 5},
                         headers={**H, "Accept": "application/json"},
                         timeout=config.REQUEST_TIMEOUT)
        if r.status_code == 200:
            results = r.json().get("results", [])
            return {
                "total": r.json().get("total", 0),
                "scans": [{"url": s.get("page",{}).get("url",""),
                           "date": s.get("task",{}).get("time",""),
                           "country": s.get("page",{}).get("country",""),
                           "ip": s.get("page",{}).get("ip","")}
                          for s in results[:5]]
            }
    except: pass
    return {}
