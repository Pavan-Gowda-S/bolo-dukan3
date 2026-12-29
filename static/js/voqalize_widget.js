/**
 * Bolo Dukaan × Voqalize — Zero-bundler WebRTC Voice, Compact WebGL 2
 * Talking-Head Avatar (@voqalize/avatar) & RTVI UI-Command Action Widget.
 */

const VOQ_STYLE = `
.vq-fab {
  position: fixed; right: 12px; bottom: 76px; z-index: 950;
  display: inline-flex; align-items: center; gap: 7px;
  padding: 7px 12px; border-radius: 999px; cursor: pointer;
  background: linear-gradient(135deg, #ff7a18, #af002d 85%);
  color: #fff; font: 700 12px/1.2 "Plus Jakarta Sans", system-ui, sans-serif;
  border: 1px solid rgba(255,255,255,.26);
  box-shadow: 0 8px 20px rgba(0,0,0,.45), 0 0 0 0 rgba(255,122,24,.45);
  transition: transform .15s ease, box-shadow .2s ease;
}
.vq-fab:hover { transform: translateY(-1px); }
.vq-fab.live { animation: vqPulse 1.8s infinite; background: linear-gradient(135deg, #10b981, #047857); }
@keyframes vqPulse {
  0% { box-shadow: 0 8px 20px rgba(0,0,0,.45), 0 0 0 0 rgba(16,185,129,.55); }
  70% { box-shadow: 0 8px 20px rgba(0,0,0,.45), 0 0 0 9px rgba(16,185,129,0); }
  100% { box-shadow: 0 8px 20px rgba(0,0,0,.45), 0 0 0 0 rgba(16,185,129,0); }
}
.vq-dot { width: 7px; height: 7px; border-radius: 50%; background: #fde68a; }
.vq-fab.live .vq-dot { background: #a7f3d0; }
.vq-panel {
  position: fixed; right: 12px; bottom: 118px; z-index: 951;
  width: min(216px, calc(100vw - 24px));
  background: rgba(16, 11, 29, .95); backdrop-filter: blur(16px);
  border: 1px solid rgba(255,255,255,.18); border-radius: 16px;
  padding: 8px; color: #f8fafc;
  box-shadow: 0 16px 36px rgba(0,0,0,.6);
  font-family: "Plus Jakarta Sans", system-ui, sans-serif;
}
.vq-panel.hidden { display: none; }
.vq-head { display: flex; align-items: center; justify-content: space-between; gap: 5px; padding: 0 2px; }
.vq-title { display: flex; align-items: center; gap: 5px; font-weight: 700; font-size: 11.5px; }
.vq-badge { font-size: 9px; font-weight: 700; padding: 2px 5px; border-radius: 999px; background: rgba(255,255,255,.12); color: #fde68a; }
.vq-badge.live { background: rgba(16,185,129,.22); color: #6ee7b7; }
.vq-badge.err { background: rgba(239,68,68,.24); color: #fca5a5; }
.vq-stage {
  position: relative; margin: 6px 0; height: 146px; width: 100%;
  border-radius: 12px; overflow: hidden;
  background: radial-gradient(circle at 50% 35%, rgba(255,140,66,.26), rgba(14,9,26,.96) 75%);
  border: 1.5px solid rgba(255,255,255,.14);
  transition: border-color .2s ease, box-shadow .2s ease;
}
.vq-stage.speaking {
  border-color: rgba(16,185,129,.88);
  box-shadow: 0 0 16px rgba(16,185,129,.35);
}
.vq-stage.listening {
  border-color: rgba(251,191,36,.85);
  box-shadow: 0 0 12px rgba(251,191,36,.28);
}
.vq-avatar-mount {
  position: absolute; inset: 0; width: 100%; height: 100%; z-index: 2;
  display: flex; align-items: center; justify-content: center;
}
.vq-avatar-mount canvas,
.vq-avatar-mount img,
.vq-avatar-mount video {
  width: 100% !important; height: 100% !important; object-fit: cover !important; display: block;
}
.vq-fallback {
  position: absolute; inset: 0; z-index: 1; display: flex; flex-direction: column;
  align-items: center; justify-content: center; gap: 5px; pointer-events: none;
  color: #e2e8f0; font-size: 10.5px; text-align: center; padding: 8px;
  transition: opacity .25s ease;
}
.vq-fallback.gone { opacity: 0; }
.vq-spinner {
  width: 32px; height: 32px; border-radius: 50%;
  background: radial-gradient(circle at 35% 30%, #ffd58a, #ff7a18 65%, #af002d);
  box-shadow: 0 0 16px rgba(255,122,24,.45);
  display: grid; place-items: center; font-size: 15px;
}
.vq-mood {
  position: absolute; left: 6px; bottom: 6px; z-index: 3;
  font-size: 9px; font-weight: 700; padding: 2px 6px; border-radius: 999px;
  background: rgba(10,7,18,.75); backdrop-filter: blur(6px);
  border: 1px solid rgba(255,255,255,.16); color: #f8fafc;
}
.vq-cap {
  min-height: 28px; max-height: 54px; overflow-y: auto;
  font-size: 10.5px; line-height: 1.35; color: #e2e8f0;
  background: rgba(255,255,255,.06); border-radius: 8px; padding: 5px 7px;
}
.vq-controls { display: flex; gap: 5px; margin-top: 6px; }
.vq-btn {
  flex: 1; border: 0; border-radius: 8px; padding: 5px 7px; cursor: pointer;
  font: 600 10.5px/1.2 "Plus Jakarta Sans", system-ui, sans-serif;
  background: rgba(255,255,255,.12); color: #fff;
  transition: background .15s ease;
}
.vq-btn:hover { background: rgba(255,255,255,.22); }
.vq-btn.danger { background: rgba(239,68,68,.24); color: #fecaca; }
.vq-btn.danger:hover { background: rgba(239,68,68,.38); }
.vq-btn.muted { opacity: .6; }
`;

