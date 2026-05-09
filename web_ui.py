#!/usr/bin/env python3
# =============================================================================
# web_ui.py — CyberOSINT Toolkit v1.0 — Web Interface
# Usage: python web_ui.py   →   open http://127.0.0.1:7000
# =============================================================================
import json, sys, os, threading
sys.path.insert(0, os.path.dirname(__file__))

try:
    from flask import Flask, request, jsonify
    _FLASK = True
except ImportError:
    _FLASK = False

import config
from main import cmd_ip, cmd_domain, cmd_email, cmd_url

app = Flask(__name__) if _FLASK else None

# ─────────────────────────────────────────────────────────────────────────────
# HTML — single-file embedded UI
# ─────────────────────────────────────────────────────────────────────────────
HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CyberOSINT Toolkit</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Rajdhani:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{
  --bg:#04080f;--bg2:#080e1a;--bg3:#0c1522;--bg4:#101d2e;
  --border:#16283d;--border2:#1d3450;
  --t1:#d0e8ff;--t2:#8baec8;--t3:#4a6f8a;
  --green:#00ff9d;--red:#ff3860;--yellow:#ffce00;
  --cyan:#00d4ff;--orange:#ff7b00;--purple:#be80ff;
  --glow:0 0 20px rgba(0,212,255,.2);
  --font:'Share Tech Mono',monospace;
  --font2:'Rajdhani',sans-serif;
}
html{scroll-behavior:smooth}
body{font-family:var(--font);background:var(--bg);color:var(--t1);min-height:100vh;overflow-x:hidden}

/* scanlines */
body::before{content:'';position:fixed;inset:0;pointer-events:none;z-index:9999;
  background:repeating-linear-gradient(0deg,transparent,transparent 3px,rgba(0,0,0,.06) 3px,rgba(0,0,0,.06) 4px)}

/* grid bg */
.grid-bg{position:fixed;inset:0;z-index:0;pointer-events:none;
  background-image:linear-gradient(var(--border) 1px,transparent 1px),linear-gradient(90deg,var(--border) 1px,transparent 1px);
  background-size:60px 60px;opacity:.4}

/* corner decorations */
.corner{position:fixed;width:80px;height:80px;pointer-events:none;z-index:2}
.corner-tl{top:12px;left:12px;border-top:2px solid var(--cyan);border-left:2px solid var(--cyan)}
.corner-tr{top:12px;right:12px;border-top:2px solid var(--cyan);border-right:2px solid var(--cyan)}
.corner-bl{bottom:12px;left:12px;border-bottom:2px solid var(--cyan);border-left:2px solid var(--cyan)}
.corner-br{bottom:12px;right:12px;border-bottom:2px solid var(--cyan);border-right:2px solid var(--cyan)}

.wrap{position:relative;z-index:1;max-width:1200px;margin:0 auto;padding:0 20px 80px}

/* ── Header ── */
header{padding:32px 0 24px;display:flex;align-items:center;gap:20px;border-bottom:1px solid var(--border2)}
.logo{display:flex;flex-direction:column;gap:2px}
.logo-main{font-family:var(--font2);font-size:clamp(22px,4vw,34px);font-weight:700;
  letter-spacing:3px;color:var(--cyan);text-shadow:0 0 20px rgba(0,212,255,.4)}
.logo-sub{font-size:10px;letter-spacing:4px;color:var(--t3);text-transform:uppercase}
.status-dot{width:8px;height:8px;border-radius:50%;background:var(--green);
  box-shadow:0 0 8px var(--green);animation:blink 2s ease-in-out infinite;margin-left:auto}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.3}}

/* ── Tabs ── */
.tabs{display:flex;gap:0;margin:24px 0 0;border-bottom:1px solid var(--border2)}
.tab{padding:10px 24px;font-family:var(--font2);font-size:13px;font-weight:600;
  letter-spacing:2px;text-transform:uppercase;cursor:pointer;color:var(--t3);
  border-bottom:2px solid transparent;transition:all .2s;user-select:none}
.tab:hover{color:var(--t1);background:rgba(0,212,255,.04)}
.tab.active{color:var(--cyan);border-bottom-color:var(--cyan);background:rgba(0,212,255,.06)}

/* ── Search area ── */
.search-area{padding:24px 0}
.input-group{display:flex;border:1px solid var(--border2);background:var(--bg2);
  transition:border-color .2s,box-shadow .2s}
.input-group:focus-within{border-color:var(--cyan);box-shadow:var(--glow)}
.input-prefix{padding:0 16px;display:flex;align-items:center;gap:8px;
  color:var(--cyan);font-size:12px;border-right:1px solid var(--border2);
  white-space:nowrap;user-select:none}
.target-input{flex:1;padding:14px 18px;background:transparent;border:none;
  outline:none;color:var(--t1);font-family:var(--font);font-size:14px}
.target-input::placeholder{color:var(--t3)}
.scan-btn{padding:14px 32px;background:transparent;border:none;border-left:1px solid var(--border2);
  color:var(--cyan);font-family:var(--font2);font-size:13px;font-weight:700;
  letter-spacing:2px;text-transform:uppercase;cursor:pointer;transition:all .2s;white-space:nowrap}
.scan-btn:hover{background:var(--cyan);color:var(--bg)}
.scan-btn:disabled{color:var(--t3);cursor:not-allowed;background:transparent}

