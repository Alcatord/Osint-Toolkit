#!/usr/bin/env python3
# =============================================================================
# main.py — CyberOSINT Toolkit v1.0 — CLI Interface
# Usage:
#   python main.py --ip 8.8.8.8
#   python main.py --domain example.com
#   python main.py --email user@example.com
#   python main.py --url https://example.com
#   python main.py --ip 8.8.8.8 --output report.json
# =============================================================================

import argparse, json, sys, os
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from modules.ip_intel     import analyse_ip
from modules.domain_intel import analyse_domain
from modules.email_intel  import analyse_email
from modules.url_intel    import analyse_url

# ── Colour helpers ─────────────────────────────────────────────────────────
TTY = sys.stdout.isatty()
def _c(t,c): return f"\033[{c}m{t}\033[0m" if TTY else t
def green(t):   return _c(t,"32")
def yellow(t):  return _c(t,"33")
def red(t):     return _c(t,"31")
def cyan(t):    return _c(t,"36")
def bold(t):    return _c(t,"1")
def dim(t):     return _c(t,"2")
def magenta(t): return _c(t,"35")
def blue(t):    return _c(t,"34")

BANNER = """
 ██████╗██╗   ██╗██████╗ ███████╗██████╗  ██████╗ ███████╗██╗███╗   ██╗████████╗
██╔════╝╚██╗ ██╔╝██╔══██╗██╔════╝██╔══██╗██╔═══██╗██╔════╝██║████╗  ██║╚══██╔══╝
██║      ╚████╔╝ ██████╔╝█████╗  ██████╔╝██║   ██║███████╗██║██╔██╗ ██║   ██║
██║       ╚██╔╝  ██╔══██╗██╔══╝  ██╔══██╗██║   ██║╚════██║██║██║╚██╗██║   ██║
╚██████╗   ██║   ██████╔╝███████╗██║  ██║╚██████╔╝███████║██║██║ ╚████║   ██║
 ╚═════╝   ╚═╝   ╚═════╝ ╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═╝╚═╝  ╚═══╝   ╚═╝
                     Cybersecurity OSINT Toolkit v1.0
              Legal Public-Data Intelligence | For Learning & Research
"""

def _sec(title, icon="◆"):
    print(f"\n{bold(cyan(f' {icon} {title}'))}")
    print(dim("  " + "─"*58))

def _row(k, v, col=None):
    if not v and v != 0: return
    k_str = f"  {dim('›')} {k:<26}"
    v_str = col(str(v)) if col else str(v)
    print(k_str + v_str)

def _bool_row(k, v):
    _row(k, "YES" if v else "No", red if v else green)


# ── IP Analysis ─────────────────────────────────────────────────────────────
def cmd_ip(ip: str, verbose=True) -> dict:
    if verbose:
        print(cyan(BANNER))
        print(dim(f"  Mode: IP Intelligence | Target: {ip}"))
    report = analyse_ip(ip)
    if verbose:
        if report.get("error"):
            print(red(f"\n  ✗ {report['error']}")); return report

        _sec("IP Overview", "🌐")
        _row("IP Address",  report["ip"],       cyan)
        _row("Private IP",  report["is_private"])
        _row("Reverse DNS", report["rdns"])

        _sec("Geolocation", "📍")
        geo = report.get("geolocation",{})
        _row("Country",    geo.get("country",""))
        _row("Region",     geo.get("region",""))
        _row("City",       geo.get("city",""))
        _row("Continent",  geo.get("continent",""))
        _row("Coordinates",geo.get("loc","") or f"{geo.get('lat','')},{geo.get('lon','')}")
        _row("Timezone",   geo.get("timezone",""))
        _row("Postal Code",geo.get("zip",""))
        _row("Currency",   geo.get("currency",""))

        _sec("ISP / Network", "🏢")
        isp = report.get("isp_info",{})
        _row("ISP",        isp.get("isp",""))
        _row("Organisation",isp.get("org",""))
        _row("Hostname",   isp.get("hostname",""))
        _bool_row("Mobile",   isp.get("is_mobile",False))
        _bool_row("Proxy/VPN",isp.get("is_proxy",False))
        _bool_row("Hosting",  isp.get("is_hosting",False))

        _sec("ASN / BGP", "📡")
        asn = report.get("asn_info",{})
        _row("AS Number",  asn.get("as","") or f"AS{asn.get('asn','')}")
        _row("AS Name",    asn.get("asname","") or asn.get("name",""))
        _row("Description",asn.get("description",""))
        _row("Country",    asn.get("country",""))
        _row("RIR",        asn.get("rir",""))
        _row("Allocated",  asn.get("allocated",""))
        _row("Website",    asn.get("website",""))
        if asn.get("abuse_email"):
            _row("Abuse Email", ", ".join(asn["abuse_email"]))
        if asn.get("ipv4_prefixes"):
            print(f"  {dim('›')} {'IPv4 Prefixes':<26}" + ", ".join(asn["ipv4_prefixes"][:5]))

        if report.get("abuse_score", -1) >= 0:
            _sec("Abuse Intelligence", "⚠")
            score = report["abuse_score"]
            col = red if score > 50 else (yellow if score > 10 else green)
            _row("Abuse Score", f"{score}/100", col)
            _row("Total Reports", report.get("abuse_reports",""))
            _row("Last Reported", report.get("abuse_last",""))

    return report


