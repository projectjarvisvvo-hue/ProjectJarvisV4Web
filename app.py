<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>J.A.R.V.I.S</title>
  <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700&family=Share+Tech+Mono&display=swap" rel="stylesheet"/>
  <script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>
  <script src="jarvis-data.js"></script>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { height: 100%; background: #0a0010; overflow: hidden; }

    :root {
      --pk:  #e040fb;
      --pk2: #f48fb1;
      --pk3: #ad1457;
      --dark: #0a0010;
      --dark2: #12001f;
      --glow: 0 0 10px #e040fb88, 0 0 20px #e040fb44;
    }

    #app {
      font-family: 'Share Tech Mono', monospace;
      background: #0a0010;
      color: var(--pk2);
      height: 100vh;
      width: 100%;
      display: flex;
      flex-direction: column;
      position: relative;
      overflow: hidden;
    }

    /* scanlines */
    #app::before {
      content: "";
      position: absolute; inset: 0;
      background: repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(224,64,251,0.025) 2px, rgba(224,64,251,0.025) 4px);
      pointer-events: none; z-index: 1;
    }

    /* grid bg */
    #app::after {
      content: "";
      position: absolute; inset: 0;
      background-image: linear-gradient(#e040fb0d 1px, transparent 1px), linear-gradient(90deg, #e040fb0d 1px, transparent 1px);
      background-size: 40px 40px;
      pointer-events: none; z-index: 0;
    }

    /* ---- TOP BAR ---- */
    .top-bar {
      display: flex; justify-content: space-between; align-items: center;
      padding: 8px 18px;
      border-bottom: 1px solid #e040fb33;
      font-family: 'Orbitron', monospace;
      font-size: 11px; letter-spacing: 2px;
      color: var(--pk); z-index: 10; position: relative; flex-shrink: 0;
    }
    .logo { font-size: 15px; font-weight: 700; text-shadow: 0 0 8px #e040fb88; }
    .top-tagline { font-size: 9px; color: #e040fb66; letter-spacing: 2px; }
    .status-bar { display: flex; gap: 14px; }
    .s-dot { display: flex; align-items: center; gap: 4px; font-size: 9px; color: var(--pk2); }
    .dot { width: 5px; height: 5px; border-radius: 50%; background: var(--pk); box-shadow: 0 0 5px var(--pk); animation: blink 2s infinite; }
    @keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.2} }

    /* ---- MAIN 3-COL ---- */
    .main {
      display: flex; flex: 1; min-height: 0;
      padding: 8px; gap: 8px; z-index: 5; position: relative;
    }

    /* ---- PANELS ---- */
    .panel {
      display: flex; flex-direction: column; gap: 8px;
      width: 210px; flex-shrink: 0;
    }

    .hud-box {
      border: 1px solid #e040fb44;
      background: rgba(18,0,31,0.75);
      position: relative;
      flex-shrink: 0;
    }
    .hud-box .hb-title {
      font-family: 'Orbitron', monospace; font-size: 9px; color: var(--pk);
      letter-spacing: 2px; padding: 7px 10px 5px;
      border-bottom: 1px solid #e040fb22;
      display: flex; align-items: center; justify-content: space-between;
    }
    .hud-box .hb-body { padding: 8px 10px; }

    /* corner accents */
    .hud-box::before, .hud-box::after {
      content: ""; position: absolute;
      width: 10px; height: 10px;
      border-color: var(--pk); border-style: solid; opacity: 0.6;
    }
    .hud-box::before { top: 0; left: 0; border-width: 1px 0 0 1px; }
    .hud-box::after  { bottom: 0; right: 0; border-width: 0 1px 1px 0; }

    /* ---- TODO LIST ---- */
    .todo-list { list-style: none; max-height: 200px; overflow-y: auto; }
    .todo-list::-webkit-scrollbar { width: 3px; }
    .todo-list::-webkit-scrollbar-thumb { background: var(--pk3); }
    .todo-item {
      display: flex; align-items: center; gap: 6px;
      padding: 5px 0; border-bottom: 1px solid #e040fb11;
      font-size: 10px; color: var(--pk2); cursor: pointer;
      transition: color 0.2s;
    }
    .todo-item.done { color: #e040fb44; text-decoration: line-through; }
    .todo-item .chk {
      width: 10px; height: 10px; border: 1px solid var(--pk); flex-shrink: 0;
      display: flex; align-items: center; justify-content: center; font-size: 8px;
    }
    .todo-item .chk.checked { background: var(--pk); color: #0a0010; }
    .todo-item .del {
      margin-left: auto; color: #ff6b6b33; cursor: pointer; font-size: 12px; flex-shrink: 0;
      transition: color 0.2s;
    }
    .todo-item:hover .del { color: #ff6b6b; }

    .todo-add-row {
      display: flex; gap: 4px; margin-top: 6px;
    }
    .pk-input {
      flex: 1; background: transparent; border: 1px solid #e040fb33; color: var(--pk2);
      padding: 4px 6px; font-family: 'Share Tech Mono', monospace; font-size: 10px;
      outline: none; min-width: 0;
    }
    .pk-input:focus { border-color: var(--pk); }
    .pk-input::placeholder { color: #e040fb33; }
    .pk-btn {
      background: #e040fb22; border: 1px solid var(--pk); color: var(--pk);
      padding: 4px 8px; cursor: pointer; font-family: 'Share Tech Mono', monospace;
      font-size: 9px; letter-spacing: 1px; transition: background 0.2s; flex-shrink: 0;
    }
    .pk-btn:hover { background: #e040fb44; }

    /* ---- PLANNER ---- */
    .planner-list { list-style: none; max-height: 180px; overflow-y: auto; }
    .planner-list::-webkit-scrollbar { width: 3px; }
    .planner-list::-webkit-scrollbar-thumb { background: var(--pk3); }
    .planner-item {
      display: flex; align-items: flex-start; gap: 6px;
      padding: 5px 0; border-bottom: 1px solid #e040fb11;
      font-size: 10px;
    }
    .planner-time {
      color: var(--pk); font-size: 9px; min-width: 40px; flex-shrink: 0; padding-top: 1px;
    }
    .planner-name { color: var(--pk2); flex: 1; }
    .planner-del {
      color: #ff6b6b33; cursor: pointer; font-size: 12px; flex-shrink: 0;
      transition: color 0.2s;
    }
    .planner-item:hover .planner-del { color: #ff6b6b; }

    .planner-add { display: grid; grid-template-columns: 1fr 1fr; gap: 4px; margin-top: 6px; }
    .planner-add-btn { grid-column: 1 / -1; }

    /* ---- ASSIGNMENTS ---- */
    .assign-list { list-style: none; max-height: 180px; overflow-y: auto; }
    .assign-list::-webkit-scrollbar { width: 3px; }
    .assign-list::-webkit-scrollbar-thumb { background: var(--pk3); }
    .assign-item {
      padding: 5px 0; border-bottom: 1px solid #e040fb11;
      font-size: 10px; display: flex; align-items: flex-start; gap: 5px;
    }
    .assign-item .urgency-dot {
      width: 6px; height: 6px; border-radius: 50%; flex-shrink: 0; margin-top: 3px;
    }
    .assign-item .a-body { flex: 1; }
    .assign-item .a-name { color: var(--pk2); }
    .assign-item .a-meta { color: #e040fb66; font-size: 9px; margin-top: 2px; }
    .assign-item.completed .a-name { color: #e040fb33; text-decoration: line-through; }

    /* ---- CENTER ---- */
    .center {
      flex: 1; display: flex; flex-direction: column;
      align-items: center; justify-content: flex-start;
      gap: 8px; min-width: 0;
    }

    .orb-wrap {
      position: relative; width: 190px; height: 190px;
      display: flex; align-items: center; justify-content: center;
      flex-shrink: 0;
    }
    .ring {
      position: absolute; border-radius: 50%; border: 1px solid;
      animation: spin linear infinite;
    }
    .r1 { width: 190px; height: 190px; border-color: #e040fb55; animation-duration: 8s; }
    .r2 { width: 160px; height: 160px; border-color: #e040fb33; border-style: dashed; animation-duration: 13s; animation-direction: reverse; }
    .r3 { width: 128px; height: 128px; border-color: #e040fb44; animation-duration: 6s; }
    @keyframes spin { from{transform:rotate(0deg)} to{transform:rotate(360deg)} }

    .orb {
      width: 94px; height: 94px; border-radius: 50%;
      background: radial-gradient(circle at 38% 32%, #f48fb188, #e040fb66, #880e4f44, #0a001099);
      border: 2px solid var(--pk);
      box-shadow: 0 0 20px #e040fb77, 0 0 40px #e040fb33, inset 0 0 20px #e040fb1a;
      display: flex; align-items: center; justify-content: center;
      cursor: pointer; transition: box-shadow 0.3s;
      position: relative; z-index: 2;
    }
    .orb:hover, .orb.active {
      box-shadow: 0 0 34px #e040fbaa, 0 0 70px #e040fb66, inset 0 0 28px #e040fb44;
    }
    .orb.active { animation: porb 0.9s ease-in-out infinite; }
    @keyframes porb { 0%,100%{transform:scale(1)} 50%{transform:scale(1.07)} }
    .orb-lbl { font-family: 'Orbitron', monospace; font-size: 9px; color: #fff; text-align: center; text-shadow: 0 0 8px #fff; user-select: none; }

    .voice-status {
      font-family: 'Orbitron', monospace; font-size: 9px; color: var(--pk);
      letter-spacing: 2px; text-align: center; min-height: 14px; flex-shrink: 0;
    }

    .waveform { display: flex; align-items: center; gap: 2px; height: 26px; flex-shrink: 0; }
    .wb { width: 3px; background: var(--pk); border-radius: 2px; opacity: 0.25; transition: height 0.1s; }
    .waveform.on .wb { opacity: 1; animation: wv 0.5s ease-in-out infinite alternate; }
    @keyframes wv { from{transform:scaleY(0.15)} to{transform:scaleY(1)} }
    .wb:nth-child(1){height:7px;animation-delay:0s}  .wb:nth-child(2){height:14px;animation-delay:.1s}
    .wb:nth-child(3){height:22px;animation-delay:.2s} .wb:nth-child(4){height:26px;animation-delay:.05s}
    .wb:nth-child(5){height:20px;animation-delay:.15s} .wb:nth-child(6){height:14px;animation-delay:.25s}
    .wb:nth-child(7){height:9px;animation-delay:.3s}  .wb:nth-child(8){height:17px;animation-delay:.08s}
    .wb:nth-child(9){height:24px;animation-delay:.18s} .wb:nth-child(10){height:13px;animation-delay:.22s}
    .wb:nth-child(11){height:8px;animation-delay:.12s} .wb:nth-child(12){height:19px;animation-delay:.28s}

    /* ---- CHAT ---- */
    .chat-panel {
      width: 100%; flex: 1; min-height: 0;
      display: flex; flex-direction: column;
      border: 1px solid #e040fb44; background: rgba(18,0,31,0.8);
    }
    .chat-hdr {
      padding: 5px 10px; border-bottom: 1px solid #e040fb22;
      font-family: 'Orbitron', monospace; font-size: 9px; color: var(--pk);
      letter-spacing: 2px; display: flex; justify-content: space-between;
      flex-shrink: 0;
    }
    .chat-msgs {
      flex: 1; overflow-y: auto; padding: 7px 10px;
      display: flex; flex-direction: column; gap: 5px;
    }
    .chat-msgs::-webkit-scrollbar { width: 3px; }
    .chat-msgs::-webkit-scrollbar-thumb { background: var(--pk3); }
    .msg { font-size: 10px; line-height: 1.4; max-width: 88%; }
    .msg.user { align-self: flex-end; color: #fff; background: #e040fb1a; border: 1px solid #e040fb33; padding: 3px 7px; }
    .msg.bot { align-self: flex-start; color: var(--pk2); }
    .msg.bot::before { content: 'J > '; color: var(--pk); }

    .typing { display: none; align-self: flex-start; gap: 3px; align-items: center; }
    .typing.show { display: flex; }
    .tdot { width: 4px; height: 4px; border-radius: 50%; background: var(--pk); animation: td 1.2s infinite; }
    .tdot:nth-child(2){animation-delay:.2s} .tdot:nth-child(3){animation-delay:.4s}
    @keyframes td { 0%,80%,100%{transform:scale(0.5);opacity:0.2} 40%{transform:scale(1);opacity:1} }

    .chat-input-row {
      display: flex; gap: 5px; padding: 6px 7px;
      border-top: 1px solid #e040fb22; flex-shrink: 0;
    }
    .mic-btn {
      background: #e040fb1a; border: 1px solid var(--pk); color: var(--pk);
      padding: 4px 7px; cursor: pointer; font-size: 13px; transition: background 0.2s;
      flex-shrink: 0;
    }
    .mic-btn:hover, .mic-btn.on { background: #e040fb44; }
    .mic-btn.on { box-shadow: 0 0 8px var(--pk); }

    /* ---- TICKER ---- */
    .ticker {
      font-size: 8px; color: #e040fb55; letter-spacing: 1px;
      padding: 3px 10px; border-top: 1px solid #e040fb1a;
      overflow: hidden; white-space: nowrap; flex-shrink: 0; z-index: 5; position: relative;
    }
    .ticker-inner { display: inline-block; animation: tick 20s linear infinite; }
    @keyframes tick { from{transform:translateX(100vw)} to{transform:translateX(-100%)} }

    /* ---- MISC ---- */
    .empty-msg { font-size: 9px; color: #e040fb33; font-style: italic; padding: 8px 0; }
    .badge {
      font-size: 8px; padding: 1px 5px; border-radius: 2px;
      background: #e040fb22; color: var(--pk); border: 1px solid #e040fb44;
    }
    .uptime-val { color: var(--pk); }
  </style>
</head>
<body>
<div id="app">

  <!-- TOP BAR -->
  <div class="top-bar">
    <div class="logo">J.A.R.V.I.S</div>
    <div class="top-tagline">JUST A RATHER VERY INTELLIGENT SYSTEM</div>
    <div class="status-bar">
      <div class="s-dot"><div class="dot"></div>ONLINE</div>
      <div class="s-dot"><div class="dot" style="animation-delay:.5s"></div>AI ACTIVE</div>
      <div class="s-dot" id="listen-status"><div class="dot" style="background:#e040fb22;box-shadow:none" id="listen-dot"></div><span id="listen-lbl">STANDBY</span></div>
    </div>
  </div>

  <!-- MAIN -->
  <div class="main">

    <!-- LEFT PANEL: To-Do + Assignments -->
    <div class="panel">

      <!-- TO-DO LIST -->
      <div class="hud-box" style="flex:1;min-height:0;display:flex;flex-direction:column">
        <div class="hb-title">
          TO-DO LIST
          <span class="badge" id="todo-count">0</span>
        </div>
        <div class="hb-body" style="flex:1;min-height:0;display:flex;flex-direction:column;overflow:hidden">
          <ul class="todo-list" id="todo-list">
            <li class="empty-msg">Loading...</li>
          </ul>
          <div class="todo-add-row">
            <input class="pk-input" id="todo-input" placeholder="Add task..." onkeydown="if(event.key==='Enter')addTodoUI()"/>
            <button class="pk-btn" onclick="addTodoUI()">ADD</button>
          </div>
        </div>
      </div>

      <!-- ASSIGNMENTS -->
      <div class="hud-box" style="flex:1;min-height:0;display:flex;flex-direction:column">
        <div class="hb-title">
          ASSIGNMENTS
          <span class="badge" id="assign-count">0</span>
        </div>
        <div class="hb-body" style="flex:1;min-height:0;overflow:hidden">
          <ul class="assign-list" id="assign-list">
            <li class="empty-msg">Loading...</li>
          </ul>
        </div>
      </div>

    </div>

    <!-- CENTER -->
    <div class="center">

      <div class="orb-wrap">
        <div class="ring r1"></div>
        <div class="ring r2"></div>
        <div class="ring r3"></div>
        <div class="orb" id="orb" onclick="toggleListen()">
          <div class="orb-lbl" id="orb-lbl">▶<br>SPEAK</div>
        </div>
      </div>

      <div class="voice-status" id="voice-status">CLICK ORB TO SPEAK</div>

      <div class="waveform" id="waveform">
        <div class="wb"></div><div class="wb"></div><div class="wb"></div>
        <div class="wb"></div><div class="wb"></div><div class="wb"></div>
        <div class="wb"></div><div class="wb"></div><div class="wb"></div>
        <div class="wb"></div><div class="wb"></div><div class="wb"></div>
      </div>

      <div class="chat-panel">
        <div class="chat-hdr">
          <span>COMMUNICATION INTERFACE</span>
          <span id="chat-count" style="color:#e040fb66">0 EXCHANGES</span>
        </div>
        <div class="chat-msgs" id="chat-msgs">
          <div class="msg bot">All systems online. How may I assist you today?</div>
        </div>
        <div class="typing" id="typing">
          <div class="tdot"></div><div class="tdot"></div><div class="tdot"></div>
        </div>
        <div class="chat-input-row">
          <button class="mic-btn" id="mic-btn" onclick="toggleListen()">🎤</button>
          <input class="pk-input" id="chat-input" placeholder="ENTER COMMAND..." onkeydown="if(event.key==='Enter')sendChat()"/>
          <button class="pk-btn" onclick="sendChat()">SEND</button>
        </div>
      </div>

    </div>

    <!-- RIGHT PANEL: Daily Planner + System -->
    <div class="panel">

      <!-- DAILY PLANNER -->
      <div class="hud-box" style="flex:1;min-height:0;display:flex;flex-direction:column">
        <div class="hb-title">
          TODAY'S PLANNER
          <span class="badge" id="planner-date" style="font-size:8px"></span>
        </div>
        <div class="hb-body" style="flex:1;min-height:0;display:flex;flex-direction:column;overflow:hidden">
          <ul class="planner-list" id="planner-list">
            <li class="empty-msg">Loading...</li>
          </ul>
          <div class="planner-add" style="margin-top:6px">
            <input class="pk-input" id="p-time" type="time" style="font-size:9px"/>
            <input class="pk-input" id="p-act" placeholder="Activity..." style="font-size:9px" onkeydown="if(event.key==='Enter')addPlannerUI()"/>
            <button class="pk-btn planner-add-btn" onclick="addPlannerUI()">ADD ACTIVITY</button>
          </div>
        </div>
      </div>

      <!-- SYSTEM STATS -->
      <div class="hud-box">
        <div class="hb-title">SYSTEM</div>
        <div class="hb-body" style="font-size:9px;line-height:2;color:#e040fb88">
          VOICE: <span style="color:#4caf50">ACTIVE</span><br>
          AI CORE: <span style="color:#4caf50">CLAUDE SONNET</span><br>
          DATA: <span style="color:#4caf50">SUPABASE LIVE</span><br>
          UPTIME: <span class="uptime-val" id="uptime">00:00:00</span>
        </div>
      </div>

      <!-- RADAR (decorative) -->
      <div class="hud-box">
        <div class="hb-title">SCAN</div>
        <div class="hb-body" style="display:flex;flex-direction:column;align-items:center">
          <svg viewBox="0 0 90 90" width="80" height="80">
            <circle cx="45" cy="45" r="40" stroke="#e040fb22" stroke-width="0.5" fill="none"/>
            <circle cx="45" cy="45" r="27" stroke="#e040fb33" stroke-width="0.5" fill="none"/>
            <circle cx="45" cy="45" r="14" stroke="#e040fb44" stroke-width="0.5" fill="none"/>
            <line x1="45" y1="5" x2="45" y2="85" stroke="#e040fb1a" stroke-width="0.5"/>
            <line x1="5" y1="45" x2="85" y2="45" stroke="#e040fb1a" stroke-width="0.5"/>
            <line x1="45" y1="45" x2="78" y2="18" stroke="#e040fb" stroke-width="1" opacity="0.85">
              <animateTransform attributeName="transform" type="rotate" from="0 45 45" to="360 45 45" dur="4s" repeatCount="indefinite"/>
            </line>
            <circle cx="45" cy="45" r="2.5" fill="#e040fb"/>
            <circle cx="67" cy="32" r="1.8" fill="#f48fb1" opacity="0.6"/>
          </svg>
          <div style="font-size:9px;color:#4caf5077;margin-top:2px">ALL CLEAR</div>
        </div>
      </div>

    </div>
  </div>

  <!-- TICKER -->
  <div class="ticker">
    <div class="ticker-inner">
      J.A.R.V.I.S SYSTEM ONLINE &nbsp;|&nbsp; DATA SYNC: SUPABASE REALTIME &nbsp;|&nbsp; AI: CLAUDE SONNET &nbsp;|&nbsp; VOICE: WEB SPEECH API &nbsp;|&nbsp; ALL SYSTEMS NOMINAL
    </div>
  </div>

</div>

<script>
// ============================================================
//  CONFIG — same keys as your personal site
// ============================================================
const JARVIS_SYSTEM_PROMPT = `You are J.A.R.V.I.S. (Just A Rather Very Intelligent System), a sophisticated AI assistant. Keep responses concise (2-3 sentences max unless asked for detail). You have access to the user's personal data: their to-do list, assignments, and daily planner — all stored in Supabase. When asked to add, delete, or check off items, use the commands: ADD_TODO:<text>, DELETE_TODO:<id>, CHECK_TODO:<id>, ADD_PLANNER:<HH:MM>|<activity>, DELETE_PLANNER:<id>, ADD_ASSIGNMENT:<name>|<class>|<YYYY-MM-DD>. Always respond in character as J.A.R.V.I.S.`;

// ============================================================
//  STATE
// ============================================================
let chatHistory = [];
let msgCount = 0;
let isListening = false;
let recognition = null;
let uptimeSec = 0;
let todosCache = [];
let plannerCache = [];
let assignmentsCache = [];

// ============================================================
//  UPTIME
// ============================================================
setInterval(() => {
  uptimeSec++;
  const h = String(Math.floor(uptimeSec/3600)).padStart(2,'0');
  const m = String(Math.floor((uptimeSec%3600)/60)).padStart(2,'0');
  const s = String(uptimeSec%60).padStart(2,'0');
  document.getElementById('uptime').textContent = `${h}:${m}:${s}`;
}, 1000);

// ============================================================
//  PLANNER DATE BADGE
// ============================================================
(function() {
  const d = new Date();
  document.getElementById('planner-date').textContent =
    d.toLocaleDateString('en-US', { month:'short', day:'numeric' }).toUpperCase();
})();

// ============================================================
//  LOAD DATA
// ============================================================


async function loadTodosUI() {
  try {
    todosCache = await JarvisTodos.getAll();
    renderTodos();
  } catch(e) { console.error(e); }
}

function renderTodos() {
  const ul = document.getElementById('todo-list');
  ul.innerHTML = '';
  const pending = todosCache.filter(t => !t.checked);
  document.getElementById('todo-count').textContent = pending.length;
  if (!todosCache.length) {
    ul.innerHTML = '<li class="empty-msg">No tasks yet</li>';
    return;
  }
  todosCache.forEach(t => {
    const li = document.createElement('li');
    li.className = 'todo-item' + (t.checked ? ' done' : '');
    li.innerHTML = `
      <div class="chk ${t.checked?'checked':''}">${t.checked?'✓':''}</div>
      <span style="flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${t.text}</span>
      <span class="del" onclick="event.stopPropagation();delTodo(${t.id})">×</span>
    `;
    li.onclick = () => toggleTodo(t.id, !t.checked);
    ul.appendChild(li);
  });
}

async function addTodoUI() {
  const input = document.getElementById('todo-input');
  const text = input.value.trim();
  if (!text) return;
  input.value = '';
  try {
    await JarvisTodos.add(text);
    await loadTodosUI();
  } catch(e) { console.error(e); }
}

async function toggleTodo(id, checked) {
  try { await JarvisTodos.toggle(id, checked); await loadTodosUI(); } catch(e) {}
}

async function delTodo(id) {
  try { await JarvisTodos.remove(id); await loadTodosUI(); } catch(e) {}
}

// ---- PLANNER ----
async function loadPlannerUI() {
  try {
    const today = new Date().toISOString().split('T')[0];
    plannerCache = await JarvisPlanner.getDay(today);
    renderPlanner();
  } catch(e) { console.error(e); }
}

function renderPlanner() {
  const ul = document.getElementById('planner-list');
  ul.innerHTML = '';
  if (!plannerCache.length) {
    ul.innerHTML = '<li class="empty-msg">Nothing scheduled today</li>';
    return;
  }
  plannerCache.forEach(p => {
    const li = document.createElement('li');
    li.className = 'planner-item';
    li.innerHTML = `
      <span class="planner-time">${p.time.slice(0,5)}</span>
      <span class="planner-name">${p.activity_name}</span>
      <span class="planner-del" onclick="delPlanner(${p.id})">×</span>
    `;
    ul.appendChild(li);
  });
}

async function addPlannerUI() {
  const time = document.getElementById('p-time').value;
  const act  = document.getElementById('p-act').value.trim();
  if (!time || !act) return;
  const today = new Date().toISOString().split('T')[0];
  try {
    await JarvisPlanner.add({ activity_date: today, time, activity_name: act });
    document.getElementById('p-time').value = '';
    document.getElementById('p-act').value = '';
    await loadPlannerUI();
  } catch(e) { console.error(e); }
}

async function delPlanner(id) {
  try { await JarvisPlanner.remove(id); await loadPlannerUI(); } catch(e) {}
}

// ---- ASSIGNMENTS ----
async function loadAssignmentsUI() {
  try {
    assignmentsCache = await JarvisAssignments.getAll();
    renderAssignments();
  } catch(e) { console.error(e); }
}

function renderAssignments() {
  const ul = document.getElementById('assign-list');
  ul.innerHTML = '';
  const pending = assignmentsCache.filter(a => !a.completed);
  document.getElementById('assign-count').textContent = pending.length;
  if (!assignmentsCache.length) {
    ul.innerHTML = '<li class="empty-msg">No assignments</li>';
    return;
  }
  assignmentsCache.slice(0, 8).forEach(a => {
    const today = new Date(); today.setHours(0,0,0,0);
    const due = new Date(a.due_date + 'T00:00:00'); due.setHours(0,0,0,0);
    const days = Math.ceil((due - today) / 86400000);
    let color = '#4caf50';
    if (days < 0) color = '#ff6b6b';
    else if (days <= 3) color = '#f48fb1';
    else if (days <= 7) color = '#e040fb';
    const li = document.createElement('li');
    li.className = 'assign-item' + (a.completed ? ' completed' : '');
    li.innerHTML = `
      <div class="urgency-dot" style="background:${color}"></div>
      <div class="a-body">
        <div class="a-name">${a.assignment_name}</div>
        <div class="a-meta">${a.class} &nbsp;·&nbsp; ${days < 0 ? 'Overdue' : days === 0 ? 'Due today' : `${days}d left`}</div>
      </div>
    `;
    ul.appendChild(li);
  });
}

// ============================================================
//  VOICE
// ============================================================
function setupRecognition() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) return null;
  const r = new SR();
  r.continuous = false; r.interimResults = false; r.lang = 'en-US';
  r.onresult = e => {
    document.getElementById('chat-input').value = e.results[0][0].transcript;
    sendChat();
  };
  r.onerror = () => setListening(false);
  r.onend   = () => setListening(false);
  return r;
}

function setListening(val) {
  isListening = val;
  const orb = document.getElementById('orb');
  const lbl = document.getElementById('orb-lbl');
  const mic = document.getElementById('mic-btn');
  const wf  = document.getElementById('waveform');
  const vs  = document.getElementById('voice-status');
  const dot = document.getElementById('listen-dot');
  const lls = document.getElementById('listen-lbl');
  if (val) {
    orb.classList.add('active'); lbl.innerHTML = '●<br>LISTEN';
    mic.classList.add('on'); wf.classList.add('on');
    vs.textContent = 'LISTENING...';
    dot.style.background = 'var(--pk)'; dot.style.boxShadow = '0 0 5px var(--pk)';
    lls.textContent = 'LISTENING';
  } else {
    orb.classList.remove('active'); lbl.innerHTML = '▶<br>SPEAK';
    mic.classList.remove('on'); wf.classList.remove('on');
    vs.textContent = 'CLICK ORB TO SPEAK';
    dot.style.background = '#e040fb22'; dot.style.boxShadow = 'none';
    lls.textContent = 'STANDBY';
  }
}

function toggleListen() {
  if (isListening) { if (recognition) recognition.stop(); setListening(false); return; }
  if (!recognition) recognition = setupRecognition();
  if (!recognition) {
    addMsg('bot', 'Voice recognition is not available in this browser. Please use Chrome or Edge.');
    return;
  }
  setListening(true);
  try { recognition.start(); } catch(e) { setListening(false); }
}

function speak(text) {
  if (!window.speechSynthesis) return;
  window.speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text);
  u.rate = 0.95; u.pitch = 0.85; u.volume = 1;
  const v = window.speechSynthesis.getVoices();
  const pref = v.find(x => x.name.includes('Google UK English Male') || x.name.includes('Daniel'));
  if (pref) u.voice = pref;
  window.speechSynthesis.speak(u);
}
window.speechSynthesis && window.speechSynthesis.getVoices();

// ============================================================
//  CHAT
// ============================================================
function addMsg(role, text) {
  const msgs = document.getElementById('chat-msgs');
  const div = document.createElement('div');
  div.className = `msg ${role}`;
  div.textContent = text;
  msgs.appendChild(div);
  msgs.scrollTop = msgs.scrollHeight;
  if (role === 'user') {
    msgCount++;
    document.getElementById('chat-count').textContent = msgCount + ' EXCHANGE' + (msgCount !== 1 ? 'S' : '');
  }
}

function showTyping(v) {
  const t = document.getElementById('typing');
  t.className = 'typing' + (v ? ' show' : '');
  if (v) document.getElementById('chat-msgs').scrollTop = 99999;
}

// Build a context snapshot of current data for the AI
function buildContext() {
  const today = new Date().toISOString().split('T')[0];
  const todos = todosCache.slice(0,10).map(t => `[${t.id}] ${t.checked?'✓':'○'} ${t.text}`).join('\n') || 'None';
  const planner = plannerCache.slice(0,8).map(p => `[${p.id}] ${p.time.slice(0,5)} ${p.activity_name}`).join('\n') || 'None';
  const assigns = assignmentsCache.slice(0,8).map(a => {
    const d = Math.ceil((new Date(a.due_date+'T00:00:00') - new Date()) / 86400000);
    return `[${a.id}] ${a.completed?'✓':'○'} ${a.assignment_name} (${a.class}, due ${a.due_date}, ${d}d)`;
  }).join('\n') || 'None';
  return `\n\nCURRENT DATA (today: ${today}):\nTODOS:\n${todos}\nPLANNER (today):\n${planner}\nASSIGNMENTS:\n${assigns}`;
}

async function handleCommands(text) {
  const cmds = text.match(/(?:ADD_TODO|DELETE_TODO|CHECK_TODO|ADD_PLANNER|DELETE_PLANNER|ADD_ASSIGNMENT):[^\n]*/g) || [];
  for (const cmd of cmds) {
    try {
      if (cmd.startsWith('ADD_TODO:')) {
        await JarvisTodos.add(cmd.slice(9).trim());
      } else if (cmd.startsWith('DELETE_TODO:')) {
        await JarvisTodos.remove(parseInt(cmd.slice(12)));
      } else if (cmd.startsWith('CHECK_TODO:')) {
        await JarvisTodos.toggle(parseInt(cmd.slice(11)), true);
      } else if (cmd.startsWith('ADD_PLANNER:')) {
        const [time, ...rest] = cmd.slice(12).split('|');
        const today = new Date().toISOString().split('T')[0];
        await JarvisPlanner.add({ activity_date: today, time: time.trim(), activity_name: rest.join('|').trim() });
      } else if (cmd.startsWith('DELETE_PLANNER:')) {
        await JarvisPlanner.remove(parseInt(cmd.slice(15)));
      } else if (cmd.startsWith('ADD_ASSIGNMENT:')) {
        const [name, cls, due] = cmd.slice(15).split('|');
        await JarvisAssignments.add({ assignment_name: name.trim(), class: cls.trim(), due_date: due.trim() });
      }
    } catch(e) { console.error('Command error:', cmd, e); }
  }
  if (cmds.length) { await loadTodosUI(); await loadPlannerUI(); await loadAssignmentsUI(); }
}

async function sendChat() {
  const input = document.getElementById('chat-input');
  const text = input.value.trim();
  if (!text) return;
  input.value = '';
  addMsg('user', text);
  chatHistory.push({ role: 'user', content: text });
  showTyping(true);

  try {
    // Route through local Flask backend (jarvis.py must be running)
    const res = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: text,
        context: buildContext()
      })
    });
    const data = await res.json();
    showTyping(false);
    const reply = data.reply || 'Systems processing. Please stand by.';
    chatHistory.push({ role: 'assistant', content: reply });
    const display = reply.replace(/(?:ADD_TODO|DELETE_TODO|CHECK_TODO|ADD_PLANNER|DELETE_PLANNER|ADD_ASSIGNMENT):[^\n]*/g, '').trim();
    addMsg('bot', display || 'Done.');
    speak(display || 'Done.');
    await handleCommands(reply);
  } catch(e) {
    showTyping(false);
    addMsg('bot', 'Communication interference. Is jarvis.py running?');
  }
}

// ============================================================
//  INIT — load data + restore memory
// ============================================================
async function loadAll() {
  // Load personal site data
  await Promise.all([loadTodosUI(), loadPlannerUI(), loadAssignmentsUI()]);

  // Restore conversation memory from Jarvis project
  try {
    const history = await JarvisMemory.load(40);
    if (history.length) {
      chatHistory = history;
      // Show last 6 messages in the UI so user sees recent context
      const recent = history.slice(-6);
      const msgs = document.getElementById('chat-msgs');
      msgs.innerHTML = '';
      if (history.length > 6) {
        const notice = document.createElement('div');
        notice.style.cssText = 'font-size:9px;color:#e040fb44;text-align:center;padding:4px 0;';
        notice.textContent = `— ${history.length} messages in memory —`;
        msgs.appendChild(notice);
      }
      recent.forEach(m => addMsg(m.role === 'user' ? 'user' : 'bot', m.content));
    }
  } catch(e) {
    console.error('Memory load error:', e);
    // Non-fatal — Jarvis still works without memory
  }

  // Subscribe to realtime changes from personal site
  if (window.JarvisRealtime) {
    JarvisRealtime.subscribe(() => {
      loadTodosUI(); loadPlannerUI(); loadAssignmentsUI();
    });
  }
}
</script>
</body>
</html>