/* ── Status bar ── */
.status-bar{display:none;align-items:center;gap:12px;padding:10px 16px;
  background:var(--bg3);border:1px solid var(--border);border-top:none;
  font-size:11px;color:var(--t2)}
.status-bar.active{display:flex}
.spin{width:12px;height:12px;border:2px solid var(--border2);border-top-color:var(--cyan);
  border-radius:50%;animation:spin .6s linear infinite;flex-shrink:0}
@keyframes spin{to{transform:rotate(360deg)}}

/* ── Results ── */
#results{display:none}
#results.show{display:block}

/* ── Summary bar ── */
.summary{display:flex;flex-wrap:wrap;gap:0;border:1px solid var(--border2);
  margin-bottom:20px;background:var(--bg2)}
.sum-item{padding:16px 24px;border-right:1px solid var(--border2);flex:1;min-width:120px}
.sum-item:last-child{border-right:none}
.sum-label{font-size:9px;letter-spacing:3px;text-transform:uppercase;color:var(--t3);margin-bottom:6px}
.sum-val{font-family:var(--font2);font-size:22px;font-weight:700}
.sum-val.cyan{color:var(--cyan)}
.sum-val.green{color:var(--green)}
.sum-val.red{color:var(--red)}
.sum-val.yellow{color:var(--yellow)}

/* ── Cards ── */
.card{background:var(--bg2);border:1px solid var(--border);margin-bottom:12px;
  animation:fadeUp .35s ease both}
@keyframes fadeUp{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.card:nth-child(1){animation-delay:.05s}.card:nth-child(2){animation-delay:.1s}
.card:nth-child(3){animation-delay:.15s}.card:nth-child(4){animation-delay:.2s}
.card:nth-child(5){animation-delay:.25s}.card:nth-child(6){animation-delay:.3s}
.card:nth-child(7){animation-delay:.35s}.card:nth-child(8){animation-delay:.4s}

.card-hdr{display:flex;align-items:center;gap:12px;padding:12px 18px;
  cursor:pointer;border-bottom:1px solid var(--border);user-select:none}
.card-hdr:hover{background:var(--bg3)}
.card-icon{font-size:14px;width:20px;text-align:center}
.card-title{font-family:var(--font2);font-weight:600;font-size:12px;
  letter-spacing:2px;text-transform:uppercase;color:var(--t1)}
.card-badge{margin-left:auto;font-size:9px;padding:3px 10px;
  border:1px solid var(--border2);color:var(--t2);letter-spacing:1px;font-family:var(--font2)}
.card-badge.cyan{border-color:var(--cyan);color:var(--cyan)}
.card-badge.green{border-color:var(--green);color:var(--green)}
.card-badge.red{border-color:var(--red);color:var(--red)}
.card-badge.yellow{border-color:var(--yellow);color:var(--yellow)}
.card-badge.orange{border-color:var(--orange);color:var(--orange)}
.card-body{padding:18px}
.card.collapsed .card-body{display:none}
.chevron{color:var(--t3);font-size:11px;margin-left:6px;transition:transform .2s}
.card.collapsed .chevron{transform:rotate(-90deg)}

/* ── KV table ── */
.kv{display:grid;grid-template-columns:200px 1fr;gap:6px 16px;align-items:start}
.kv-k{font-size:10px;letter-spacing:1px;text-transform:uppercase;color:var(--t3);padding-top:2px}
.kv-v{font-size:12px;word-break:break-all}
.kv-v a{color:var(--cyan);text-decoration:none}
.kv-v a:hover{text-decoration:underline}
.kv-v.green{color:var(--green)}
.kv-v.red{color:var(--red)}
.kv-v.yellow{color:var(--yellow)}
.kv-v.cyan{color:var(--cyan)}
.kv-v.orange{color:var(--orange)}
hr.div{border:none;border-top:1px solid var(--border);margin:14px 0}

/* ── IP specific ── */
.flag-badge{display:inline-block;padding:2px 8px;background:rgba(0,212,255,.1);
  border:1px solid rgba(0,212,255,.3);font-size:11px;color:var(--cyan)}
.bool-yes{color:var(--red)}
.bool-no{color:var(--green)}
.tag{display:inline-block;padding:2px 8px;margin:2px;font-size:10px;
  border:1px solid var(--border2);color:var(--t2)}
.tag.found{border-color:var(--green);color:var(--green);background:rgba(0,255,157,.06)}

/* ── Platform grid ── */
.plat-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:8px}
.plat-chip{display:flex;align-items:center;gap:8px;padding:8px 12px;
  border:1px solid var(--border);font-size:11px;transition:border-color .2s}
.plat-chip.found{border-color:var(--green);background:rgba(0,255,157,.04)}
.plat-chip.not{opacity:.4}
.plat-dot{width:7px;height:7px;border-radius:50%;flex-shrink:0}
.plat-chip.found .plat-dot{background:var(--green);box-shadow:0 0 6px var(--green)}
.plat-chip.not   .plat-dot{background:var(--t3)}
.plat-name{font-family:var(--font2);font-weight:600}
.plat-user{color:var(--t3);font-size:10px}

/* ── Breach ── */
.breach-item{padding:10px 14px;margin-bottom:8px;border-left:3px solid var(--red);
  background:rgba(255,56,96,.05);display:grid;grid-template-columns:1fr auto;gap:4px}
