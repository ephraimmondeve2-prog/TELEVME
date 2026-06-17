# -*- coding: utf-8 -*-
"""
ONDES — Télé libre
Backend Flask : agrégation des chaînes (IPTV-org), proxy HLS/CORS, guide EPG.
Un projet VME.
"""
import os, re, io, gzip, time, threading, sqlite3
from urllib.parse import urljoin, quote, unquote
from datetime import datetime, timezone, timedelta
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET

import requests
import urllib3
from flask import (Flask, request, Response, render_template, jsonify,
                   stream_with_context, send_from_directory, abort)

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)
BASE = os.path.dirname(os.path.abspath(__file__))  # tous les fichiers sont à la racine

# ----------------------------------------------------------------------------
#  Configuration
# ----------------------------------------------------------------------------
RAW = "https://raw.githubusercontent.com/iptv-org/iptv/master/streams/"
LOGOS_CSV = "https://raw.githubusercontent.com/iptv-org/database/master/data/logos.csv"

# Sources EPG (XMLTV) — séparées par des virgules, .gz accepté.
# Par défaut : guide France (couvre les chaînes FR de l'app). Ajoute tes propres
# sources via la variable d'environnement EPG_SOURCES sur Render.
EPG_SOURCES = [s.strip() for s in os.environ.get(
    "EPG_SOURCES",
    "https://epgshare01.online/epgshare01/epg_ripper_FR1.xml.gz"
).split(",") if s.strip()]

BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

# Stockage des favoris : disque persistant Render (DATA_DIR=/data) sinon dossier local.
DATA_DIR = os.environ.get("DATA_DIR", os.path.join(os.path.dirname(__file__), "data"))
try:
    os.makedirs(DATA_DIR, exist_ok=True)
    DB_PATH = os.path.join(DATA_DIR, "ondes.db")
    _db_ok = True
except Exception:
    DB_PATH, _db_ok = None, False
_db_lock = threading.Lock()


def db():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("CREATE TABLE IF NOT EXISTS favs("
                 "device TEXT, key TEXT, ts REAL, PRIMARY KEY(device,key))")
    return conn

COUNTRIES = [
    ("ci", "Côte d'Ivoire", "🇨🇮"), ("fr", "France", "🇫🇷"),
    ("sn", "Sénégal", "🇸🇳"), ("cm", "Cameroun", "🇨🇲"),
    ("cd", "RD Congo", "🇨🇩"), ("ml", "Mali", "🇲🇱"),
    ("bf", "Burkina Faso", "🇧🇫"), ("bj", "Bénin", "🇧🇯"),
    ("tg", "Togo", "🇹🇬"), ("gn", "Guinée", "🇬🇳"),
    ("ga", "Gabon", "🇬🇦"), ("ne", "Niger", "🇳🇪"),
    ("cg", "Congo", "🇨🇬"), ("td", "Tchad", "🇹🇩"),
    ("mg", "Madagascar", "🇲🇬"),
]

# ----------------------------------------------------------------------------
#  Caches
# ----------------------------------------------------------------------------
_channels_cache = {"data": None, "ts": 0}
_channels_lock = threading.Lock()
CHANNELS_TTL = 12 * 3600

_logos_cache = {"data": None, "ts": 0}

_epg_index = {"by_id": {}, "by_name": {}, "ts": 0}
_epg_lock = threading.Lock()
EPG_TTL = 6 * 3600


# ----------------------------------------------------------------------------
#  Utilitaires
# ----------------------------------------------------------------------------
def fetch_text(url, timeout=15):
    r = requests.get(url, timeout=timeout, headers={"User-Agent": BROWSER_UA}, verify=False)
    r.raise_for_status()
    return r.text