# ── Domain Analysis ─────────────────────────────────────────────────────────
def cmd_domain(domain: str, verbose=True) -> dict:
    if verbose:
        print(cyan(BANNER))
        print(dim(f"  Mode: Domain Intelligence | Target: {domain}"))
    report = analyse_domain(domain)
    if verbose:
        _sec("WHOIS", "📋")
        w = report.get("whois",{})
        _row("Registrar",        w.get("registrar",""))
        _row("Created",          w.get("creation_date",""))
        _row("Expires",          w.get("expiration_date",""))
        _row("Updated",          w.get("updated_date",""))
        _row("Organisation",     w.get("org",""))
        _row("Country",          w.get("country",""))
        _row("DNSSEC",           w.get("dnssec",""))
        if w.get("name_servers"):
            _row("Name Servers", ", ".join(w["name_servers"][:4]))
        if w.get("emails"):
            _row("Emails",       ", ".join(w["emails"][:3]))
        if w.get("status"):
            _row("Status",       ", ".join(w["status"][:2]))

        _sec("DNS Records", "🔍")
        dns = report.get("dns",{})
        for t, v in dns.items():
            if v: _row(f"DNS {t}", v[:120])

        _sec("IP Resolution", "🌐")
        for ip in report.get("ip_addresses",[]):
            _row("IP Address", ip, cyan)
        for rd in report.get("reverse_dns",[]):
            if rd.get("rdns"): _row(f"rDNS {rd['ip']}", rd["rdns"])

        _sec(f"Subdomains ({len(report.get('subdomains',[]))} found via crt.sh)", "🌿")
        for sub in report.get("subdomains",[])[:20]:
            print(f"    {dim('•')} {sub}")
        if len(report.get("subdomains",[])) > 20:
            print(dim(f"    … {len(report['subdomains'])-20} more"))

        _sec(f"SSL Certificates ({len(report.get('ssl_certs',[]))} found)", "🔒")
        for cert in report.get("ssl_certs",[])[:5]:
            _row("Common Name", cert.get("common_name",""))
            _row("Issuer",      cert.get("issuer",""))
            _row("Valid Until", cert.get("not_after",""))
            print()

        _sec("HTTP Headers & Technologies", "⚙")
        hdrs = report.get("http_headers",{})
        _row("Status Code", hdrs.get("status_code",""))
        _row("Final URL",   hdrs.get("final_url",""))
        _bool_row("SSL/HTTPS", hdrs.get("ssl",False))
        for tech in report.get("technologies",[]):
            print(f"    {green('✓')} {tech}")

    return report


