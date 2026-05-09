 █████╗ ██╗      ██████╗ █████╗        ██████╗ ███████╗██╗███╗   ██╗████████╗
██╔══██╗██║     ██╔════╝██╔══██╗      ██╔═══██╗██╔════╝██║████╗  ██║╚══██╔══╝
███████║██║     ██║     ███████║█████╗██║   ██║███████╗██║██╔██╗ ██║   ██║   
██╔══██║██║     ██║     ██╔══██║╚════╝██║   ██║╚════██║██║██║╚██╗██║   ██║   
██║  ██║███████╗╚██████╗██║  ██║      ╚██████╔╝███████║██║██║ ╚████║   ██║   
╚═╝  ╚═╝╚══════╝ ╚═════╝╚═╝  ╚═╝       ╚═════╝ ╚══════╝╚═╝╚═╝  ╚═══╝   ╚═╝   
# 🛡 CyberOSINT Toolkit v1.0

A comprehensive cybersecurity OSINT toolkit powered by **100% legal and open-source intelligence sources**.

---

## 🚀 Quick Installation

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Launch the web interface
python web_ui.py
# Then open: http://127.0.0.1:7000

# Or run the CLI
python main.py --ui
```

---

## 📦 Project Structure

```text
cyberosint/
├── main.py              ← Main CLI (4 modes)
├── web_ui.py            ← Web interface
├── config.py            ← Settings & API keys
├── requirements.txt
└── modules/
    ├── ip_intel.py      ← IP intelligence
    ├── domain_intel.py  ← Domain intelligence
    ├── email_intel.py   ← Email intelligence
    └── url_intel.py     ← URL intelligence
```

---

## 🔍 Modes & Data Sources

### 1. IP Intelligence

| Source | Data | Free? |
|--------|------|--------|
| ipinfo.io | Location, ISP, timezone | ✅ |
| ip-api.com | Detailed IP info, proxy detection | ✅ |
| BGPView.io | ASN, BGP, prefixes | ✅ |
| Reverse DNS | Socket lookup | ✅ |
| AbuseIPDB | Abuse reputation score | ✅ (Optional API key) |

---

### 2. Domain Intelligence

| Source | Data | Free? |
|--------|------|--------|
| python-whois | Full WHOIS records | ✅ |
| HackerTarget | DNS records (A, MX, NS, TXT) | ✅ |
| crt.sh | Subdomains & SSL certificates | ✅ |
| HTTP headers | Technology fingerprinting | ✅ |
| socket | IP resolution & reverse DNS | ✅ |

---

### 3. Email Intelligence

| Source | Data | Free? |
|--------|------|--------|
| Gravatar | Profile image & linked accounts | ✅ |
| GitHub API | Public repositories/profiles | ✅ |
| Keybase API | Linked identities | ✅ |
| 25+ platform probes | Account existence checks | ✅ |
| DuckDuckGo | Public search results | ✅ |
| HIBP | Data breach exposure | Optional API key |

---

### 4. URL Intelligence

| Source | Data | Free? |
|--------|------|--------|
| HTTP requests | Headers, redirects, status | ✅ |
| SSL socket | Full SSL certificate details | ✅ |
| urlscan.io | Historical scan records | ✅ |
| Header analysis | Security grading (A–F) | ✅ |
| Tech fingerprinting | Server, framework, CDN | ✅ |

---

## ⌨️ CLI Usage Examples

```bash
# IP lookup
python main.py --ip 8.8.8.8
python main.py --ip 1.1.1.1 --output report.json

# Domain lookup
python main.py --domain google.com
python main.py --domain example.com --quiet

# Email lookup
python main.py --email user@example.com

# URL analysis
python main.py --url https://example.com

# Interactive mode
python main.py

# Web interface
python main.py --ui
```

---

## 🔑 Optional API Keys

```python
# config.py
HIBP_API_KEY   = ""   # haveibeenpwned.com API (~$3.5/month)
GITHUB_TOKEN   = ""   # github.com/settings/tokens (Free)
ABUSEIPDB_KEY  = ""   # abuseipdb.com (Free)
SHODAN_API_KEY = ""   # shodan.io (Limited free tier)
VIRUSTOTAL_KEY = ""   # virustotal.com (Free)
```

**The toolkit works without any API keys.**  
API keys simply improve the depth and quality of results.

---

## ⚖️ Legal & Ethical Notice

- ✅ All sources are **public and open-source**
- ✅ No data is stored
- ✅ Intended for cybersecurity research and educational purposes only
- ❌ Do not use it to track individuals without consent
- ❌ Do not scan or target systems you do not own or have permission to test