def clean_name(n):
    n = re.sub(r"\s*\((\d{3,4}p|SD|HD)\)", "", n, flags=re.I)
    n = re.sub(r"\s*\[[^\]]*\]", "", n)
    return n.strip()


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def parse_m3u(text, country):
    out, cur = [], None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("#EXTINF"):
            name = line.split(",", 1)[1].strip() if "," in line else ""
            idm = re.search(r'tvg-id="([^"]*)"', line)
            logom = re.search(r'tvg-logo="([^"]*)"', line)
            chid = idm.group(1).split("@")[0] if idm else ""
            qm = re.search(r"\((\d{3,4}p)\)", name, re.I)
            cur = {"name": clean_name(name), "country": country, "id": chid,
                   "quality": qm.group(1) if qm else "", "logo": logom.group(1) if logom else ""}
        elif line.startswith("#EXTVLCOPT") and cur is not None:
            if "http-referrer=" in line:
                cur["referrer"] = line.split("http-referrer=", 1)[1].strip()
            elif "http-user-agent=" in line:
                cur["user_agent"] = line.split("http-user-agent=", 1)[1].strip()
        elif line and not line.startswith("#") and cur:
            cur["url"] = line
            out.append(cur)
            cur = None
    return out


def get_logos():
    if _logos_cache["data"] and time.time() - _logos_cache["ts"] < CHANNELS_TTL:
        return _logos_cache["data"]
    logos = {}
    try:
        txt = fetch_text(LOGOS_CSV, timeout=25)
        for line in txt.splitlines()[1:]:
            parts = line.split(",")
            if len(parts) < 2:
                continue
            chid, url = parts[0].strip(), parts[-1].strip()
            if chid and url.startswith("http") and chid not in logos:
                logos[chid] = url
    except Exception:
        pass
    _logos_cache.update(data=logos, ts=time.time())
    return logos


def build_channels():
    logos = get_logos()
    channels, seen = [], set()

    def grab(c):
        code, name, flag = c
        try:
            return code, parse_m3u(fetch_text(RAW + code + ".m3u"), code)
        except Exception:
            return code, []

    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(grab, COUNTRIES))

    order = {c[0]: i for i, c in enumerate(COUNTRIES)}
    results.sort(key=lambda r: order.get(r[0], 99))
    for _, lst in results:
        for ch in lst:
            u = ch.get("url")
            if not u or u in seen:
                continue
            seen.add(u)
            if not ch["logo"] and ch["id"] and ch["id"] in logos:
                ch["logo"] = logos[ch["id"]]
            ch["key"] = ch["country"] + "|" + u
            channels.append(ch)
    return channels


def get_channels():
    with _channels_lock:
        if _channels_cache["data"] and time.time() - _channels_cache["ts"] < CHANNELS_TTL:
            return _channels_cache["data"]
        data = build_channels()
        _channels_cache.update(data=data, ts=time.time())
        return data