.breach-name{font-family:var(--font2);font-weight:600;color:var(--red);font-size:13px}
.breach-date{font-size:10px;color:var(--t3)}
.breach-dc{font-size:10px;color:var(--t2);grid-column:1/-1;margin-top:3px}
.breach-cnt{font-size:10px;color:var(--yellow)}

/* ── Security headers ── */
.sec-row{display:flex;align-items:center;gap:10px;padding:6px 0;
  border-bottom:1px solid var(--border);font-size:11px}
.sec-row:last-child{border-bottom:none}
.sec-icon{width:16px;text-align:center;flex-shrink:0}
.sec-label{flex:1;font-family:var(--font2);font-weight:600}
.sec-val{color:var(--t3);font-size:10px;max-width:300px;overflow:hidden;
  text-overflow:ellipsis;white-space:nowrap}
.grade{display:inline-block;width:36px;height:36px;line-height:36px;text-align:center;
  font-family:var(--font2);font-size:20px;font-weight:700;border:2px solid;margin-right:12px}
.grade-A,.grade-B{color:var(--green);border-color:var(--green)}
.grade-C{color:var(--yellow);border-color:var(--yellow)}
.grade-D,.grade-F{color:var(--red);border-color:var(--red)}

/* ── URL list ── */
.url-list{display:flex;flex-direction:column;gap:5px}
.url-item{display:flex;gap:10px;padding:7px 12px;background:var(--bg3);
  border:1px solid var(--border);font-size:11px;word-break:break-all}
.url-item a{color:var(--cyan);text-decoration:none;flex:1}
.url-item a:hover{text-decoration:underline}
.url-idx{color:var(--t3);flex-shrink:0;width:22px}

/* ── Cert card ── */
.cert-item{padding:10px 14px;margin-bottom:8px;border-left:3px solid var(--cyan);
  background:rgba(0,212,255,.04);font-size:11px}
.cert-cn{font-family:var(--font2);font-weight:600;color:var(--cyan);margin-bottom:4px}

/* ── Sub list ── */
.sub-list{display:flex;flex-wrap:wrap;gap:6px}
.sub-item{padding:4px 10px;border:1px solid var(--border2);font-size:11px;color:var(--t2)}
.sub-item:hover{border-color:var(--cyan);color:var(--cyan);cursor:default}

/* ── Redirect chain ── */
.redir-item{display:flex;align-items:center;gap:10px;padding:8px 0;
  border-bottom:1px solid var(--border);font-size:11px}
.redir-item:last-child{border-bottom:none}
.redir-code{padding:2px 8px;font-family:var(--font2);font-weight:700;font-size:12px;
  background:rgba(0,212,255,.1);color:var(--cyan)}
.redir-url{flex:1;word-break:break-all;color:var(--t2)}

/* ── JSON ── */
.json-toggle{font-size:11px;color:var(--t3);cursor:pointer;padding:6px 0;
  display:inline-flex;align-items:center;gap:6px;margin-top:8px}
.json-toggle:hover{color:var(--cyan)}
#jsonBox{display:none;margin-top:10px}
#jsonBox pre{background:var(--bg3);border:1px solid var(--border);padding:16px;
  font-size:11px;line-height:1.7;overflow:auto;max-height:500px;color:var(--t2)}

/* ── GH card ── */
.gh-card{display:flex;gap:14px;padding:14px;border:1px solid var(--border);
  background:var(--bg3);margin-bottom:10px}
.gh-av{width:48px;height:48px;border:1px solid var(--border2)}
.gh-info{flex:1}
.gh-login{font-family:var(--font2);font-size:14px;font-weight:700;color:var(--cyan)}
.gh-name{font-size:11px;color:var(--t2)}
.gh-meta{display:flex;flex-wrap:wrap;gap:12px;margin-top:6px;font-size:10px;color:var(--t3)}
.gh-meta a{color:var(--cyan);text-decoration:none}

/* ── Error ── */
.err-box{padding:18px;border:1px solid var(--red);background:rgba(255,56,96,.06);
  color:var(--red);font-size:13px}

/* ── Scrollbar ── */
::-webkit-scrollbar{width:6px;height:6px}
::-webkit-scrollbar-track{background:var(--bg2)}
::-webkit-scrollbar-thumb{background:var(--border2)}
::-webkit-scrollbar-thumb:hover{background:var(--t3)}

/* ── Responsive ── */
@media(max-width:600px){
  .tabs{flex-wrap:wrap}
  .input-group{flex-wrap:wrap}
  .scan-btn{width:100%;border-left:none;border-top:1px solid var(--border2)}
  .kv{grid-template-columns:1fr}
  .summary{flex-direction:column}
  .sum-item{border-right:none;border-bottom:1px solid var(--border2)}
}
</style>
</head>
<body>
<div class="grid-bg"></div>
<div class="corner corner-tl"></div>
<div class="corner corner-tr"></div>
<div class="corner corner-bl"></div>
<div class="corner corner-br"></div>

<div class="wrap">
<!-- Header -->
<header>
  <div class="logo">
    <div class="logo-main">CYBEROSINT</div>
    <div class="logo-sub">Cybersecurity Intelligence Toolkit v1.0</div>
  </div>
  <div class="status-dot"></div>
</header>

<!-- Tabs -->
<div class="tabs">
  <div class="tab active" onclick="setTab('ip')"   id="tab-ip">   ⬡ IP Address</div>
  <div class="tab"        onclick="setTab('domain')"id="tab-domain">◈ Domain</div>
  <div class="tab"        onclick="setTab('email')" id="tab-email"> ✉ Email</div>
  <div class="tab"        onclick="setTab('url')"   id="tab-url">   ⬔ URL</div>
