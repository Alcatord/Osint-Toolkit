# modules/email_intel.py — Email Intelligence
import hashlib, re, sys, os, socket, time
import requests
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

H = {"User-Agent": config.USER_AGENT}

def analyse_email(email: str) -> dict:
    email = email.strip().lower()
    result = {
        "email": email, "valid": False,
        "username": "", "domain": "", "variations": [],
        "gravatar": {}, "github_profiles": [], "keybase": {},
        "mx_records": [], "smtp_valid": False,
        "disposable": False, "breach_data": {},
        "platform_checks": [], "public_urls": [],
        "error": ""
    }
    m = re.match(r"^(?P<u>[a-zA-Z0-9._%+\-]+)@(?P<d>[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})$", email)
    if not m:
        result["error"] = "Invalid email format"; return result
    result["valid"]    = True
    result["username"] = m.group("u")
    result["domain"]   = m.group("d")
    result["variations"] = _variations(result["username"])

    # 1. MX Records
    result["mx_records"] = _mx_records(result["domain"])
    result["smtp_valid"] = len(result["mx_records"]) > 0

    # 2. Disposable email check
    result["disposable"] = _is_disposable(result["domain"])

    # 3. Gravatar (MD5 hash — public)
    result["gravatar"] = _gravatar(email)

    # 4. GitHub (public API)
    result["github_profiles"] = _github(email, result["username"], result["variations"])

    # 5. Keybase (public API)
    result["keybase"] = _keybase(result["username"], result["variations"])

    # 6. HIBP (if key set)
    if config.HIBP_API_KEY:
        result["breach_data"] = _hibp(email)

    # 7. Platform probing (public HEAD requests)
    result["platform_checks"] = _probe_platforms(result["username"], result["variations"])

    # 8. DuckDuckGo search
    result["public_urls"] = _ddg_search(f'"{email}" OR "{result["username"]}"')

    return result

# ── Helpers ──────────────────────────────────────────────────────────────────

DISPOSABLE_DOMAINS = {
    "mailinator.com","guerrillamail.com","tempmail.com","10minutemail.com",
    "throwam.com","yopmail.com","sharklasers.com","guerrillamailblock.com",
    "grr.la","guerrillamail.info","guerrillamail.biz","guerrillamail.de",
    "guerrillamail.net","guerrillamail.org","spam4.me","trashmail.com",
    "trashmail.me","trashmail.net","maildrop.cc","dispostable.com",
}

PLATFORM_PROBES = [
    ("GitHub",     "https://github.com/{u}"),
    ("GitLab",     "https://gitlab.com/{u}"),
    ("Twitter/X",  "https://twitter.com/{u}"),
    ("Reddit",     "https://www.reddit.com/user/{u}"),
    ("Medium",     "https://medium.com/@{u}"),
    ("Dev.to",     "https://dev.to/{u}"),
    ("HackerNews", "https://news.ycombinator.com/user?id={u}"),
    ("Keybase",    "https://keybase.io/{u}"),
    ("NPM",        "https://www.npmjs.com/~{u}"),
    ("PyPI",       "https://pypi.org/user/{u}/"),
    ("Codepen",    "https://codepen.io/{u}"),
    ("Replit",     "https://replit.com/@{u}"),
    ("Kaggle",     "https://www.kaggle.com/{u}"),
    ("DockerHub",  "https://hub.docker.com/u/{u}"),
    ("Linktree",   "https://linktr.ee/{u}"),
    ("About.me",   "https://about.me/{u}"),
    ("Gravatar",   "https://gravatar.com/{u}"),
    ("SpeakerDeck","https://speakerdeck.com/{u}"),
    ("Vimeo",      "https://vimeo.com/{u}"),
    ("Twitch",     "https://www.twitch.tv/{u}"),
    ("Steam",      "https://steamcommunity.com/id/{u}"),
    ("Pastebin",   "https://pastebin.com/u/{u}"),
    ("Behance",    "https://www.behance.net/{u}"),
    ("Dribbble",   "https://dribbble.com/{u}"),
    ("Pinterest",  "https://www.pinterest.com/{u}/"),
]

_DDG_RE = re.compile(r'href="(https?://(?!duckduckgo\.com)[^"]{10,})"', re.I)

def _variations(u):
    seen, out = {u}, [u]
    def add(v):
        v = v.strip("._-")
        if v and v not in seen: seen.add(v); out.append(v)
    add(u.replace(".", ""))
    add(re.sub(r"[.\-]", "_", u))
    add(u.replace("_", "."))
    m = re.search(r"[._\-](.+)", u)
    if m: add(u[0] + m.group(1).replace(".", "").replace("-", ""))
    add(re.sub(r"\d+$", "", u))
    return out

def _mx_records(domain):
    try:
        r = requests.get(f"{config.HACKERTARGET_URL}/dnslookup/",
                         params={"q": domain, "type": "MX"},
                         headers=H, timeout=config.REQUEST_TIMEOUT)
        if r.status_code == 200 and "error" not in r.text.lower():
            return [l.strip() for l in r.text.strip().split("\n") if l.strip()]
    except: pass
    return []

def _is_disposable(domain): return domain in DISPOSABLE_DOMAINS