# ── Email Analysis ──────────────────────────────────────────────────────────
def cmd_email(email: str, verbose=True) -> dict:
    if verbose:
        print(cyan(BANNER))
        print(dim(f"  Mode: Email Intelligence | Target: {email}"))
    report = analyse_email(email)
    if verbose:
        if not report.get("valid"):
            print(red(f"\n  ✗ Invalid email")); return report

        _sec("Email Overview", "✉")
        _row("Email",       report["email"],    cyan)
        _row("Username",    report["username"])
        _row("Domain",      report["domain"])
        _row("Variations",  ", ".join(report["variations"]))
        _bool_row("Disposable", report.get("disposable",False))
        _bool_row("MX Valid",   report.get("smtp_valid",False))

        _sec("MX Records", "📬")
        for mx in report.get("mx_records",[]):
            print(f"    {dim('•')} {mx}")

        _sec("Gravatar", "🖼")
        grav = report.get("gravatar",{})
        if grav.get("found"):
            _row("Display Name", grav.get("display_name",""), green)
            _row("Profile URL",  grav.get("profile_url",""))
            for acc in grav.get("accounts",[]):
                print(f"    {dim('•')} {acc['name']}: {acc['url']}")
        else:
            print(dim("  No Gravatar profile found"))

        _sec("GitHub Profiles", "🐙")
        for p in report.get("github_profiles",[]):
            _row("Login",    p["login"], green)
            _row("Name",     p.get("name",""))
            _row("Bio",      p.get("bio",""))
            _row("Location", p.get("location",""))
            _row("Company",  p.get("company",""))
            _row("Repos",    p.get("repos",0))
            _row("Followers",p.get("followers",0))
            _row("Twitter",  p.get("twitter",""))
            _row("Website",  p.get("blog",""))
            print()

        _sec("Keybase", "🔑")
        kb = report.get("keybase",{})
        if kb.get("found"):
            _row("Username",  kb["username"], green)
            _row("Profile",   kb["profile_url"])
            for proof in kb.get("proofs",[]):
                print(f"    {dim('•')} {proof['type']}: {proof['name']} → {proof['url']}")
        else:
            print(dim("  No Keybase profile found"))

        _sec("Platform Presence", "📡")
        found_p = [c for c in report.get("platform_checks",[]) if c.get("found")]
        not_found = [c for c in report.get("platform_checks",[]) if not c.get("found")]
        for c in found_p:
            print(f"    {green('✓')} {c['platform']:<20} {c['url']}")
        if not_found:
            platforms = list({c["platform"] for c in not_found})
            print(dim(f"  ✗ Not found: {', '.join(platforms)}"))

        bd = report.get("breach_data",{})
        if bd.get("breached"):
            _sec(f"Data Breaches ({bd['breach_count']})", "🔓")
            for b in bd.get("breaches",[])[:5]:
                _row(b["name"], f"{b['date']} — {b['count']:,} records", red)

        _sec(f"Public URLs ({len(report.get('public_urls',[]))})", "🔍")
        for url in report.get("public_urls",[])[:10]:
            print(f"    {dim('→')} {url}")

    return report


