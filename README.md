🛡 CyberOSINT Toolkit v1.0
A comprehensive cybersecurity OSINT toolkit powered by 100% legal and open-source intelligence sources.

🚀 Quick Installation
# 1. Install dependenciespip install -r requirements.txt# 2. Launch the web interfacepython web_ui.py# Then open: http://127.0.0.1:7000# Or run the CLIpython main.py --ui

📦 Project Structure
cyberosint/├── main.py              ← Main CLI (4 modes)├── web_ui.py            ← Web interface├── config.py            ← Settings & API keys├── requirements.txt└── modules/    ├── ip_intel.py      ← IP intelligence    ├── domain_intel.py  ← Domain intelligence    ├── email_intel.py   ← Email intelligence    └── url_intel.py     ← URL intelligence

🔍 Modes & Data Sources
1. IP Intelligence
SourceDataFree?ipinfo.ioLocation, ISP, timezone✅ip-api.comDetailed IP info, proxy detection✅BGPView.ioASN, BGP, prefixes✅Reverse DNSSocket lookup✅AbuseIPDBAbuse reputation score✅ (Optional API key)

2. Domain Intelligence
SourceDataFree?python-whoisFull WHOIS records✅HackerTargetDNS records (A, MX, NS, TXT)✅crt.shSubdomains & SSL certificates✅HTTP headersTechnology fingerprinting✅socketIP resolution & reverse DNS✅

3. Email Intelligence
SourceDataFree?GravatarProfile image & linked accounts✅GitHub APIPublic repositories/profiles✅Keybase APILinked identities✅25+ platform probesAccount existence checks✅DuckDuckGoPublic search results✅HIBPData breach exposureOptional API key

4. URL Intelligence
SourceDataFree?HTTP requestsHeaders, redirects, status✅SSL socketFull SSL certificate details✅urlscan.ioHistorical scan records✅Header analysisSecurity grading (A–F)✅Tech fingerprintingServer, framework, CDN✅

⌨️ CLI Usage Examples
# IP lookuppython main.py --ip 8.8.8.8python main.py --ip 1.1.1.1 --output report.json# Domain lookuppython main.py --domain google.compython main.py --domain example.com --quiet# Email lookuppython main.py --email user@example.com# URL analysispython main.py --url https://example.com# Interactive modepython main.py# Web interfacepython main.py --ui

🔑 Optional API Keys
# config.pyHIBP_API_KEY   = ""   # haveibeenpwned.com API (~$3.5/month)GITHUB_TOKEN   = ""   # github.com/settings/tokens (Free)ABUSEIPDB_KEY  = ""   # abuseipdb.com (Free)SHODAN_API_KEY = ""   # shodan.io (Limited free tier)VIRUSTOTAL_KEY = ""   # virustotal.com (Free)
The toolkit works without any API keys.
API keys simply improve the depth and quality of results.

⚖️ Legal & Ethical Notice


✅ All sources are public and open-source


✅ No data is stored


✅ Intended for cybersecurity research and educational purposes only


❌ Do not use it to track individuals without consent


❌ Do not scan or target systems you do not own or have permission to test

