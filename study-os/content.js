function escapeHtml(str = "") {
  return String(str).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[c]));
}

function isExtAlive() {
  try {
    return Boolean(typeof chrome !== "undefined" && chrome.runtime && chrome.runtime.id);
  } catch {
    return false;
  }
}

// 1. ROLLING 30s YOUTUBE CAPTION BUFFER
const captionBuffer = [];
let lastCaptionText = "";

function recordVisibleCaptions() {
  const segments = Array.from(document.querySelectorAll(".ytp-caption-segment"))
    .map((el) => el.textContent.trim())
    .filter(Boolean);
  if (!segments.length) return;

  const combined = segments.join(" ");
  if (combined !== lastCaptionText) {
    lastCaptionText = combined;
    captionBuffer.push({ ts: Date.now(), text: combined });
  }

  const cutoff = Date.now() - 30000;
  while (captionBuffer.length && captionBuffer[0].ts < cutoff) captionBuffer.shift();
}

if (location.hostname.includes("youtube.com")) {
  new MutationObserver(recordVisibleCaptions).observe(document.body, {
    childList: true, subtree: true, characterData: true
  });
}

// 2. VIDEO DOUBT CAPTURE
function formatSeconds(totalSec) {
  const hrs = Math.floor(totalSec / 3600);
  const mins = Math.floor((totalSec % 3600) / 60);
  const secs = totalSec % 60;
  const pad = (n) => String(n).padStart(2, "0");
  return hrs > 0 ? `${hrs}:${pad(mins)}:${pad(secs)}` : `${pad(mins)}:${pad(secs)}`;
}

function getActiveVideo() {
  const videos = Array.from(document.querySelectorAll("video")).filter((v) => v.duration > 0);
  return videos.find((v) => !v.paused) || videos[0] || null;
}

async function captureVideoDoubt() {
  if (!isExtAlive()) return;
  const video = getActiveVideo();
  if (!video) {
    showToast("No active video detected on this page");
    return;
  }

  recordVisibleCaptions();
  const seconds = Math.floor(video.currentTime);
  const timestamp = formatSeconds(seconds);

  let timestampUrl = location.href;
  try {
    const u = new URL(location.href);
    if (u.hostname.includes("youtube.com") && u.pathname === "/watch") {
      u.searchParams.set("t", `${seconds}s`);
      timestampUrl = u.toString();
    } else if (u.hostname === "youtu.be") {
      u.searchParams.set("t", `${seconds}`);
      timestampUrl = u.toString();
    }
  } catch {}

  let captions = captionBuffer.map((c) => c.text).join(" ").trim();
  if (!captions) {
    const chapter = document.querySelector(".ytp-chapter-title-content")?.textContent?.trim();
    if (chapter) captions = `Chapter: ${chapter}`;
  }

  const videoTitle = document.title.replace(/\s*-\s*YouTube$/, "").trim() || location.hostname;
  try {
    await chrome.runtime.sendMessage({
      type: "SAVE_DOUBT",
      payload: {
        videoTitle,
        url: location.href,
        timestampUrl,
        seconds,
        timestamp,
        captions: captions.slice(-320)
      }
    });
    showToast(`Doubt logged @ ${timestamp}`);
  } catch {
    // Extension reloaded while tab was open
  }
}

document.addEventListener("keydown", (e) => {
  if (e.altKey && e.shiftKey && e.key.toLowerCase() === "d") {
    e.preventDefault();
    captureVideoDoubt();
  }
});

// 3. AUTO-BIBLIOGRAPHY (SAFE AGAINST CONTEXT INVALIDATION)
function extractMetadata() {
  const getMeta = (selectors) => {
    for (const sel of selectors) {
      const el = document.querySelector(sel);
      if (el?.content?.trim()) return el.content.trim();
    }
    return "";
  };
  const author = getMeta(['meta[name="author"]', 'meta[property="article:author"]', 'meta[name="twitter:creator"]']);
  const rawDate = getMeta(['meta[property="article:published_time"]', 'meta[name="date"]']) ||
    document.querySelector("time")?.getAttribute("datetime") || "";
  const yearMatch = rawDate.match(/\b(19|20)\d{2}\b/);

  return {
    title: document.title || location.hostname,
    url: location.href,
    author,
    date: yearMatch ? yearMatch[0] : ""
  };
}

document.addEventListener("copy", async () => {
  if (!isExtAlive()) return;

  const selected = (window.getSelection()?.toString() || "").trim();
  if (selected.length < 15) return;

  try {
    const { assignmentMode = false } = await chrome.storage.local.get("assignmentMode");
    if (!assignmentMode || !isExtAlive()) return;

    await chrome.runtime.sendMessage({
      type: "LOG_BIB_ENTRY",
      payload: { ...extractMetadata(), snippet: selected.slice(0, 100) }
    });
    showToast("Reference logged to Bibliography");
  } catch {
    // Ignore silently if extension was reloaded while tab stayed open
  }
});