# ----------------------------------------------------------------------------
#  EPG (XMLTV)
# ----------------------------------------------------------------------------
def _parse_xmltv_time(s):
    s = s.strip()
    try:
        if " " in s:  # "20240101203000 +0100"
            return datetime.strptime(s, "%Y%m%d%H%M%S %z")
        return datetime.strptime(s, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
    except Exception:
        return None


def load_epg():
    """Charge et indexe les sources XMLTV. Ne conserve que les programmes
    récents/à venir pour limiter la mémoire. Toute erreur est silencieuse."""
    by_id, by_name = {}, {}
    now = datetime.now(timezone.utc)
    horizon = now + timedelta(hours=30)
    floor = now - timedelta(hours=6)
    chan_names = {}  # xmltv channel id -> normalized display-name

    for src in EPG_SOURCES:
        try:
            r = requests.get(src, timeout=30, headers={"User-Agent": BROWSER_UA}, verify=False, stream=True)
            r.raise_for_status()
            raw = r.content
            if src.endswith(".gz") or raw[:2] == b"\x1f\x8b":
                raw = gzip.decompress(raw)
            ctx = ET.iterparse(io.BytesIO(raw), events=("end",))
            for _, el in ctx:
                tag = el.tag.lower()
                if tag == "channel":
                    cid = el.get("id", "")
                    dn = el.findtext("display-name") or ""
                    if cid and dn:
                        chan_names[cid] = norm(dn)
                    el.clear()
                elif tag == "programme":
                    start = _parse_xmltv_time(el.get("start", ""))
                    stop = _parse_xmltv_time(el.get("stop", ""))
                    if not start or not stop or stop < floor or start > horizon:
                        el.clear(); continue
                    cid = el.get("channel", "")
                    title = (el.findtext("title") or "").strip()
                    desc = (el.findtext("desc") or "").strip()
                    rec = (start, stop, title, desc)
                    by_id.setdefault(cid, []).append(rec)
                    el.clear()
        except Exception:
            continue

    for cid, progs in by_id.items():
        progs.sort(key=lambda p: p[0])
        nm = chan_names.get(cid)
        if nm:
            by_name.setdefault(nm, progs)
    return by_id, by_name


def get_epg_index():
    with _epg_lock:
        if _epg_index["ts"] and time.time() - _epg_index["ts"] < EPG_TTL:
            return _epg_index
        by_id, by_name = load_epg()
        _epg_index.update(by_id=by_id, by_name=by_name, ts=time.time())
        return _epg_index


def epg_now_next(chid, name):
    idx = get_epg_index()
    progs = idx["by_id"].get(chid) or idx["by_name"].get(norm(name))
    if not progs:
        return None
    now = datetime.now(timezone.utc)
    cur, upcoming = None, []
    for start, stop, title, desc in progs:
        if start <= now < stop:
            cur = (start, stop, title, desc)
        elif start >= now and len(upcoming) < 4:
            upcoming.append((start, stop, title, desc))
    if not cur and not upcoming:
        return None

    def fmt(p):
        return {"start": p[0].isoformat(), "stop": p[1].isoformat(),
                "title": p[2], "desc": p[3][:240]}
    return {"now": fmt(cur) if cur else None,
            "next": [fmt(p) for p in upcoming]}


# ----------------------------------------------------------------------------
#  Proxy HLS / CORS
# ----------------------------------------------------------------------------
def cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "*"
    return resp


def proxify(u, seg, ref="", ua=""):
    base = "/api/seg" if seg else "/api/stream"
    q = "?url=" + quote(u, safe="")
    if ref:
        q += "&ref=" + quote(ref, safe="")
    if ua:
        q += "&ua=" + quote(ua, safe="")
    return base + q


def rewrite_playlist(text, base_url, ref="", ua=""):
    lines = []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            lines.append(line); continue
        if s.startswith("#"):
            if 'URI="' in s:
                def repl(m):
                    return 'URI="%s"' % proxify(urljoin(base_url, m.group(1)), True, ref, ua)
                lines.append(re.sub(r'URI="([^"]+)"', repl, s))
            else:
                lines.append(line)
        else:
            u = urljoin(base_url, s)
            is_pl = ".m3u8" in u.split("?")[0].lower()
            lines.append(proxify(u, not is_pl, ref, ua))
    return "\n".join(lines)


def upstream_headers(ref, ua):
    h = {"User-Agent": ua or BROWSER_UA}
    if ref:
        h["Referer"] = ref
    return h


@app.route("/api/stream")
def api_stream():
    url = request.args.get("url", "")
    if not url.startswith("http"):
        return cors(Response("bad url", status=400))
    url = unquote(url)
    ref = request.args.get("ref", "")
    ua = request.args.get("ua", "")
    try:
        r = requests.get(url, timeout=15, headers=upstream_headers(ref, ua),
                         verify=False, allow_redirects=True)
    except Exception as e:
        return cors(Response("upstream error: %s" % e, status=502))

    ct = r.headers.get("Content-Type", "").lower()
    body = r.content
    looks_pl = body[:7] == b"#EXTM3U" or "mpegurl" in ct or url.split("?")[0].lower().endswith(".m3u8")
    if looks_pl:
        rewritten = rewrite_playlist(body.decode("utf-8", "ignore"), r.url, ref, ua)
        return cors(Response(rewritten, content_type="application/vnd.apple.mpegurl"))
    return cors(Response(body, content_type=ct or "application/octet-stream"))


@app.route("/api/seg")
def api_seg():
    url = request.args.get("url", "")
    if not url.startswith("http"):
        return cors(Response("bad url", status=400))
    url = unquote(url)
    ref = request.args.get("ref", "")
    ua = request.args.get("ua", "")
    headers = upstream_headers(ref, ua)
    if "Range" in request.headers:
        headers["Range"] = request.headers["Range"]
    try:
        r = requests.get(url, timeout=20, headers=headers, verify=False, stream=True, allow_redirects=True)
    except Exception as e:
        return cors(Response("upstream error: %s" % e, status=502))

    ct = r.headers.get("Content-Type", "application/octet-stream")
    if ct.lower().find("mpegurl") >= 0 or url.split("?")[0].lower().endswith(".m3u8"):
        rewritten = rewrite_playlist(r.text, r.url, ref, ua)
        return cors(Response(rewritten, content_type="application/vnd.apple.mpegurl"))

    def gen():
        for chunk in r.iter_content(chunk_size=65536):
            if chunk:
                yield chunk
    resp = Response(stream_with_context(gen()), content_type=ct, status=r.status_code)
    for h in ("Content-Length", "Accept-Ranges", "Content-Range"):
        if h in r.headers:
            resp.headers[h] = r.headers[h]
    return cors(resp)


# ----------------------------------------------------------------------------
#  API
# ----------------------------------------------------------------------------
@app.route("/api/channels")
def api_channels():
    ch = get_channels()
    meta = [{"code": c[0], "name": c[1], "flag": c[2]} for c in COUNTRIES]
    return cors(jsonify({"channels": ch, "count": len(ch), "countries": meta}))


@app.route("/api/epg")
def api_epg():
    chid = request.args.get("id", "")
    name = request.args.get("name", "")
    data = None
    try:
        data = epg_now_next(chid, name)
    except Exception:
        data = None
    return cors(jsonify({"epg": data, "configured": bool(EPG_SOURCES)}))


@app.route("/api/health")
def health():
    return jsonify({"ok": True, "channels_cached": bool(_channels_cache["data"]),
                    "epg_sources": len(EPG_SOURCES), "storage": _db_ok})


# ----- Favoris synchronisés (par "code de synchronisation" = device) -----
@app.route("/api/favs", methods=["GET", "POST"])
def api_favs():
    if not _db_ok:
        return cors(jsonify({"ok": False, "favs": [], "storage": False}))
    if request.method == "GET":
        dev = request.args.get("device", "").strip()
        if not dev:
            return cors(jsonify({"favs": []}))
        with _db_lock, db() as c:
            rows = [r[0] for r in c.execute("SELECT key FROM favs WHERE device=?", (dev,))]
        return cors(jsonify({"favs": rows}))

    j = request.get_json(force=True, silent=True) or {}
    dev = (j.get("device") or "").strip()
    if not dev:
        return cors(jsonify({"ok": False, "error": "device requis"}))
    action = j.get("action", "")
    keys = j.get("keys") or ([j["key"]] if j.get("key") else [])
    with _db_lock, db() as c:
        if action == "remove":
            for k in keys:
                c.execute("DELETE FROM favs WHERE device=? AND key=?", (dev, k))
        else:  # add / sync
            for k in keys:
                c.execute("INSERT OR IGNORE INTO favs VALUES(?,?,?)", (dev, k, time.time()))
        c.commit()
        rows = [r[0] for r in c.execute("SELECT key FROM favs WHERE device=?", (dev,))]
    return cors(jsonify({"ok": True, "favs": rows}))


@app.route("/sw.js")
def service_worker():
    resp = send_from_directory(BASE, "sw.js")
    resp.headers["Content-Type"] = "application/javascript"
    resp.headers["Service-Worker-Allowed"] = "/"
    resp.headers["Cache-Control"] = "no-cache"
    return resp


@app.route("/manifest.json")
def manifest_root():
    return send_from_directory(BASE, "manifest.json")


@app.route("/favicon.ico")
def favicon():
    return send_from_directory(BASE, "favicon-64.png")


# Icônes PWA servies depuis la racine (structure à plat)
_ASSETS = {"icon-192.png", "icon-512.png", "icon-maskable-512.png",
           "apple-touch-180.png", "favicon-64.png"}


@app.route("/<fname>")
def asset(fname):
    if fname in _ASSETS:
        return send_from_directory(BASE, fname)
    abort(404)


@app.route("/")
def index():
    return send_from_directory(BASE, "index.html")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False, threaded=True)
