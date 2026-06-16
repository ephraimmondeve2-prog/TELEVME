<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#0a0c12">
<link rel="manifest" href="/manifest.json">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/static/icons/apple-touch-180.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="ONDES">
<title>ONDES — Télé libre</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700;800&family=Inter:wght@400;500;600&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/hls.js/1.5.13/hls.min.js"></script>
<style>
  :root{
    --bg:#0a0c12;--bg-grad:#0d1019;--panel:#11151f;--panel-2:#161b27;
    --line:rgba(255,255,255,.07);--line-2:rgba(255,255,255,.12);
    --txt:#e9ecf3;--muted:#8b94a8;--muted-2:#5b6477;
    --amber:#ff7a33;--amber-soft:rgba(255,122,51,.14);
    --live:#28d17e;--live-soft:rgba(40,209,126,.14);
    --blue:#5b8def;--radius:16px;
  }
  *{box-sizing:border-box;margin:0;padding:0}
  html,body{height:100%}
  body{
    font-family:'Inter',system-ui,sans-serif;
    background:
      radial-gradient(1200px 600px at 80% -10%, rgba(255,122,51,.06), transparent 60%),
      radial-gradient(900px 500px at 0% 0%, rgba(40,209,126,.05), transparent 55%),
      linear-gradient(180deg,var(--bg-grad),var(--bg));
    background-attachment:fixed;color:var(--txt);
    -webkit-font-smoothing:antialiased;min-height:100vh;
  }
  ::selection{background:var(--amber);color:#1a0d04}

  /* Header */
  header{position:sticky;top:0;z-index:40;backdrop-filter:blur(18px);
    background:linear-gradient(180deg,rgba(10,12,18,.92),rgba(10,12,18,.62));
    border-bottom:1px solid var(--line);padding:13px 20px;display:flex;align-items:center;gap:14px}
  .brand{display:flex;align-items:baseline;gap:10px;flex-shrink:0}
  .brand .mark{font-family:'Sora',sans-serif;font-weight:800;letter-spacing:.14em;font-size:22px;
    background:linear-gradient(92deg,#fff 20%,var(--amber));-webkit-background-clip:text;background-clip:text;color:transparent}
  .brand .sub{font-family:'Space Mono',monospace;font-size:10.5px;color:var(--muted-2);letter-spacing:.18em;text-transform:uppercase}
  .eqwrap{display:flex;align-items:flex-end;gap:2.5px;height:18px}
  .eqwrap span{width:3px;background:var(--amber);border-radius:2px;animation:eq 1.1s ease-in-out infinite}
  .eqwrap span:nth-child(2){animation-delay:.18s}.eqwrap span:nth-child(3){animation-delay:.36s}.eqwrap span:nth-child(4){animation-delay:.10s}
  @keyframes eq{0%,100%{height:4px}50%{height:16px}}
  header .spacer{flex:1}
  .clock{font-family:'Space Mono',monospace;font-size:12.5px;color:var(--muted);letter-spacing:.06em;white-space:nowrap}
  .clock b{color:var(--txt)}
  .count{font-family:'Space Mono',monospace;font-size:11px;color:var(--muted);border:1px solid var(--line);border-radius:99px;padding:5px 11px;white-space:nowrap}
  .count b{color:var(--amber)}
  @media(max-width:620px){.clock{display:none}}

  .shell{max-width:1320px;margin:0 auto;padding:20px;display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:22px;align-items:start}
  @media(max-width:940px){.shell{grid-template-columns:1fr;gap:16px;padding:14px}}

  /* Player */
  .stage{position:sticky;top:76px}
  @media(max-width:940px){.stage{position:relative;top:0}}
  .screen{position:relative;width:100%;aspect-ratio:16/9;background:#000;border-radius:var(--radius);overflow:hidden;border:1px solid var(--line-2);box-shadow:0 30px 80px -30px rgba(0,0,0,.8)}
  .screen:fullscreen{border-radius:0;aspect-ratio:auto;width:100vw;height:100vh}
  .screen video{width:100%;height:100%;object-fit:contain;background:#000;display:block}
  .screen:fullscreen video{height:100vh}
  .scan{position:absolute;inset:0;pointer-events:none;background:repeating-linear-gradient(0deg,rgba(255,255,255,.022) 0 1px,transparent 1px 3px);mix-blend-mode:overlay;opacity:.5}
  .fsbtn{position:absolute;bottom:12px;right:12px;z-index:5;width:38px;height:38px;border-radius:10px;border:1px solid var(--line-2);
    background:rgba(8,9,13,.6);backdrop-filter:blur(8px);color:#fff;font-size:17px;cursor:pointer;display:grid;place-items:center;transition:.15s;opacity:0}
  .screen:hover .fsbtn,.screen:fullscreen .fsbtn{opacity:1}
  .fsbtn:hover{background:var(--amber);border-color:var(--amber);color:#1a0d04}
  .placeholder{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;text-align:center;padding:24px}
  .placeholder .dot{width:54px;height:54px;border-radius:50%;border:1.5px solid var(--line-2);display:grid;place-items:center;color:var(--amber);font-size:22px}
  .placeholder p{color:var(--muted);font-size:14px;max-width:280px;line-height:1.5}
  .placeholder small{color:var(--muted-2);font-family:'Space Mono',monospace;font-size:11px;letter-spacing:.1em}
  .spinner{width:40px;height:40px;border-radius:50%;border:3px solid rgba(255,255,255,.12);border-top-color:var(--amber);animation:spin .8s linear infinite}
  @keyframes spin{to{transform:rotate(360deg)}}
  .errbox{position:absolute;inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;gap:12px;text-align:center;padding:28px;background:rgba(8,9,13,.85)}
  .errbox.show{display:flex}
  .errbox .ic{font-size:30px}
  .errbox h4{font-family:'Sora',sans-serif;font-weight:700;font-size:15px}
  .errbox p{color:var(--muted);font-size:13px;max-width:320px;line-height:1.55}
  .errbox button{margin-top:4px;background:var(--amber-soft);border:1px solid rgba(255,122,51,.4);color:var(--amber);padding:9px 16px;border-radius:10px;font-family:inherit;font-size:13px;font-weight:600;cursor:pointer}
  .errbox button:hover{background:var(--amber);color:#1a0d04}

  /* Now bar */
  .nowbar{display:flex;align-items:center;gap:12px;margin-top:14px;padding:12px 14px;background:var(--panel);border:1px solid var(--line);border-radius:13px;min-height:62px}
  .nowbar .logo{width:42px;height:42px;border-radius:10px;flex-shrink:0;background:var(--panel-2);display:grid;place-items:center;overflow:hidden;font-family:'Sora',sans-serif;font-weight:700;font-size:15px}
  .nowbar .logo img{width:100%;height:100%;object-fit:contain}
  .nowbar .meta{flex:1;min-width:0}
  .nowbar .meta .nm{font-family:'Sora',sans-serif;font-weight:600;font-size:15px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .nowbar .meta .ctx{font-size:12px;color:var(--muted);margin-top:2px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
  .liveind{display:inline-flex;align-items:center;gap:6px;font-family:'Space Mono',monospace;font-size:10.5px;letter-spacing:.12em;color:var(--live);background:var(--live-soft);border:1px solid rgba(40,209,126,.25);padding:4px 9px;border-radius:99px;text-transform:uppercase}
  .liveind .pls{width:7px;height:7px;border-radius:50%;background:var(--live);animation:pulse 1.4s ease-in-out infinite}
  @keyframes pulse{0%,100%{opacity:1;box-shadow:0 0 0 0 rgba(40,209,126,.5)}50%{opacity:.5;box-shadow:0 0 0 5px rgba(40,209,126,0)}}
  .nowbar.idle .liveind{display:none}
  .srcpill{font-family:'Space Mono',monospace;font-size:9.5px;letter-spacing:.1em;padding:3px 8px;border-radius:99px;text-transform:uppercase;border:1px solid var(--line);color:var(--muted)}
  .srcpill.proxy{color:var(--blue);border-color:rgba(91,141,239,.35);background:rgba(91,141,239,.12)}
  .srcpill.direct{color:var(--live);border-color:rgba(40,209,126,.3)}

  /* EPG */
  .epg{margin-top:12px;display:none;gap:12px;grid-template-columns:1fr;background:var(--panel);border:1px solid var(--line);border-radius:13px;padding:14px}
  .epg.show{display:grid}
  .epg-label{font-family:'Space Mono',monospace;font-size:9.5px;letter-spacing:.18em;color:var(--amber);text-transform:uppercase;display:block;margin-bottom:7px}
  .epg-now .et{font-family:'Sora',sans-serif;font-weight:600;font-size:14.5px;line-height:1.3}
  .epg-now .ed{font-size:12.5px;color:var(--muted);margin-top:4px;line-height:1.5}
  .epg-time{font-family:'Space Mono',monospace;font-size:11px;color:var(--muted-2);margin-top:6px}
  .epg-prog{height:4px;border-radius:99px;background:var(--line);margin-top:8px;overflow:hidden}
  .epg-prog i{display:block;height:100%;background:linear-gradient(90deg,var(--amber),#ffb27a);border-radius:99px;transition:width .6s}
  .epg-next{border-top:1px solid var(--line);padding-top:11px}
  .epg-next ul{list-style:none;display:flex;flex-direction:column;gap:7px}
  .epg-next li{display:flex;align-items:center;gap:10px;font-size:12.5px}
  .epg-next .t{font-family:'Space Mono',monospace;color:var(--muted-2);flex-shrink:0;width:42px}
  .epg-next .p{flex:1;color:var(--txt);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .rem{flex-shrink:0;width:27px;height:27px;display:grid;place-items:center;border-radius:7px;border:1px solid var(--line);background:transparent;color:var(--muted-2);cursor:pointer;transition:.15s;padding:0}
  .rem:hover{color:var(--amber);border-color:rgba(255,122,51,.4)}
  .rem.on{color:var(--amber);border-color:rgba(255,122,51,.4);background:var(--amber-soft)}
  .epg-empty{font-size:12.5px;color:var(--muted-2);font-style:italic}

  .toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%) translateY(20px);background:var(--panel-2);border:1px solid var(--line-2);color:var(--txt);padding:11px 18px;border-radius:11px;font-size:13px;z-index:60;opacity:0;transition:.25s;box-shadow:0 12px 30px -10px rgba(0,0,0,.6);max-width:90vw;pointer-events:none}
  .toast.show{opacity:1;transform:translateX(-50%) translateY(0)}

  /* Tuner */
  .tuner{display:flex;flex-direction:column;gap:12px;margin-bottom:14px}
  .searchrow{display:flex;gap:10px;flex-wrap:wrap}
  .search{flex:1;min-width:180px;display:flex;align-items:center;gap:9px;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:0 13px}
  .search:focus-within{border-color:var(--amber);box-shadow:0 0 0 3px var(--amber-soft)}
  .search svg{flex-shrink:0;color:var(--muted-2)}
  .search input{flex:1;background:none;border:none;outline:none;color:var(--txt);font-size:14px;font-family:inherit;padding:12px 0}
  .search input::placeholder{color:var(--muted-2)}
  .tbtn{flex-shrink:0;display:flex;align-items:center;gap:7px;background:var(--panel);border:1px solid var(--line);color:var(--muted);border-radius:12px;padding:0 14px;font-size:13px;font-weight:500;cursor:pointer;transition:.18s;font-family:inherit}
  .tbtn:hover{border-color:var(--line-2);color:var(--txt)}
  .tbtn.on{background:var(--amber-soft);border-color:rgba(255,122,51,.4);color:var(--amber)}
  .tbtn.proxy.on{background:rgba(91,141,239,.14);border-color:rgba(91,141,239,.4);color:var(--blue)}
  .chips{display:flex;gap:8px;overflow-x:auto;padding-bottom:4px;scrollbar-width:thin}
  .chips::-webkit-scrollbar{height:5px}.chips::-webkit-scrollbar-thumb{background:var(--line-2);border-radius:9px}
  .chip{flex-shrink:0;display:flex;align-items:center;gap:7px;background:var(--panel);border:1px solid var(--line);color:var(--muted);border-radius:99px;padding:8px 14px;font-size:13px;font-weight:500;cursor:pointer;transition:.16s;white-space:nowrap;font-family:inherit}
  .chip:hover{border-color:var(--line-2);color:var(--txt)}
  .chip.on{background:#fff;border-color:#fff;color:#11151f;font-weight:600}
  .chip .fl{font-size:14px}
  .chip .n{font-family:'Space Mono',monospace;font-size:10.5px;opacity:.6}

  .gridhead{display:flex;align-items:baseline;justify-content:space-between;margin-bottom:11px}
  .gridhead h3{font-family:'Sora',sans-serif;font-weight:700;font-size:14px}
  .gridhead span{font-family:'Space Mono',monospace;font-size:11px;color:var(--muted-2)}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:11px}
  .card{position:relative;background:var(--panel);border:1px solid var(--line);border-radius:13px;padding:12px;cursor:pointer;transition:.16s;overflow:hidden}
  .card:hover{border-color:var(--line-2);transform:translateY(-2px);background:var(--panel-2)}
  .card.active{border-color:var(--amber);background:var(--amber-soft)}
  .card .thumb{width:100%;aspect-ratio:16/10;background:#0c0f16;border-radius:9px;display:grid;place-items:center;overflow:hidden;margin-bottom:10px;position:relative}
  .card .thumb img{max-width:78%;max-height:74%;object-fit:contain}
  .card .mono{font-family:'Sora',sans-serif;font-weight:800;font-size:26px;letter-spacing:-.02em}
  .card .qual{position:absolute;top:6px;right:6px;font-family:'Space Mono',monospace;font-size:9px;background:rgba(0,0,0,.55);border:1px solid var(--line);color:#cdd3df;padding:2px 6px;border-radius:6px}
  .card .name{font-size:13px;font-weight:600;line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;padding-right:18px}
  .card .sub{font-size:11px;color:var(--muted);margin-top:3px;display:flex;align-items:center;gap:5px}
  .star{position:absolute;top:11px;right:11px;width:26px;height:26px;display:grid;place-items:center;border-radius:8px;color:var(--muted-2);background:rgba(0,0,0,.3);transition:.15s;z-index:2}
  .star:hover{color:var(--amber);background:rgba(0,0,0,.5)}
  .star.on{color:var(--amber)}

  .skeleton{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:11px}
  .sk{background:var(--panel);border:1px solid var(--line);border-radius:13px;padding:12px}
  .sk .a{width:100%;aspect-ratio:16/10;border-radius:9px;background:linear-gradient(100deg,#10141d,#171c28,#10141d);background-size:200% 100%;animation:shim 1.3s linear infinite;margin-bottom:10px}
  .sk .b{height:11px;width:70%;border-radius:4px;background:#171c28}
  @keyframes shim{to{background-position:-200% 0}}
  .empty{text-align:center;padding:50px 20px;color:var(--muted)}
  .empty .ic{font-size:32px;margin-bottom:10px}

  /* Sync favoris */
  .syncbar{margin-top:6px}
  .synctoggle{background:none;border:none;color:var(--muted-2);font-family:'Space Mono',monospace;font-size:11px;letter-spacing:.04em;cursor:pointer;padding:6px 0;display:inline-flex;align-items:center;gap:6px;transition:.15s}
  .synctoggle:hover{color:var(--amber)}
  .syncpanel{display:none;margin-top:8px;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:13px;flex-direction:column;gap:9px}
  .syncpanel.show{display:flex}
  .syncrow{display:flex;align-items:center;gap:8px}
  .syncrow>span{font-size:12px;color:var(--muted);flex-shrink:0}
  .syncrow code{font-family:'Space Mono',monospace;font-size:13px;color:var(--amber);background:var(--amber-soft);padding:5px 10px;border-radius:7px;letter-spacing:.08em;flex:1}
  .syncrow input{flex:1;background:#0c0f16;border:1px solid var(--line);border-radius:8px;color:var(--txt);font-family:'Space Mono',monospace;font-size:12px;padding:7px 10px;outline:none}
  .syncrow input:focus{border-color:var(--amber)}
  .syncrow button{background:var(--panel-2);border:1px solid var(--line-2);color:var(--txt);border-radius:8px;padding:7px 12px;font-size:12px;font-family:inherit;cursor:pointer;transition:.15s;flex-shrink:0}
  .syncrow button:hover{background:var(--amber);border-color:var(--amber);color:#1a0d04}
  .synchint{font-size:11px;color:var(--muted-2);line-height:1.5}
  .synctoast{font-size:11px;color:var(--live)}

  footer.credit{max-width:1320px;margin:10px auto 26px;padding:18px 20px;display:flex;align-items:center;gap:14px;border-top:1px solid var(--line)}
  .vme{width:46px;height:46px;border-radius:12px;flex-shrink:0;display:grid;place-items:center;font-family:'Sora',sans-serif;font-weight:800;font-size:15px;letter-spacing:.04em;color:#1a0d04;background:linear-gradient(135deg,var(--amber),#ffb27a);box-shadow:0 8px 24px -8px rgba(255,122,51,.5)}
  .credit .legal{font-size:11px;color:var(--muted-2);line-height:1.6;max-width:560px}
  @media(max-width:620px){.credit .legal{display:none}}
  .loadbar{position:fixed;top:0;left:0;height:2px;background:var(--amber);width:0;z-index:50;transition:width .3s ease;box-shadow:0 0 10px var(--amber)}
  @media (prefers-reduced-motion: reduce){*{animation-duration:.01ms!important;transition-duration:.05ms!important}}
</style>
</head>
<body>
<div class="loadbar" id="loadbar"></div>

<header>
  <div class="brand">
    <span class="mark">ONDES</span>
    <div class="eqwrap"><span></span><span></span><span></span><span></span></div>
    <span class="sub">télé&nbsp;libre</span>
  </div>
  <div class="spacer"></div>
  <span class="clock" id="clock"></span>
  <span class="count" id="count"><b>···</b> chaînes</span>
</header>

<div class="shell">
  <!-- PLAYER -->
  <div class="stage">
    <div class="screen" id="screen">
      <video id="video" playsinline controls></video>
      <div class="scan"></div>
      <button class="fsbtn" id="fsbtn" title="Plein écran">⛶</button>
      <div class="placeholder" id="placeholder">
        <div class="dot">▶</div>
        <p>Choisis une chaîne dans la grille pour lancer la diffusion en direct.</p>
        <small>SIGNAL · EN ATTENTE</small>
      </div>
      <div class="errbox" id="errbox">
        <div class="ic">📡</div>
        <h4>Signal indisponible</h4>
        <p id="errmsg">Cette chaîne ne répond pas. Essaie le proxy ou une autre chaîne.</p>
        <button id="retryproxy">Réessayer via le proxy</button>
      </div>
    </div>

    <div class="nowbar idle" id="nowbar">
      <div class="logo" id="nowlogo">📺</div>
      <div class="meta">
        <div class="nm" id="nowname">Aucune chaîne</div>
        <div class="ctx" id="nowctx">
          <span class="liveind"><span class="pls"></span>En direct</span>
          <span id="nowextra"></span>
          <span class="srcpill" id="srcpill" style="display:none"></span>
        </div>
      </div>
    </div>

    <div class="epg" id="epg">
      <div class="epg-now" id="epgnow"></div>
      <div class="epg-next" id="epgnext"></div>
    </div>
  </div>

  <!-- BROWSER -->
  <div class="browser">
    <div class="tuner">
      <div class="searchrow">
        <label class="search">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg>
          <input id="search" type="text" placeholder="Rechercher une chaîne…" autocomplete="off">
        </label>
        <button class="tbtn" id="favbtn">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m12 17.3-6.2 3.7 1.6-7L2 9.3l7.1-.6L12 2l2.9 6.7 7.1.6-5.4 4.7 1.6 7z"/></svg>
          Favoris
        </button>
        <button class="tbtn proxy" id="proxybtn" title="Forcer tous les flux via le proxy serveur">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
          Proxy
        </button>
      </div>
      <div class="chips" id="chips"></div>
    </div>

    <div class="gridhead">
      <h3 id="gridtitle">Chaînes</h3>
      <span id="gridcount"></span>
    </div>

    <div class="skeleton" id="skeleton"></div>
    <div class="grid" id="grid"></div>
    <div class="empty" id="empty" style="display:none">
      <div class="ic">🔍</div>
      <p id="emptymsg">Aucune chaîne ne correspond.</p>
    </div>

    <div class="syncbar" id="syncbar" style="display:none">
      <button class="synctoggle" id="synctoggle">⟳ synchroniser mes favoris</button>
      <div class="syncpanel" id="syncpanel">
        <div class="syncrow"><span>Mon code</span><code id="mycode">····</code><button id="copycode">Copier</button></div>
        <div class="syncrow"><input id="importinput" placeholder="Coller un code d'un autre appareil…" autocomplete="off"><button id="importbtn">Importer</button></div>
        <p class="synchint" id="synchint">Saisis ce code sur ton téléphone (ou un autre navigateur) pour y retrouver tes favoris.</p>
      </div>
    </div>
  </div>
</div>

<div class="toast" id="toast"></div>

<footer class="credit">
  <div class="vme">VME</div>
  <div class="legal">
    ONDES agrège uniquement des flux <b>publics et librement diffusés</b> (projet open-source IPTV-org).
    Aucun abonnement, aucun contournement.
  </div>
</footer>

<script>
const TILE_COLORS=['#ff7a33','#28d17e','#5b8def','#e25b8f','#c178e8','#e8b13a','#3ec9c9','#ff5d5d'];
let FLAG={}, CNAME={};

const store=(()=>{try{localStorage.setItem('_t','1');localStorage.removeItem('_t');return localStorage;}catch(e){const m={};return{getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=v,removeItem:k=>delete m[k]};}})();
let favs=new Set(JSON.parse(store.getItem('ondes_favs')||'[]'));
const saveFavs=()=>store.setItem('ondes_favs',JSON.stringify([...favs]));
let proxyMode=store.getItem('ondes_proxy')==='1';

// Code d'appareil pour la synchronisation des favoris
function newCode(){const c='ABCDEFGHJKLMNPQRSTUVWXYZ23456789';let s='';for(let i=0;i<8;i++){if(i===4)s+='-';s+=c[Math.floor(Math.random()*c.length)];}return s;}
let deviceId=store.getItem('ondes_device');
if(!deviceId){deviceId=newCode();store.setItem('ondes_device',deviceId);}
let syncEnabled=false;

// Rappels de programmes (notifications locales)
let reminderList=JSON.parse(store.getItem('ondes_reminders')||'[]');
let reminders=new Set(reminderList.map(r=>r.id));
const saveReminders=()=>store.setItem('ondes_reminders',JSON.stringify(reminderList));

let CHANNELS=[], activeCountry='all', showFavs=false, query='', currentKey=null, current=null;

const bar=document.getElementById('loadbar');
function setBar(p){bar.style.width=p+'%';if(p>=100)setTimeout(()=>bar.style.width='0',400);}

async function init(){
  setBar(20);
  try{
    const r=await fetch('/api/channels');
    const d=await r.json();
    CHANNELS=d.channels||[];
    (d.countries||[]).forEach(c=>{FLAG[c.code]=c.flag;CNAME[c.code]=c.name;});
    buildChips(d.countries||[]);
    document.getElementById('count').innerHTML='<b>'+CHANNELS.length+'</b> chaînes';
  }catch(e){
    document.getElementById('skeleton').style.display='none';
    document.getElementById('empty').style.display='block';
    document.getElementById('emptymsg').textContent="Impossible de charger les chaînes. Réessaie dans un instant (le serveur démarre peut-être).";
    setBar(100);return;
  }
  setBar(70);
  document.getElementById('skeleton').style.display='none';
  if(proxyMode)document.getElementById('proxybtn').classList.add('on');
  render();
  initSync();
  setBar(100);
}

function buildChips(countries){
  const el=document.getElementById('chips');el.innerHTML='';
  const all=document.createElement('button');all.className='chip on';all.dataset.c='all';
  all.innerHTML='<span class="fl">🌍</span> Tous';el.appendChild(all);
  for(const c of countries){
    const b=document.createElement('button');b.className='chip';b.dataset.c=c.code;
    b.innerHTML=`<span class="fl">${c.flag}</span> ${c.name} <span class="n" data-n></span>`;el.appendChild(b);
  }
  el.addEventListener('click',e=>{const chip=e.target.closest('.chip');if(!chip)return;
    activeCountry=chip.dataset.c;[...el.children].forEach(x=>x.classList.toggle('on',x===chip));render();});
}

function filtered(){
  let list=CHANNELS;
  if(activeCountry!=='all')list=list.filter(c=>c.country===activeCountry);
  if(showFavs)list=list.filter(c=>favs.has(c.key));
  if(query){const q=query.toLowerCase();list=list.filter(c=>c.name.toLowerCase().includes(q));}
  return list;
}

function render(){
  const byC={};for(const c of CHANNELS)byC[c.country]=(byC[c.country]||0)+1;
  document.querySelectorAll('#chips .chip').forEach(ch=>{const n=ch.querySelector('[data-n]');if(n)n.textContent=byC[ch.dataset.c]?'· '+byC[ch.dataset.c]:'';});
  const list=filtered();
  const grid=document.getElementById('grid'),empty=document.getElementById('empty');
  document.getElementById('gridcount').textContent=list.length+' résultats';
  document.getElementById('gridtitle').textContent=showFavs?'Mes favoris':activeCountry==='all'?'Toutes les chaînes':CNAME[activeCountry];
  if(!list.length){grid.innerHTML='';empty.style.display='block';
    document.getElementById('emptymsg').textContent=showFavs&&favs.size===0?"Aucun favori. Touche l'étoile sur une chaîne.":"Aucune chaîne ne correspond.";return;}
  empty.style.display='none';grid.innerHTML='';
  const frag=document.createDocumentFragment();
  for(const c of list){
    const card=document.createElement('div');card.className='card'+(c.key===currentKey?' active':'');
    const color=TILE_COLORS[Math.abs(hash(c.name))%TILE_COLORS.length];
    const initials=c.name.replace(/[^A-Za-z0-9 ]/g,'').split(' ').filter(Boolean).slice(0,2).map(w=>w[0]).join('').toUpperCase()||'TV';
    const thumb=c.logo
      ?`<div class="thumb"><img src="${c.logo}" loading="lazy" onerror="this.parentNode.innerHTML='<span class=&quot;mono&quot; style=&quot;color:${color}&quot;>${initials}</span>'">${c.quality?`<span class="qual">${c.quality}</span>`:''}</div>`
      :`<div class="thumb"><span class="mono" style="color:${color}">${initials}</span>${c.quality?`<span class="qual">${c.quality}</span>`:''}</div>`;
    card.innerHTML=thumb+`<div class="name">${esc(c.name)}</div>
      <div class="sub">${FLAG[c.country]||'📺'} ${CNAME[c.country]||c.country.toUpperCase()}</div>
      <div class="star${favs.has(c.key)?' on':''}" data-fav><svg width="14" height="14" viewBox="0 0 24 24" fill="${favs.has(c.key)?'currentColor':'none'}" stroke="currentColor" stroke-width="2"><path d="m12 17.3-6.2 3.7 1.6-7L2 9.3l7.1-.6L12 2l2.9 6.7 7.1.6-5.4 4.7 1.6 7z"/></svg></div>`;
    card.addEventListener('click',e=>{if(e.target.closest('[data-fav]')){toggleFav(c.key);return;}play(c);});
    frag.appendChild(card);
  }
  grid.appendChild(frag);
}
function toggleFav(k){
  const has=favs.has(k);
  if(has)favs.delete(k);else favs.add(k);
  saveFavs();render();
  if(syncEnabled)serverPush([k],has?'remove':'add');
}
function hash(s){let h=0;for(let i=0;i<s.length;i++)h=(h<<5)-h+s.charCodeAt(i)|0;return h;}
function esc(s){return s.replace(/[&<>"]/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m]));}

/* -------- Player + proxy fallback -------- */
const video=document.getElementById('video');
let hls=null, triedProxy=false;
function streamUrl(c,viaProxy){
  if(!viaProxy)return c.url;
  let u='/api/stream?url='+encodeURIComponent(c.url);
  if(c.referrer)u+='&ref='+encodeURIComponent(c.referrer);
  if(c.user_agent)u+='&ua='+encodeURIComponent(c.user_agent);
  return u;
}

function play(c){
  current=c;currentKey=c.key;triedProxy=false;render();
  document.getElementById('placeholder').style.display='none';
  document.getElementById('errbox').classList.remove('show');
  const nb=document.getElementById('nowbar');nb.classList.remove('idle');
  document.getElementById('nowname').textContent=c.name;
  document.getElementById('nowextra').textContent=(FLAG[c.country]||'')+' '+(CNAME[c.country]||'')+(c.quality?' · '+c.quality:'');
  const nl=document.getElementById('nowlogo');
  nl.innerHTML=c.logo?`<img src="${c.logo}" onerror="this.parentNode.textContent='📺'">`:'📺';
  loadEPG(c);
  // Les flux exigeant des en-têtes (referrer/user-agent) ne lisent qu'à travers le proxy.
  const needsProxy=!!(c.referrer||c.user_agent);
  if(needsProxy)triedProxy=true;
  loadStream(c, proxyMode||needsProxy);
}

function setSrcPill(viaProxy){
  const p=document.getElementById('srcpill');p.style.display='';
  p.className='srcpill '+(viaProxy?'proxy':'direct');
  p.textContent=viaProxy?'via proxy':'direct';
}

function loadStream(c,viaProxy){
  const src=streamUrl(c,viaProxy);
  setSrcPill(viaProxy);
  if(hls){hls.destroy();hls=null;}
  video.removeAttribute('src');video.load();
  showSpinner(true);
  const onPlaying=()=>{showSpinner(false);video.removeEventListener('playing',onPlaying);};
  video.addEventListener('playing',onPlaying);

  const fail=()=>{
    if(!viaProxy && !triedProxy){ triedProxy=true; loadStream(c,true); }   // bascule auto vers le proxy
    else { showError(); }
  };

  if(window.Hls && Hls.isSupported()){
    hls=new Hls({maxBufferLength:18,liveSyncDurationCount:3,manifestLoadingTimeOut:12000,fragLoadingTimeOut:18000});
    hls.loadSource(src);hls.attachMedia(video);
    hls.on(Hls.Events.MANIFEST_PARSED,()=>video.play().catch(()=>{}));
    hls.on(Hls.Events.ERROR,(_,data)=>{if(data.fatal)fail();});
  } else if(video.canPlayType('application/vnd.apple.mpegurl')){
    video.src=src;
    video.addEventListener('loadedmetadata',()=>video.play().catch(()=>{}),{once:true});
    video.addEventListener('error',fail,{once:true});
  } else { showError(); }
}
function showSpinner(on){const ph=document.getElementById('placeholder');
  if(on){ph.style.display='flex';ph.innerHTML='<div class="spinner"></div><small>CONNEXION AU SIGNAL…</small>';}else ph.style.display='none';}
function showError(){showSpinner(false);if(hls){try{hls.destroy();}catch(e){}hls=null;}document.getElementById('errbox').classList.add('show');}
document.getElementById('retryproxy').addEventListener('click',()=>{if(current){triedProxy=true;document.getElementById('errbox').classList.remove('show');loadStream(current,true);}});

/* -------- EPG -------- */
let epgCtrl=null;
async function loadEPG(c){
  const epg=document.getElementById('epg');
  if(epgCtrl)epgCtrl.abort();epgCtrl=new AbortController();
  epg.classList.remove('show');
  try{
    const r=await fetch(`/api/epg?id=${encodeURIComponent(c.id||'')}&name=${encodeURIComponent(c.name)}`,{signal:epgCtrl.signal});
    const d=await r.json();
    renderEPG(d.epg);
  }catch(e){if(e.name!=='AbortError')renderEPG(null);}
}
function hm(iso){const d=new Date(iso);return d.toLocaleTimeString('fr-FR',{hour:'2-digit',minute:'2-digit'});}
function renderEPG(epg){
  const wrap=document.getElementById('epg'),now=document.getElementById('epgnow'),next=document.getElementById('epgnext');
  wrap.classList.add('show');
  if(!epg||(!epg.now&&!(epg.next&&epg.next.length))){
    now.innerHTML='<span class="epg-label">Guide des programmes</span><div class="epg-empty">Programme non communiqué pour cette chaîne.</div>';
    next.innerHTML='';return;
  }
  if(epg.now){
    const s=new Date(epg.now.start),e=new Date(epg.now.stop),n=Date.now();
    const pct=Math.max(0,Math.min(100,(n-s)/(e-s)*100));
    now.innerHTML=`<span class="epg-label">En ce moment</span>
      <div class="et">${esc(epg.now.title||'—')}</div>
      ${epg.now.desc?`<div class="ed">${esc(epg.now.desc)}</div>`:''}
      <div class="epg-time">${hm(epg.now.start)} – ${hm(epg.now.stop)}</div>
      <div class="epg-prog"><i style="width:${pct}%"></i></div>`;
  } else now.innerHTML='<span class="epg-label">En ce moment</span><div class="epg-empty">—</div>';
  if(epg.next&&epg.next.length){
    next.innerHTML='<span class="epg-label">À suivre</span><ul>'+
      epg.next.map(p=>{
        const id=(current?current.key:'')+'|'+p.start;
        const on=reminders.has(id);
        return `<li><span class="t">${hm(p.start)}</span><span class="p">${esc(p.title||'—')}</span>`+
          `<button class="rem${on?' on':''}" data-rem data-start="${p.start}" data-title="${esc(p.title||'')}" title="Me rappeler avant le début" aria-label="Me rappeler">`+
          `<svg width="13" height="13" viewBox="0 0 24 24" fill="${on?'currentColor':'none'}" stroke="currentColor" stroke-width="2"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/></svg>`+
          `</button></li>`;
      }).join('')+'</ul>';
  } else next.innerHTML='';
}

/* -------- Fullscreen -------- */
document.getElementById('fsbtn').addEventListener('click',()=>{
  const el=document.getElementById('screen');
  if(!document.fullscreenElement){(el.requestFullscreen||el.webkitRequestFullscreen||(()=>{})).call(el);}
  else document.exitFullscreen();
});

/* -------- Controls -------- */
document.getElementById('search').addEventListener('input',e=>{query=e.target.value;render();});
document.getElementById('favbtn').addEventListener('click',e=>{showFavs=!showFavs;e.currentTarget.classList.toggle('on',showFavs);render();});
document.getElementById('proxybtn').addEventListener('click',e=>{
  proxyMode=!proxyMode;e.currentTarget.classList.toggle('on',proxyMode);store.setItem('ondes_proxy',proxyMode?'1':'0');
  if(current)loadStream(current,proxyMode);
});

/* -------- Synchronisation des favoris -------- */
async function serverGet(code){
  try{const r=await fetch('/api/favs?device='+encodeURIComponent(code));const d=await r.json();return d.favs||[];}catch(e){return [];}
}
async function serverPush(keys,action){
  try{await fetch('/api/favs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({device:deviceId,keys,action})});}catch(e){}
}
async function initSync(){
  // n'active la sync que si le serveur a un stockage persistant
  try{const h=await(await fetch('/api/health')).json();syncEnabled=!!h.storage;}catch(e){syncEnabled=false;}
  if(!syncEnabled)return;
  document.getElementById('syncbar').style.display='';
  document.getElementById('mycode').textContent=deviceId;
  // fusion serveur -> local, puis envoi des favoris locaux manquants
  const remote=new Set(await serverGet(deviceId));
  let changed=false;
  remote.forEach(k=>{if(!favs.has(k)){favs.add(k);changed=true;}});
  if(changed){saveFavs();render();}
  const localOnly=[...favs].filter(k=>!remote.has(k));
  if(localOnly.length)serverPush(localOnly,'add');
}
async function importCode(code){
  code=(code||'').trim().toUpperCase();
  const hint=document.getElementById('synchint');
  if(!code||code===deviceId){hint.textContent='Saisis un code valide d\'un autre appareil.';return;}
  const remote=await serverGet(code);
  if(!remote.length){hint.innerHTML='<span style="color:var(--muted)">Aucun favori trouvé pour ce code.</span>';return;}
  let added=0;remote.forEach(k=>{if(!favs.has(k)){favs.add(k);added++;}});
  saveFavs();render();
  if(added)serverPush(remote,'add');  // recopie sur mon propre code
  hint.innerHTML='<span class="synctoast">✓ '+added+' favori(s) importé(s).</span>';
}
document.getElementById('synctoggle').addEventListener('click',()=>document.getElementById('syncpanel').classList.toggle('show'));
document.getElementById('copycode').addEventListener('click',async()=>{
  try{await navigator.clipboard.writeText(deviceId);document.getElementById('synchint').innerHTML='<span class="synctoast">✓ Code copié.</span>';}catch(e){}
});
document.getElementById('importbtn').addEventListener('click',()=>importCode(document.getElementById('importinput').value));
document.getElementById('importinput').addEventListener('keydown',e=>{if(e.key==='Enter')importCode(e.target.value);});

/* -------- Rappels de programmes -------- */
let toastT=null;
function toast(msg){
  const t=document.getElementById('toast');t.textContent=msg;t.classList.add('show');
  clearTimeout(toastT);toastT=setTimeout(()=>t.classList.remove('show'),3400);
}
function refreshBells(){
  document.querySelectorAll('#epgnext [data-rem]').forEach(b=>{
    const id=(current?current.key:'')+'|'+b.dataset.start;
    const on=reminders.has(id);
    b.classList.toggle('on',on);
    const svg=b.querySelector('svg');if(svg)svg.setAttribute('fill',on?'currentColor':'none');
  });
}
async function toggleReminder(start,title){
  if(!current)return;
  const id=current.key+'|'+start;
  if(reminders.has(id)){
    reminders.delete(id);reminderList=reminderList.filter(r=>r.id!==id);saveReminders();refreshBells();
    toast('Rappel retiré.');return;
  }
  if(!('Notification'in window)){toast('Notifications non supportées par ce navigateur.');return;}
  let perm=Notification.permission;
  if(perm==='default'){try{perm=await Notification.requestPermission();}catch(e){perm='denied';}}
  if(perm!=='granted'){toast('Autorise les notifications pour activer les rappels.');return;}
  const rec={id,channelKey:current.key,channelName:current.name,title:title||'Programme',start};
  reminderList.push(rec);reminders.add(id);saveReminders();
  scheduleReminder(rec);refreshBells();
  const mins=Math.max(0,Math.round((new Date(start).getTime()-Date.now())/60000));
  toast('🔔 Rappel activé'+(mins?` — dans ~${mins} min`:''));
}
function scheduleReminder(rec){
  const when=new Date(rec.start).getTime()-60*1000; // 1 min avant le début
  const delay=when-Date.now();
  if(delay<=0){fireReminder(rec);return;}
  setTimeout(()=>fireReminder(rec),Math.min(delay,2147483647));
}
async function fireReminder(rec){
  if(!reminders.has(rec.id))return; // annulé entre-temps
  const opts={body:`${rec.title} commence sur ${rec.channelName}`,tag:rec.id,
    icon:'/static/icons/icon-192.png',badge:'/static/icons/icon-192.png',
    data:{channelKey:rec.channelKey},requireInteraction:false};
  try{
    const reg=('serviceWorker'in navigator)?await navigator.serviceWorker.ready:null;
    if(reg&&reg.showNotification)await reg.showNotification('📺 '+rec.channelName,opts);
    else if(Notification.permission==='granted')new Notification('📺 '+rec.channelName,opts);
  }catch(e){try{new Notification('📺 '+rec.channelName,opts);}catch(_){}}
  reminders.delete(rec.id);reminderList=reminderList.filter(r=>r.id!==rec.id);saveReminders();refreshBells();
}
function rearmReminders(){
  const now=Date.now();
  reminderList=reminderList.filter(r=>new Date(r.start).getTime()>now-3600*1000); // purge >1h passés
  reminders=new Set(reminderList.map(r=>r.id));saveReminders();
  reminderList.forEach(scheduleReminder);
}
document.getElementById('epgnext').addEventListener('click',e=>{
  const b=e.target.closest('[data-rem]');if(!b)return;
  toggleReminder(b.dataset.start,b.dataset.title);
});
rearmReminders();

/* -------- Service Worker (PWA) -------- */
if('serviceWorker' in navigator){
  window.addEventListener('load',()=>navigator.serviceWorker.register('/sw.js').catch(()=>{}));
}

/* -------- Clock -------- */
function tick(){const d=new Date();
  const t=d.toLocaleTimeString('fr-FR',{hour:'2-digit',minute:'2-digit'});
  const j=d.toLocaleDateString('fr-FR',{weekday:'short',day:'numeric',month:'short'});
  document.getElementById('clock').innerHTML=j+' · <b>'+t+'</b>';}
tick();setInterval(tick,15000);

(function(){const s=document.getElementById('skeleton');for(let i=0;i<8;i++){const d=document.createElement('div');d.className='sk';d.innerHTML='<div class="a"></div><div class="b"></div>';s.appendChild(d);}})();
init();
</script>
</body>
</html>
