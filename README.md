# 🛡 CyberOSINT Toolkit v1.0

أداة استخبارات أمنية شاملة تعتمد على **مصادر مفتوحة وقانونية 100%**.

---

## 🚀 التثبيت السريع

```bash
# 1. تثبيت المكتبات
pip install -r requirements.txt

# 2. تشغيل واجهة الويب
python web_ui.py
# ثم افتح: http://127.0.0.1:7000

# أو تشغيل CLI
python main.py --ui
```

---

## 📦 هيكل المشروع

```
cyberosint/
├── main.py              ← CLI الرئيسي (4 أوضاع)
├── web_ui.py            ← واجهة الويب
├── config.py            ← الإعدادات ومفاتيح API
├── requirements.txt
└── modules/
    ├── ip_intel.py      ← تحليل IP
    ├── domain_intel.py  ← تحليل النطاقات
    ├── email_intel.py   ← تحليل البريد
    └── url_intel.py     ← تحليل المواقع
```

---

## 🔍 الأوضاع والمصادر

### 1. IP Intelligence
| المصدر | البيانات | مجاني؟ |
|--------|----------|--------|
| ipinfo.io | موقع، ISP، timezone | ✅ |
| ip-api.com | تفاصيل شاملة، proxy detection | ✅ |
| BGPView.io | ASN، BGP، prefixes | ✅ |
| Reverse DNS | socket lookup | ✅ |
| AbuseIPDB | نقاط الإساءة | ✅ (مفتاح اختياري) |

### 2. Domain Intelligence
| المصدر | البيانات | مجاني؟ |
|--------|----------|--------|
| python-whois | WHOIS كامل | ✅ |
| HackerTarget | DNS records (A,MX,NS,TXT) | ✅ |
| crt.sh | Subdomains + SSL certs | ✅ |
| HTTP headers | Tech fingerprinting | ✅ |
| socket | IP resolution, rDNS | ✅ |

### 3. Email Intelligence
| المصدر | البيانات | مجاني؟ |
|--------|----------|--------|
| Gravatar | صورة + حسابات مرتبطة | ✅ |
| GitHub API | ملفات عامة | ✅ |
| Keybase API | هويات مرتبطة | ✅ |
| 25+ platform probes | HEAD requests | ✅ |
| DuckDuckGo | روابط عامة | ✅ |
| HIBP | خروقات البيانات | مفتاح اختياري |

### 4. URL Intelligence
| المصدر | البيانات | مجاني؟ |
|--------|----------|--------|
| HTTP request | headers, redirects, status | ✅ |
| SSL socket | شهادة SSL كاملة | ✅ |
| urlscan.io | سجل الفحوصات السابقة | ✅ |
| Header analysis | Security score A-F | ✅ |
| Tech fingerprinting | Server, framework, CDN | ✅ |

---

## ⌨️ CLI - أمثلة الاستخدام

```bash
# IP
python main.py --ip 8.8.8.8
python main.py --ip 1.1.1.1 --output report.json

# Domain
python main.py --domain google.com
python main.py --domain example.com --quiet

# Email
python main.py --email user@example.com

# URL
python main.py --url https://example.com

# تشغيل تفاعلي
python main.py

# واجهة الويب
python main.py --ui
```

---

## 🔑 مفاتيح API (اختيارية)

```python
# config.py
HIBP_API_KEY   = ""   # haveibeenpwned.com/API/Key  (~$3.5/شهر)
GITHUB_TOKEN   = ""   # github.com/settings/tokens   (مجاني)
ABUSEIPDB_KEY  = ""   # abuseipdb.com                (مجاني)
SHODAN_API_KEY = ""   # shodan.io                    (مجاني محدود)
VIRUSTOTAL_KEY = ""   # virustotal.com               (مجاني)
```
**الأداة تعمل بدون أي مفاتيح.** المفاتيح تحسّن النتائج فقط.

---

## ⚖️ القانون والأخلاقيات

- ✅ جميع المصادر **عامة ومفتوحة**
- ✅ لا يتم تخزين أي بيانات
- ✅ للتعلم والبحث الأمني فقط
- ❌ لا تستخدمها لتتبع أشخاص بدون إذن
- ❌ لا تستخدمها لفحص أنظمة لا تملكها