// 4. SHADOW DOM OVERLAYS
function showToast(text) {
  let host = document.getElementById("studyos-toast-host");
  if (!host) {
    host = document.createElement("div");
    host.id = "studyos-toast-host";
    document.documentElement.appendChild(host);
  }
  const shadow = host.shadowRoot || host.attachShadow({ mode: "open" });
  shadow.innerHTML = `
    <style>
      .toast {
        position: fixed; bottom: 20px; right: 20px; z-index: 2147483647;
        background: #0D0F12; color: #F2F4F7; border: 1px solid #2A2F37;
        border-left: 3px solid #F5A623; padding: 9px 14px; border-radius: 6px;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        font-size: 12px; font-weight: 500; letter-spacing: 0.2px;
        box-shadow: 0 12px 28px rgba(0,0,0,0.55); animation: pop 2.4s ease forwards;
      }
      @keyframes pop {
        0% { opacity: 0; transform: translateY(8px); }
        12% { opacity: 1; transform: translateY(0); }
        85% { opacity: 1; }
        100% { opacity: 0; transform: translateY(4px); }
      }
    </style>
    <div class="toast">${escapeHtml(text)}</div>
  `;
  setTimeout(() => { shadow.innerHTML = ""; }, 2500);
}

function showQuestReadyToast({ title, xp }) {
  let host = document.getElementById("studyos-ach-host");
  if (!host) {
    host = document.createElement("div");
    host.id = "studyos-ach-host";
    document.documentElement.appendChild(host);
  }
  const shadow = host.shadowRoot || host.attachShadow({ mode: "open" });
  shadow.innerHTML = `
    <style>
      .card {
        position: fixed; bottom: 24px; right: 24px; z-index: 2147483647;
        width: 280px; background: #0B0C0E; color: #F2F4F7;
        border: 1px solid #F5A623; border-radius: 8px; padding: 12px 14px;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        box-shadow: 0 18px 40px rgba(0,0,0,0.7); animation: slide 4.4s ease forwards;
      }
      .top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px; }
      .tag { font-size: 10px; font-weight: 700; letter-spacing: 0.9px; color: #F5A623; text-transform: uppercase; }
      .xp { font-family: ui-monospace, Menlo, monospace; font-size: 11px; color: #34D399; font-weight: 700; }
      .title { font-size: 14px; font-weight: 600; margin-bottom: 2px; }
      .sub { font-size: 11px; color: #8A9099; }
      @keyframes slide {
        0% { opacity: 0; transform: translateY(14px); }
        10% { opacity: 1; transform: translateY(0); }
        88% { opacity: 1; transform: translateY(0); }
        100% { opacity: 0; transform: translateY(8px); }
      }
    </style>
    <div class="card">
      <div class="top"><span class="tag">Quest Complete</span><span class="xp">+${Number(xp)} XP</span></div>
      <div class="title">${escapeHtml(title)}</div>
      <div class="sub">Open StudyOS → Quests to claim your XP.</div>
    </div>
  `;
  setTimeout(() => { shadow.innerHTML = ""; }, 4500);
}

async function renderBossHud() {
  if (!isExtAlive()) return;
  let boss = null;
  try {
    ({ boss } = await chrome.storage.local.get("boss"));
  } catch {
    return;
  }

  const existing = document.getElementById("studyos-boss-hud");
  if (!boss || !boss.active) {
    if (existing) existing.remove();
    return;
  }

  let host = existing;
  if (!host) {
    host = document.createElement("div");
    host.id = "studyos-boss-hud";
    document.documentElement.appendChild(host);
  }
  const pct = Math.round((boss.hp / boss.maxHp) * 100);
  const alert = boss.status === "distracted";
  const shadow = host.shadowRoot || host.attachShadow({ mode: "open" });
  shadow.innerHTML = `
    <style>
      .hud {
        position: fixed; bottom: 16px; left: 16px; z-index: 2147483645;
        background: rgba(11, 12, 14, 0.94); color: #F2F4F7;
        border: 1px solid ${alert ? "#F43F5E" : "#262A31"};
        border-radius: 6px; padding: 9px 12px; width: 215px;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        box-shadow: 0 10px 26px rgba(0,0,0,0.55);
      }
      .row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; font-size: 11px; }
      .name { display: flex; align-items: center; gap: 6px; font-weight: 600; max-width: 135px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
      .dot { width: 6px; height: 6px; border-radius: 50%; background: ${alert ? "#F43F5E" : "#34D399"}; flex-shrink: 0; }
      .hp { font-family: ui-monospace, Menlo, monospace; color: #8A9099; font-size: 10.5px; }
      .track { height: 4px; background: #1C2026; border-radius: 2px; overflow: hidden; }
      .fill { height: 100%; width: ${pct}%; background: ${alert ? "#F43F5E" : "#F5A623"}; transition: width 0.35s ease; }
    </style>
    <div class="hud">
      <div class="row">
        <span class="name"><span class="dot"></span>${escapeHtml(boss.name)}</span>
        <span class="hp">${boss.hp}/${boss.maxHp}</span>
      </div>
      <div class="track"><div class="fill"></div></div>
    </div>
  `;
}

if (isExtAlive()) {
  chrome.runtime.onMessage.addListener((msg) => {
    if (!isExtAlive()) return;
    if (msg.type === "SHOW_TOAST") showToast(msg.payload?.text || msg.text || "");
    if (msg.type === "SHOW_QUEST_READY") showQuestReadyToast(msg.payload);
    if (msg.type === "TRIGGER_DOUBT_CAPTURE") captureVideoDoubt();
    if (msg.type === "SEEK_VIDEO") {
      const video = getActiveVideo();
      if (video) {
        video.currentTime = msg.seconds;
        video.play().catch(() => {});
        video.scrollIntoView({ behavior: "smooth", block: "center" });
      }
    }
  });

  chrome.storage.onChanged.addListener((changes) => {
    if (isExtAlive() && changes.boss) renderBossHud();
  });

  renderBossHud();
}