def _gravatar(email):
    h = hashlib.md5(email.encode()).hexdigest()
    out = {"found": False, "hash": h, "avatar_url": "", "profile_url": "",
           "display_name": "", "accounts": []}
    try:
        r = requests.get(f"https://www.gravatar.com/avatar/{h}?d=404",
                         headers=H, timeout=8, allow_redirects=True)
        if r.status_code == 404: return out
        out["found"] = True
        out["avatar_url"] = f"https://www.gravatar.com/avatar/{h}?s=200"
        pr = requests.get(f"https://www.gravatar.com/{h}.json", headers=H, timeout=8)
        if pr.status_code == 200:
            e = pr.json().get("entry",[{}])[0]
            out["profile_url"]  = f"https://gravatar.com/{h}"
            out["display_name"] = e.get("displayName","")
            out["accounts"]     = [{"name":a.get("name",""),"url":a.get("url","")} for a in e.get("accounts",[])]
    except: pass
    return out

def _github(email, username, variations):
    hdr = {"Accept":"application/vnd.github+json","User-Agent": config.USER_AGENT}
    if config.GITHUB_TOKEN: hdr["Authorization"] = f"Bearer {config.GITHUB_TOKEN}"
    profiles, seen = [], set()
    queries = [f"{email} in:email"] + [f"{v} in:login" for v in variations[:2]]
    for q in queries:
        try:
            r = requests.get("https://api.github.com/search/users",
                             params={"q":q,"per_page":5}, headers=hdr, timeout=config.REQUEST_TIMEOUT)
            if r.status_code == 403: break
            if r.status_code != 200: continue
            for item in r.json().get("items",[]):
                url = item.get("html_url","")
                if url in seen: continue
                seen.add(url)
                p = {"login":item.get("login",""),"url":url,"avatar":item.get("avatar_url","")}
                try:
                    ur = requests.get(f"https://api.github.com/users/{p['login']}", headers=hdr, timeout=8)
                    if ur.status_code == 200:
                        ud = ur.json()
                        p.update({"name":ud.get("name",""),"bio":ud.get("bio",""),
                                  "location":ud.get("location",""),"blog":ud.get("blog",""),
                                  "company":ud.get("company",""),"repos":ud.get("public_repos",0),
                                  "followers":ud.get("followers",0),"twitter":ud.get("twitter_username","")})
                except: pass
                profiles.append(p)
            time.sleep(0.3)
        except: break
    return profiles

def _keybase(username, variations):
    out = {"found":False,"username":"","profile_url":"","proofs":[]}
    for c in ([username]+list(variations))[:3]:
        try:
            r = requests.get("https://keybase.io/_/api/1.0/user/lookup.json",
                             params={"username":c}, headers=H, timeout=8)
            if r.status_code != 200: continue
            d = r.json()
            if d.get("status",{}).get("code",-1) != 0: continue
            them = d.get("them")
            if not them: continue
            out["found"]       = True
            out["username"]    = them.get("basics",{}).get("username",c)
            out["profile_url"] = f"https://keybase.io/{out['username']}"
            out["proofs"]      = [{"type":p.get("proof_type",""),"name":p.get("nametag",""),
                                   "url":p.get("human_url","")} for p in them.get("proofs_summary",{}).get("all",[])]
            return out
        except: continue
    return out

def _hibp(email):
    base = {"breached":False,"breach_count":0,"breaches":[],"pastes":[],"error":""}
    hdr  = {"hibp-api-key":config.HIBP_API_KEY,"User-Agent":"CyberOSINT/1.0"}
    try:
        r = requests.get(f"https://haveibeenpwned.com/api/v3/breachedaccount/{requests.utils.quote(email)}",
                         headers=hdr, params={"truncateResponse":"false"}, timeout=config.REQUEST_TIMEOUT)
        if r.status_code == 404: return base
        if r.status_code in (401,403): return {**base,"error":"Invalid HIBP key"}
        if r.status_code == 429: return {**base,"error":"HIBP rate limited"}
        r.raise_for_status()
        bl = [{"name":b.get("Name",""),"domain":b.get("Domain",""),
               "date":b.get("BreachDate",""),"count":b.get("PwnCount",0),
               "data_classes":b.get("DataClasses",[])} for b in r.json()]
        return {"breached":True,"breach_count":len(bl),"breaches":bl,"pastes":[],"error":""}
    except Exception as e:
        return {**base,"error":str(e)}

def _probe_platforms(username, variations):
    candidates = list(dict.fromkeys([username]+list(variations)))[:2]
    results = []
    for platform, tpl in PLATFORM_PROBES:
        for u in candidates:
            url = tpl.replace("{u}", u)
            found, code = False, 0
            try:
                r = requests.head(url, timeout=6, allow_redirects=True, headers=H)
                code = r.status_code
                if code == 200: found = True
                elif code in (301,302):
                    if u.lower() in r.headers.get("Location","").lower(): found = True
            except: pass
            results.append({"platform":platform,"username":u,"url":url,"found":found,"status":code})
            time.sleep(0.04)
    return results

def _ddg_search(query):
    try:
        r = requests.get("https://html.duckduckgo.com/html/", headers=H,
                         params={"q":query,"kl":"wt-wt"}, timeout=config.REQUEST_TIMEOUT)
        if r.status_code != 200: return []
        urls = _DDG_RE.findall(r.text)
        return [u for u in urls if "duckduckgo" not in u][:15]
    except: return []