</div>

<!-- Search -->
<div class="search-area">
  <div class="input-group">
    <div class="input-prefix" id="prefix">⬡ IP</div>
    <input class="target-input" id="targetInput" placeholder="Enter IP address…" autocomplete="off" spellcheck="false">
    <button class="scan-btn" id="scanBtn" onclick="runScan()">SCAN ▶</button>
  </div>
  <div class="status-bar" id="statusBar">
    <div class="spin"></div>
    <span id="statusText">Running analysis pipeline…</span>
  </div>
</div>

<!-- Results -->
<div id="results">
  <div class="summary" id="summary"></div>
  <div id="cards"></div>
  <div onclick="toggleJson()" class="json-toggle">{ } Raw JSON Report</div>
  <div id="jsonBox"><pre id="jsonPre"></pre></div>
</div>

</div><!-- /wrap -->

<script>
let _mode = 'ip', _report = null;
const $ = id => document.getElementById(id);
const esc = s => String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const q  = (v) => v !== null && v !== undefined && v !== '';

const MODE_META = {
  ip:     {prefix:'⬡ IP',     ph:'Enter IP address (e.g. 8.8.8.8)…',      badge:'IP INTEL'},
  domain: {prefix:'◈ DOMAIN', ph:'Enter domain (e.g. example.com)…',       badge:'DOMAIN INTEL'},
  email:  {prefix:'✉ EMAIL',  ph:'Enter email address…',                    badge:'EMAIL INTEL'},
  url:    {prefix:'⬔ URL',    ph:'Enter URL (e.g. https://example.com)…',  badge:'URL INTEL'},
};

function setTab(mode){
  _mode = mode;
  document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));
  $('tab-'+mode).classList.add('active');
  $('prefix').textContent = MODE_META[mode].prefix;
  $('targetInput').placeholder = MODE_META[mode].ph;
  $('targetInput').focus();
}

async function runScan(){
  const target = $('targetInput').value.trim();
  if(!target) return $('targetInput').focus();

  $('scanBtn').disabled = true;
  $('results').classList.remove('show');
  $('statusBar').classList.add('active');
  $('statusText').textContent = 'Initialising '+_mode+' analysis…';

  try {
    $('statusText').textContent = 'Querying public data sources…';
    const res = await fetch('/api/analyse', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({mode:_mode, target})
    });
    const data = await res.json();
    if(!res.ok || data.error) throw new Error(data.error || 'Server error');
    _report = data;
    render(data, _mode);
  } catch(e) {
    $('cards').innerHTML = `<div class="err-box">✗ ${esc(e.message)}</div>`;
    $('summary').innerHTML = '';
    $('results').classList.add('show');
  } finally {
    $('scanBtn').disabled = false;
    $('statusBar').classList.remove('active');
  }
}
$('targetInput').addEventListener('keydown', e => { if(e.key==='Enter') runScan(); });

function toggleJson(){
  const b=$('jsonBox'); b.style.display = b.style.display==='block'?'none':'block';
}
function toggleCard(id){
  document.getElementById(id)?.classList.toggle('collapsed');
}

// ── KV helpers ──
function kv(k,v,cls=''){
  if(!q(v)&&v!==0&&v!==false) return '';
  return `<div class="kv-k">${esc(k)}</div><div class="kv-v ${esc(cls)}">${esc(v)}</div>`;
}
function kvLink(k,v){ if(!q(v)) return '';
  return `<div class="kv-k">${esc(k)}</div><div class="kv-v"><a href="${esc(v)}" target="_blank" rel="noopener">${esc(v)}</a></div>`;
}
function kvArr(k,arr){ if(!arr?.length) return '';
  return `<div class="kv-k">${esc(k)}</div><div class="kv-v">${arr.map(esc).join(', ')}</div>`;
}
function kvBool(k,v){
  return `<div class="kv-k">${esc(k)}</div><div class="kv-v ${v?'red':'green'}">${v?'YES':'No'}</div>`;
}

function card(id,icon,title,badge,badgeCls,body,collapsed=false){
  return `<div class="card ${collapsed?'collapsed':''}" id="${id}">
    <div class="card-hdr" onclick="toggleCard('${id}')">
      <span class="card-icon">${icon}</span>
      <span class="card-title">${title}</span>
      <span class="card-badge ${badgeCls}">${badge}</span>
      <span class="chevron">▾</span>
    </div>
    <div class="card-body">${body}</div>
  </div>`;
}

// ── Render dispatcher ─────────────────────────────────────────────────────
function render(r, mode){
  let cards = '', summary = '';
  if(mode==='ip')     {cards=renderIP(r);     summary=summaryIP(r);}
  if(mode==='domain') {cards=renderDomain(r); summary=summaryDomain(r);}
  if(mode==='email')  {cards=renderEmail(r);  summary=summaryEmail(r);}
  if(mode==='url')    {cards=renderURL(r);    summary=summaryURL(r);}

  $('summary').innerHTML = summary;
  $('cards').innerHTML   = cards;
  $('jsonPre').textContent = JSON.stringify(r, null, 2);
  $('jsonBox').style.display = 'none';
  $('results').classList.add('show');
  $('results').scrollIntoView({behavior:'smooth', block:'start'});
}