# ── URL Analysis ────────────────────────────────────────────────────────────
def cmd_url(url: str, verbose=True) -> dict:
    if verbose:
        print(cyan(BANNER))
        print(dim(f"  Mode: URL Intelligence | Target: {url}"))
    report = analyse_url(url)
    if verbose:
        _sec("HTTP Overview", "🌐")
        hi = report.get("http_info",{})
        _row("Final URL",     hi.get("final_url",""))
        _row("Status Code",   hi.get("status_code",""), green)
        _row("Content Type",  hi.get("content_type",""))
        _row("IP Address",    report.get("ip",""), cyan)

        if report.get("redirects"):
            _sec("Redirect Chain", "↪")
            for rd in report["redirects"]:
                print(f"    {dim('→')} [{rd['status']}] {rd['url']}")

        _sec("Technologies Detected", "⚙")
        techs = report.get("technologies",[])
        if techs:
            for t in techs: print(f"    {green('✓')} {t}")
        else:
            print(dim("  None detected"))

        _sec("SSL Certificate", "🔒")
        ssl = report.get("ssl_info",{})
        if ssl.get("error"):
            _row("Error", ssl["error"], red)
        elif ssl:
            _row("Subject",    ssl.get("subject",""))
            _row("Issuer",     ssl.get("issuer",""))
            _row("Valid Until",ssl.get("not_after",""))
            if ssl.get("san"):
                _row("SANs", ", ".join(ssl["san"][:5]))

        _sec("Security Headers Analysis", "🛡")
        sec = report.get("security_headers",{})
        sc  = report.get("security_score",{})
        if sc:
            grade_col = {"A": green, "B": green, "C": yellow, "D": yellow, "F": red}
            grade = sc.get("grade","?")
            print(f"  Score: {grade_col.get(grade,dim)(grade)} ({sc.get('score',0)}% — {sc.get('present',0)}/{sc.get('total',0)} headers present)")
        for label, info in sec.items():
            if info["present"]:
                print(f"    {green('✓')} {label}")
            else:
                print(f"    {red('✗')} {label}")

        us = report.get("urlscan",{})
        if us.get("total",0) > 0:
            _sec(f"URLScan.io ({us['total']} scans found)", "🔭")
            for s in us.get("scans",[])[:3]:
                print(f"    {dim('•')} {s.get('date','')} [{s.get('country','')}] {s.get('url','')}")

    return report


# ── Main CLI ────────────────────────────────────────────────────────────────
def main():
    p = argparse.ArgumentParser(
        prog="cyberosint",
        description="CyberOSINT Toolkit v1.0 — Legal Cybersecurity Intelligence",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --ip 8.8.8.8
  python main.py --domain google.com
  python main.py --email user@example.com
  python main.py --url https://example.com
  python main.py --ip 1.1.1.1 --output report.json
  python main.py --ui                         (launch web interface)
        """
    )
    p.add_argument("--ip",     help="Analyse an IP address")
    p.add_argument("--domain", help="Analyse a domain name")
    p.add_argument("--email",  help="Analyse an email address")
    p.add_argument("--url",    help="Analyse a URL / website")
    p.add_argument("--output", help="Save JSON report to file")
    p.add_argument("--quiet",  action="store_true", help="JSON output only")
    p.add_argument("--ui",     action="store_true", help="Launch web UI")
    args = p.parse_args()

    if args.ui:
        from web_ui import start_ui
        start_ui(); return

    verbose = not args.quiet
    report  = None

    if args.ip:
        report = cmd_ip(args.ip, verbose)
    elif args.domain:
        report = cmd_domain(args.domain, verbose)
    elif args.email:
        report = cmd_email(args.email, verbose)
    elif args.url:
        report = cmd_url(args.url, verbose)
    else:
        # Interactive mode
        print(cyan(BANNER))
        print(bold("  Select analysis mode:"))
        print("  [1] IP Address")
        print("  [2] Domain")
        print("  [3] Email")
        print("  [4] URL / Website")
        print("  [5] Launch Web UI")
        print()
        choice = input(bold("  Choice (1-5): ")).strip()
        if choice == "1":
            ip = input(bold("  IP address: ")).strip()
            report = cmd_ip(ip)
        elif choice == "2":
            d = input(bold("  Domain: ")).strip()
            report = cmd_domain(d)
        elif choice == "3":
            e = input(bold("  Email: ")).strip()
            report = cmd_email(e)
        elif choice == "4":
            u = input(bold("  URL: ")).strip()
            report = cmd_url(u)
        elif choice == "5":
            from web_ui import start_ui
            start_ui(); return
        else:
            print(red("  Invalid choice")); return

    if report:
        out = json.dumps(report, indent=2, ensure_ascii=False, default=str)
        if args.quiet: print(out)
        if args.output:
            try:
                with open(args.output,"w",encoding="utf-8") as f: f.write(out)
                print(f"\n{green('  ✓')} Saved to {bold(args.output)}")
            except OSError as e:
                print(red(f"\n  ✗ {e}"))

if __name__ == "__main__":
    main()