function injectStyles() {
  if (document.getElementById("vq-styles")) return;
  const st = document.createElement("style");
  st.id = "vq-styles";
  st.textContent = VOQ_STYLE;
  document.head.appendChild(st);
}

function getPageRole() {
  const explicit = document.body?.dataset?.voqalizeRole || window.BoloVoqalizeContext?.role;
  if (explicit) return explicit;
  const p = location.pathname;
  if (p.startsWith("/dashboard") || p.startsWith("/floor")) return "owner";
  if (p.startsWith("/shop") || p.startsWith("/s/") || p.startsWith("/store")) return "store";
  return "guest";
}

function getInitContext() {
  const role = getPageRole();
  const base = { role, ...(window.BoloVoqalizeContext || {}) };
  if (role === "guest" && !base.table_token) {
    const m = location.pathname.match(/\/t\/([^/?#]+)/);
    if (m) base.table_token = m[1];
  }
  return base;
}

function toPascalCase(name) {
  return String(name || "")
    .replace(/([a-z0-9])([A-Z])/g, "$1_$2")
    .split(/[_\-\s]+/)
    .filter(Boolean)
    .map((part) => {
      if (part.toLowerCase() === "3d") return "3D";
      return part.charAt(0).toUpperCase() + part.slice(1).toLowerCase();
    })
    .join("");
}

function dispatchActionToPage(actionName, payload) {
  if (!actionName) return;
  const handlers = window.BoloVoqalizeHandlers || {};
  const pascal = toPascalCase(actionName);
  const fn = handlers[actionName] || handlers[pascal];
  console.info("[Voqalize] UI Action:", actionName, "->", pascal, payload, typeof fn === "function" ? "OK" : "NO_HANDLER");
  if (typeof fn === "function") {
    try {
      fn(payload || {});
    } catch (err) {
      console.error("[Voqalize] Handler error for", pascal, err);
    }
  } else {
    window.dispatchEvent(new CustomEvent("voqalize:action", { detail: { action: pascal, raw: actionName, payload } }));
  }
}

function handleUICommand(msg) {
  if (!msg || typeof msg !== "object") return;
  const actionName =
    msg.command || msg.action || msg.type || msg.name ||
    msg.data?.command || msg.data?.action;
  const payload =
    msg.payload ?? msg.data?.payload ?? msg.data ?? msg;
  if (actionName && actionName !== "avatar") {
    dispatchActionToPage(actionName, payload);
  }
}

async function initVoqalizeWidget() {
  let cfg;
  try {
    const res = await fetch("/api/voqalize/config");
    if (!res.ok) return;
    cfg = await res.json();
  } catch (_) {
    return;
  }
  if (!cfg || !cfg.enabled) return;

  injectStyles();

  // Preload Voqalize's WebGL 2 talking-head avatar off-screen for instant appearance
  const avatarModPromise = import("@voqalize/avatar").catch((err) => {
    console.warn("[Voqalize] Avatar loader failed:", err);
    return null;
  });
  avatarModPromise.then((mod) => {
    if (mod && typeof mod.preloadAvatar === "function") {
      try { mod.preloadAvatar(cfg.avatar_character || "kavya"); } catch (_) {}
    }
  });

  const fab = document.createElement("button");
  fab.id = "vqFab";
  fab.className = "vq-fab";
  fab.type = "button";
  fab.innerHTML = `<span class="vq-dot"></span><span>Kavya</span><span class="vq-badge">KN·HI·EN</span>`;

  const panel = document.createElement("div");
  panel.id = "vqPanel";
  panel.className = "vq-panel hidden";
  panel.innerHTML = `
    <div class="vq-head">
      <div class="vq-title"><span>Kavya</span><span class="vq-badge" id="vqStatus">Ready</span></div>
      <button class="vq-btn" id="vqMin" style="flex:0;padding:2px 6px" title="Minimize">✕</button>
    </div>
    <div class="vq-stage" id="vqStage">
      <div class="vq-avatar-mount" id="vqAvatarMount"></div>
      <div class="vq-fallback" id="vqFallback">
        <div class="vq-spinner">🪷</div>
        <div id="vqHint">Loading face…</div>
      </div>
      <div class="vq-mood" id="vqMood">Ready</div>
    </div>
    <div class="vq-cap" id="vqCap">Ask menu, order items, or split bill.</div>
    <div class="vq-controls">
      <button class="vq-btn" id="vqMute">Mute</button>
      <button class="vq-btn danger" id="vqEnd">End</button>
    </div>
  `;

  document.body.appendChild(panel);
  document.body.appendChild(fab);

  const audioEl = document.createElement("audio");
  audioEl.autoplay = true;
  audioEl.playsInline = true;
  document.body.appendChild(audioEl);

  const statusEl = panel.querySelector("#vqStatus");
  const capEl = panel.querySelector("#vqCap");
  const stageEl = panel.querySelector("#vqStage");
  const avatarMount = panel.querySelector("#vqAvatarMount");
  const fallbackEl = panel.querySelector("#vqFallback");
  const hintEl = panel.querySelector("#vqHint");
  const moodEl = panel.querySelector("#vqMood");
  const muteBtn = panel.querySelector("#vqMute");
  const endBtn = panel.querySelector("#vqEnd");
  const minBtn = panel.querySelector("#vqMin");

  let client = null;
  let avatarInstance = null;
  let mountObserver = null;
  let connected = false;
  let micMuted = false;

  function setStatus(txt, state = "") {
    statusEl.textContent = txt;
    statusEl.className = "vq-badge" + (state ? " " + state : "");
    fab.classList.toggle("live", state === "live");
    fab.querySelector("span:nth-child(2)").textContent = state === "live" ? "Kavya Live" : "Kavya";
  }

  function setMood(txt, mode = "") {
    moodEl.textContent = txt;
    stageEl.classList.toggle("speaking", mode === "speaking");
    stageEl.classList.toggle("listening", mode === "listening");
  }

  function appendCaption(who, text) {
    if (!text) return;
    capEl.textContent = `${who}: ${text}`;
  }

  function destroyAvatar() {
    if (mountObserver) {
      mountObserver.disconnect();
      mountObserver = null;
    }
    if (avatarInstance && typeof avatarInstance.destroy === "function") {
      try { avatarInstance.destroy(); } catch (_) {}
    }
    avatarInstance = null;
    avatarMount.innerHTML = "";
    fallbackEl.classList.remove("gone");
  }

  async function mountAvatar(pipecatClient) {
    const mod = await avatarModPromise;
    if (!mod || typeof mod.createAvatar !== "function") {
      hintEl.textContent = "Voice ready";
      return;
    }
    try {
      if (mountObserver) mountObserver.disconnect();
      mountObserver = new MutationObserver(() => {
        if (avatarMount.querySelector("canvas, img, video")) {
          fallbackEl.classList.add("gone");
        }
      });
      mountObserver.observe(avatarMount, { childList: true, subtree: true });

      avatarInstance = mod.createAvatar({
        mount: avatarMount,
        client: pipecatClient,
        character: cfg.avatar_character || "kavya",
        mouthGain: 1.3,
        gestureGain: 1.25,
        motionGain: 1.15,
      });

      if (avatarMount.querySelector("canvas, img, video")) {
        fallbackEl.classList.add("gone");
      }
    } catch (err) {
      console.error("[Voqalize] createAvatar error:", err);
      hintEl.textContent = "Voice active";
    }
  }

  async function startCall() {
    panel.classList.remove("hidden");
    if (connected) return;
    setStatus("…", "");
    setMood("Connecting…", "");
    hintEl.textContent = "Connecting…";

    try {
      const [{ PipecatClient }, { createVoqalizeTransport }] = await Promise.all([
        import("@pipecat-ai/client-js"),
        import("@voqalize/client-transport"),
      ]);

      const transport = createVoqalizeTransport();

      client = new PipecatClient({
        transport,
        enableMic: true,
        enableCam: false,
        callbacks: {
          onConnected: () => {
            connected = true;
            setStatus("Live", "live");
            setMood("Listening", "listening");
          },
          onDisconnected: () => {
            connected = false;
            setStatus("Ended", "");
            setMood("Ended", "");
            destroyAvatar();
          },
          onUserStartedSpeaking: () => setMood("Listening…", "listening"),
          onUserStoppedSpeaking: () => setMood("Thinking…", ""),
          onBotStartedSpeaking: () => setMood("Speaking", "speaking"),
          onBotStoppedSpeaking: () => setMood("Listening", "listening"),
          onUserInput: (data) => {
            if (data?.final && data?.text) appendCaption("You", data.text);
          },
          onUserTranscript: (data) => {
            if (data?.final && data?.text) appendCaption("You", data.text);
          },
          onBotOutput: (data) => {
            if (data?.text) appendCaption("Kavya", data.text);
          },
          onBotTranscript: (data) => {
            if (data?.text) appendCaption("Kavya", data.text);
          },
          // Voqalize sends Actions via RTVI ui-command (AND some builds emit server-message)
          onUICommand: handleUICommand,
          onServerMessage: handleUICommand,
          onTrackStarted: (track, participant) => {
            if (!participant?.local && track?.kind === "audio") {
              audioEl.srcObject = new MediaStream([track]);
              audioEl.play().catch(() => {});
            }
          },
          onError: (err) => {
            console.error("[Voqalize]", err);
            setStatus("Err", "err");
            setMood("Error", "");
            hintEl.textContent = err?.message || "Connection error";
          },
        },
      });

      // Also attach event emitter listener directly in case Pipecat routes ui-command via events only
      if (typeof client.on === "function") {
        client.on("uiCommand", handleUICommand);
        client.on("serverMessage", handleUICommand);
      }

      // Mount Voqalize's expressive WebGL 2 talking head BEFORE connecting
      mountAvatar(client);

      const connResp = await fetch(cfg.signal_url, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${cfg.publishable_key}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          agent_id: cfg.agent_id,
          init: getInitContext(),
        }),
      });
      const connParams = await connResp.json();
      if (!connResp.ok) {
        const msg = connParams?.error?.message || connParams?.detail || connParams?.info || `Signal error ${connResp.status}`;
        throw new Error(typeof msg === "string" ? msg : JSON.stringify(msg));
      }

      const wrp = connParams.webrtc_request_params || {};
      await client.connect({
        webrtcRequestParams: {
          endpoint: wrp.endpoint,
          headers: new Headers(wrp.headers || {}),
        },
        ...(connParams.ice_config ? { iceConfig: connParams.ice_config } : {}),
      });
    } catch (err) {
      console.error("[Voqalize] Failed to start:", err);
      setStatus("Ready", "err");
      setMood("Offline", "");
      hintEl.textContent = err?.message || "Could not start";
    }
  }

  async function stopCall() {
    if (client && connected) {
      try { await client.disconnect(); } catch (_) {}
    }
    connected = false;
    destroyAvatar();
    setStatus("Ready", "");
    setMood("Ready", "");
    panel.classList.add("hidden");
  }

  fab.addEventListener("click", () => {
    if (panel.classList.contains("hidden")) {
      startCall();
    } else {
      panel.classList.add("hidden");
    }
  });
  minBtn.addEventListener("click", () => panel.classList.add("hidden"));
  endBtn.addEventListener("click", stopCall);
  muteBtn.addEventListener("click", () => {
    micMuted = !micMuted;
    if (client && typeof client.enableMic === "function") client.enableMic(!micMuted);
    muteBtn.classList.toggle("muted", micMuted);
    muteBtn.textContent = micMuted ? "Unmute" : "Mute";
  });

  window.BoloVoqalize = {
    start: startCall,
    stop: stopCall,
    isConnected: () => connected,
    dispatch: handleUICommand,
    setContext: (patch) => {
      window.BoloVoqalizeContext = { ...(window.BoloVoqalizeContext || {}), ...(patch || {}) };
    },
    sendAppEvent: (name, payload) => {
      if (client && connected && typeof client.sendClientMessage === "function") {
        try { client.sendClientMessage(name, payload || {}); } catch (_) {}
      }
    },
  };
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", initVoqalizeWidget);
} else {
  initVoqalizeWidget();
}