// ── IP ────────────────────────────────────────────────────────────────────
function summaryIP(r){
  const geo=r.geolocation||{}, isp=r.isp_info||{}, asn=r.asn_info||{};
  return sumItem(r.ip,'TARGET','cyan') +
    sumItem((geo.country||'?')+' '+(geo.city||''),'LOCATION','cyan') +
    sumItem(isp.isp||isp.org||'?','ISP','cyan') +
    sumItem(asn.as||asn.asn||'?','ASN','cyan') +
    sumItem(isp.is_proxy?'YES':'No','PROXY/VPN',isp.is_proxy?'red':'green') +
    sumItem(isp.is_hosting?'YES':'No','HOSTING',isp.is_hosting?'yellow':'green');
}
function renderIP(r){
  const geo=r.geolocation||{}, isp=r.isp_info||{}, asn=r.asn_info||{};
  let out='';

  // Overview
  out += card('c-overview','🌐','IP OVERVIEW',r.ip,'cyan',`<div class="kv">
    ${kv('IP Address',r.ip,'cyan')}
    ${kv('Reverse DNS',r.rdns||'—')}
    ${kv('Private IP',r.is_private?'Yes':'No',r.is_private?'yellow':'green')}
    ${r.abuse_score>=0?kv('Abuse Score',r.abuse_score+'/100',r.abuse_score>50?'red':r.abuse_score>10?'yellow':'green'):''}
    ${r.abuse_reports?kv('Abuse Reports',r.abuse_reports):''}
  </div>`);

  // Geo
  out += card('c-geo','📍','GEOLOCATION',
    (geo.country||'?')+' · '+(geo.city||'?'),'cyan',
    `<div class="kv">
      ${kv('Country',geo.country)} ${kv('Continent',geo.continent)}
      ${kv('Region',geo.region)}   ${kv('City',geo.city)}
      ${kv('Postal',geo.zip)}      ${kv('Coordinates',geo.loc||(geo.lat&&geo.lon?geo.lat+','+geo.lon:''))}
      ${kv('Timezone',geo.timezone)} ${kv('Currency',geo.currency)}
    </div>`);

  // ISP
  out += card('c-isp','🏢','ISP / NETWORK',isp.isp||isp.org||'?','cyan',
    `<div class="kv">
      ${kv('ISP',isp.isp)}
      ${kv('Organisation',isp.org)}
      ${kv('Hostname',isp.hostname)}
      ${kvBool('Mobile',isp.is_mobile)}
      ${kvBool('Proxy / VPN',isp.is_proxy)}
      ${kvBool('Hosting / DC',isp.is_hosting)}
    </div>`);

  // ASN
  out += card('c-asn','📡','ASN / BGP DATA',asn.as||('AS'+asn.asn)||'?','cyan',
    `<div class="kv">
      ${kv('AS Number',asn.as||('AS'+asn.asn))}
      ${kv('AS Name',asn.asname||asn.name)}
      ${kv('Description',asn.description)}
      ${kv('Country',asn.country)}
      ${kv('RIR',asn.rir)}
      ${kv('Allocated',asn.allocated)}
      ${kvLink('Website',asn.website)}
      ${kvArr('Abuse Email',asn.abuse_email)}
    </div>
    ${asn.ipv4_prefixes?.length?`<hr class="div"><div class="kv-k" style="margin-bottom:6px">IPv4 Prefixes</div>
      <div class="sub-list">${asn.ipv4_prefixes.map(p=>`<div class="sub-item">${esc(p)}</div>`).join('')}</div>`:''}
    `);

  return out;
}

// ── Domain ───────────────────────────────────────────────────────────────
function summaryDomain(r){
  const w=r.whois||{};
  return sumItem(r.domain,'DOMAIN','cyan') +
    sumItem(w.registrar||'?','REGISTRAR','cyan') +
    sumItem(r.ip_addresses?.[0]||'?','IP','cyan') +
    sumItem((r.subdomains||[]).length,'SUBDOMAINS','cyan') +
    sumItem((r.ssl_certs||[]).length,'SSL CERTS','cyan') +
    sumItem(w.country||'?','COUNTRY','cyan');
}
function renderDomain(r){
  const w=r.whois||{}, http=r.http_headers||{};
  let out='';

  // WHOIS
  out += card('c-whois','📋','WHOIS',w.registrar||'?','cyan',`<div class="kv">
    ${kv('Registrar',w.registrar)}
    ${kv('Created',w.creation_date)}
    ${kv('Expires',w.expiration_date)}
    ${kv('Updated',w.updated_date)}
    ${kv('Organisation',w.org)}
    ${kv('Country',w.country)}
    ${kv('DNSSEC',w.dnssec)}
    ${kvArr('Name Servers',w.name_servers)}
    ${kvArr('Status',w.status?.slice(0,3))}
    ${kvArr('Emails',w.emails)}
  </div>`);

  // DNS
  const dns=r.dns||{};
  const dnsRows = Object.entries(dns).filter(([,v])=>v).map(([t,v])=>
    `<div class="kv-k">DNS ${t}</div><div class="kv-v" style="font-size:11px;white-space:pre-wrap">${esc(v.substring(0,300))}</div>`
  ).join('');
  out += card('c-dns','🔍','DNS RECORDS',Object.values(dns).filter(Boolean).length+' types','cyan',
    `<div class="kv">${dnsRows}</div>`);

  // IPs
  out += card('c-ips','🌐','IP ADDRESSES',(r.ip_addresses||[]).length+' found','cyan',`
    <div class="kv">
      ${(r.ip_addresses||[]).map(ip=>`<div class="kv-k">A Record</div><div class="kv-v cyan">${esc(ip)}</div>`).join('')}
      ${(r.reverse_dns||[]).filter(x=>x.rdns).map(x=>`<div class="kv-k">rDNS ${esc(x.ip)}</div><div class="kv-v">${esc(x.rdns)}</div>`).join('')}
    </div>`);

  // Subdomains
  const subs=r.subdomains||[];
  out += card('c-subs','🌿','SUBDOMAINS (crt.sh)',subs.length+' found','green',
    subs.length ? `<div class="sub-list">${subs.slice(0,40).map(s=>`<div class="sub-item">${esc(s)}</div>`).join('')}</div>`
    : '<div style="color:var(--t3);font-size:12px">No subdomains found in CT logs</div>');

  // SSL Certs
  const certs=r.ssl_certs||[];
  out += card('c-certs','🔒','SSL CERTIFICATES',certs.length+' found','cyan',
    certs.length ? certs.slice(0,8).map(c=>`<div class="cert-item">
      <div class="cert-cn">${esc(c.common_name)}</div>
      <div style="font-size:10px;color:var(--t3)">${esc(c.issuer)} · ${esc(c.not_after)}</div>
    </div>`).join('')
    : '<div style="color:var(--t3);font-size:12px">No SSL certs found</div>');

  // HTTP
  const techs=r.technologies||[];
  out += card('c-http','⚙','HTTP / TECHNOLOGIES',techs.join(' · ')||'?','cyan',`
    <div class="kv">
      ${kv('Status Code',http.status_code,'green')}
      ${kv('Final URL',http.final_url)}
      ${kv('SSL/HTTPS',http.ssl?'Yes':'No',http.ssl?'green':'red')}
      ${kv('Server',http.server||http['server'])}
      ${kv('Powered By',http['x-powered-by'])}
      ${kv('CDN',http['cf-ray']?'Cloudflare CDN':'')}
    </div>
    ${techs.length?`<hr class="div"><div class="sub-list">${techs.map(t=>`<div class="tag found">✓ ${esc(t)}</div>`).join('')}</div>`:''}
  `);

  // Zone transfer
  const zt=r.zone_transfer||{};
  if(zt.allowed){
    out += card('c-zt','⚠','ZONE TRANSFER','VULNERABLE','red',
      `<div style="color:var(--red);margin-bottom:10px;font-size:12px">⚠ Zone transfer allowed — DNS misconfiguration!</div>
       <div class="sub-list">${(zt.records||[]).map(rec=>`<div class="sub-item">${esc(rec)}</div>`).join('')}</div>`);
  }

  return out;
}

// ── Email ────────────────────────────────────────────────────────────────
function summaryEmail(r){
  const bd=r.breach_data||{}, plat=(r.platform_checks||[]).filter(c=>c.found).length;
  return sumItem(r.email,'EMAIL','cyan') +
    sumItem(r.username||'?','USERNAME','cyan') +
    sumItem(bd.breach_count||0,'BREACHES',bd.breach_count?'red':'green') +
    sumItem(plat,'PLATFORMS','cyan') +
    sumItem(r.gravatar?.found?'Yes':'No','GRAVATAR',r.gravatar?.found?'green':'') +
    sumItem(r.smtp_valid?'Yes':'No','MX VALID',r.smtp_valid?'green':'red');
}
function renderEmail(r){
  const bd=r.breach_data||{};
  let out='';

  // Overview
  out += card('c-overview','✉','EMAIL OVERVIEW',r.email,'cyan',`<div class="kv">
    ${kv('Email',r.email,'cyan')}
    ${kv('Username',r.username)}
    ${kv('Domain',r.domain)}
    ${kvArr('Variations',r.variations)}
    ${kvBool('Disposable',r.disposable)}
    ${kv('SMTP Valid',r.smtp_valid?'Yes':'No',r.smtp_valid?'green':'red')}
  </div>
  ${r.mx_records?.length?`<hr class="div"><div class="kv-k" style="margin-bottom:6px">MX Records</div>
    ${r.mx_records.map(m=>`<div style="font-size:11px;color:var(--t2);margin-bottom:3px">· ${esc(m)}</div>`).join('')}`:''}
  `);

  // Gravatar
  const grav=r.gravatar||{};
  out += card('c-grav','🖼','GRAVATAR',grav.found?'FOUND':'NOT FOUND',grav.found?'green':'',
    grav.found?`<div style="display:flex;gap:16px;align-items:flex-start">
      <img src="${esc(grav.avatar_url)}" style="width:64px;height:64px;border:2px solid var(--border2)" onerror="this.style.display='none'">
      <div class="kv" style="flex:1">
        ${kv('Display Name',grav.display_name,'green')}
        ${kvLink('Profile URL',grav.profile_url)}
        ${kv('Hash',grav.hash)}
      </div></div>
      ${grav.accounts?.length?`<hr class="div">`+grav.accounts.map(a=>
        `<div class="sec-row"><span class="sec-label">${esc(a.name)}</span><a class="sec-val" href="${esc(a.url)}" target="_blank">${esc(a.url)}</a></div>`
      ).join(''):''}` : '<div style="color:var(--t3);font-size:12px">No Gravatar profile found</div>');

  // GitHub
  const ghs = r.github_profiles||[];
  out += card('c-gh','🐙','GITHUB PROFILES',ghs.length+' found',ghs.length?'green':'',
    ghs.length ? ghs.map(p=>`<div class="gh-card">
      <img class="gh-av" src="${esc(p.avatar)}" onerror="this.style.display='none'">
      <div class="gh-info">
        <div class="gh-login"><a href="${esc(p.url)}" target="_blank" rel="noopener">@${esc(p.login)}</a></div>
        ${p.name?`<div class="gh-name">${esc(p.name)}</div>`:''}
        ${p.bio?`<div class="gh-name" style="margin-top:4px">${esc(p.bio)}</div>`:''}
        <div class="gh-meta">
          ${p.location?`<span>📍 ${esc(p.location)}</span>`:''}
          ${p.company?`<span>🏢 ${esc(p.company)}</span>`:''}
          ${p.repos?`<span>📁 ${p.repos} repos</span>`:''}
          ${p.followers?`<span>👥 ${p.followers}</span>`:''}
          ${p.twitter?`<span>🐦 @${esc(p.twitter)}</span>`:''}
          ${p.blog?`<a href="${esc(p.blog)}" target="_blank">${esc(p.blog)}</a>`:''}
        </div>
      </div></div>`).join('')
    : '<div style="color:var(--t3);font-size:12px">No GitHub profiles found</div>');

  // Keybase
  const kb=r.keybase||{};
  out += card('c-kb','🔑','KEYBASE',kb.found?'FOUND':'NOT FOUND',kb.found?'green':'',
    kb.found?`<div class="kv" style="margin-bottom:12px">
      ${kv('Username',kb.username,'green')}
      ${kvLink('Profile',kb.profile_url)}
    </div>`+
    (kb.proofs?.map(p=>`<div class="sec-row">
      <span class="sec-icon">·</span>
      <span class="sec-label" style="color:var(--purple)">${esc(p.type)}</span>
      <span class="sec-label">${esc(p.name)}</span>
      ${p.url?`<a class="sec-val" href="${esc(p.url)}" target="_blank">↗</a>`:''}
    </div>`).join('')||'')
    :'<div style="color:var(--t3);font-size:12px">No Keybase identity found</div>');

  // Breaches
  if(bd.breach_count>0){
    out += card('c-breach','🔓','DATA BREACHES',bd.breach_count+' FOUND','red',
      (bd.breaches||[]).map(b=>`<div class="breach-item">
        <div class="breach-name">${esc(b.name)}</div>
        <div class="breach-date">${esc(b.date)}</div>
        <div class="breach-dc">${(b.data_classes||[]).join(' · ')}</div>
        <div class="breach-cnt">${(b.count||0).toLocaleString()} records</div>
      </div>`).join(''));
  }

  // Platforms
  const found_p=(r.platform_checks||[]).filter(c=>c.found);
  const not_p=(r.platform_checks||[]).filter(c=>!c.found);
  const uniNot=[...new Set(not_p.map(c=>c.platform))];
  out += card('c-plat','📡','PLATFORM PRESENCE',found_p.length+' CONFIRMED',found_p.length?'green':'',`
    <div class="plat-grid" style="margin-bottom:12px">
      ${found_p.map(c=>`<div class="plat-chip found">
        <div class="plat-dot"></div>
        <div><div class="plat-name">${esc(c.platform)}</div><div class="plat-user">@${esc(c.username)}</div></div>
        <a href="${esc(c.url)}" target="_blank" style="margin-left:auto;color:var(--cyan);text-decoration:none">↗</a>
      </div>`).join('')}
    </div>
    <details><summary style="font-size:10px;color:var(--t3);cursor:pointer;letter-spacing:1px">NOT FOUND (${uniNot.length})</summary>
    <div class="plat-grid" style="margin-top:10px">${uniNot.map(pl=>`<div class="plat-chip not"><div class="plat-dot"></div><div class="plat-name">${esc(pl)}</div></div>`).join('')}</div>
    </details>`);

  // Public URLs
  const urls=r.public_urls||[];
  out += card('c-urls','🔍','PUBLIC FOOTPRINT',urls.length+' URLs',urls.length?'cyan':'',
    urls.length?`<div class="url-list">${urls.map((u,i)=>`<div class="url-item">
      <span class="url-idx">${String(i+1).padStart(2,'0')}</span>
      <a href="${esc(u)}" target="_blank" rel="noopener">${esc(u)}</a>
    </div>`).join('')}</div>`
    :'<div style="color:var(--t3);font-size:12px">No public URLs found</div>');

  return out;
}

// ── URL ──────────────────────────────────────────────────────────────────
function summaryURL(r){
  const sc=r.security_score||{}, hi=r.http_info||{}, ssl=r.ssl_info||{};
  return sumItem(r.domain,'DOMAIN','cyan') +
    sumItem(hi.status_code||'?','HTTP STATUS','green') +
    sumItem(sc.grade||'?','SEC GRADE',sc.grade==='A'||sc.grade==='B'?'green':sc.grade==='F'?'red':'yellow') +
    sumItem(r.ip||'?','IP','cyan') +
    sumItem((r.technologies||[]).join(', ')||'?','TECH','cyan') +
    sumItem(ssl.error?'Error':ssl.subject?'Valid':'None','SSL',ssl.subject?'green':ssl.error?'red':'');
}
function renderURL(r){
  const hi=r.http_info||{}, sc=r.security_score||{}, ssl=r.ssl_info||{};
  let out='';

  // Overview
  out += card('c-overview','🌐','HTTP OVERVIEW','HTTP '+hi.status_code,'green',`<div class="kv">
    ${kvLink('Final URL',hi.final_url)}
    ${kv('Status Code',hi.status_code,'green')}
    ${kv('Content Type',hi.content_type)}
    ${kv('IP Address',r.ip,'cyan')}
  </div>`);

  // Redirects
  if(r.redirects?.length){
    out += card('c-redir','↪','REDIRECT CHAIN',r.redirects.length+' hops','yellow',
      r.redirects.map(rd=>`<div class="redir-item">
        <span class="redir-code">${rd.status}</span>
        <span class="redir-url">${esc(rd.url)}</span>
      </div>`).join(''));
  }

  // Technologies
  const techs=r.technologies||[];
  out += card('c-tech','⚙','TECHNOLOGIES',techs.join(' · ')||'None detected','cyan',
    techs.length?`<div class="sub-list">${techs.map(t=>`<div class="tag found">✓ ${esc(t)}</div>`).join('')}</div>`
    :'<div style="color:var(--t3);font-size:12px">No technologies identified</div>');

  // SSL
  out += card('c-ssl','🔒','SSL CERTIFICATE',ssl.error?'ERROR':ssl.subject?'VALID':'N/A',
    ssl.error?'red':ssl.subject?'green':'',
    ssl.error?`<div class="kv-v red">${esc(ssl.error)}</div>` :
    ssl.subject?`<div class="kv">
      ${kv('Subject',ssl.subject,'cyan')}
      ${kv('Issuer',ssl.issuer)}
      ${kv('Issuer CN',ssl.issuer_cn)}
      ${kv('Valid Until',ssl.not_after)}
      ${kv('Not Before',ssl.not_before)}
      ${kvArr('SANs',ssl.san?.slice(0,8))}
    </div>`:'<div style="color:var(--t3);font-size:12px">No SSL info available</div>');

  // Security headers
  const sec=r.security_headers||{};
  const gradeEl = sc.grade?`<span class="grade grade-${sc.grade}">${sc.grade}</span>`:'' ;
  out += card('c-sec','🛡','SECURITY HEADERS',sc.grade?sc.grade+' ('+sc.score+'%)':'?',
    sc.grade==='A'||sc.grade==='B'?'green':sc.grade==='F'?'red':'yellow',
    `<div style="display:flex;align-items:center;margin-bottom:14px">${gradeEl}
      <div><div style="font-size:13px;font-family:var(--font2);font-weight:600">${sc.present||0}/${sc.total||0} headers present</div>
      <div style="font-size:10px;color:var(--t3)">Security header coverage: ${sc.score||0}%</div></div></div>` +
    Object.entries(sec).map(([label,info])=>`<div class="sec-row">
      <span class="sec-icon">${info.present?'✓':'✗'}</span>
      <span class="sec-label" style="color:${info.present?'var(--green)':'var(--red)'}">${esc(label)}</span>
      ${info.value?`<span class="sec-val" title="${esc(info.value)}">${esc(info.value.substring(0,60))}${info.value.length>60?'…':''}</span>`:''}
    </div>`).join(''));

  // URLScan
  const us=r.urlscan||{};
  if(us.total>0){
    out += card('c-us','🔭','URLSCAN.IO',us.total+' scans','cyan',
      (us.scans||[]).map(s=>`<div class="sec-row">
        <span class="sec-icon">·</span>
        <span class="sec-label">${esc(s.date?.split('T')[0]||'')}</span>
        <span class="sec-val">[${esc(s.country)}] ${esc(s.url)}</span>
      </div>`).join(''));
  }

  return out;
}

// ── Summary item helper ──
function sumItem(val, label, cls=''){
  return `<div class="sum-item"><div class="sum-label">${esc(label)}</div>
    <div class="sum-val ${esc(cls)}">${esc(val)}</div></div>`;
}
</script>
</body>
</html>"""

if _FLASK:
    @app.route("/")
    def index():
        return HTML

    @app.route("/api/analyse", methods=["POST"])
    def analyse():
        data   = request.get_json(force=True)
        mode   = data.get("mode","").strip()
        target = data.get("target","").strip()
        if not target:
            return jsonify({"error": "No target provided"}), 400
        try:
            if   mode == "ip":     result = cmd_ip(target, verbose=False)
            elif mode == "domain": result = cmd_domain(target, verbose=False)
            elif mode == "email":  result = cmd_email(target, verbose=False)
            elif mode == "url":    result = cmd_url(target, verbose=False)
            else: return jsonify({"error": "Unknown mode"}), 400
            return jsonify(result)
        except Exception as e:
            return jsonify({"error": str(e)}), 500


def start_ui(open_browser=True):
    if not _FLASK:
        print("Flask not installed. Run:  pip install flask")
        return
    if open_browser:
        import webbrowser
        threading.Timer(1.2, lambda: webbrowser.open(
            f"http://{config.UI_HOST}:{config.UI_PORT}"
        )).start()
    print(f"\n  ◆ CyberOSINT Web UI → http://{config.UI_HOST}:{config.UI_PORT}")
    print("  Press Ctrl+C to stop\n")
    app.run(host=config.UI_HOST, port=config.UI_PORT, debug=False)


if __name__ == "__main__":
    start_ui()
