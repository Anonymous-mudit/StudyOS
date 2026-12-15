function escapeHtml(str = "") {
  return String(str).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[c]));
}

// 1. ROLLING 30-SECOND YOUTUBE CAPTION BUFFER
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
  while (captionBuffer.length && captionBuffer[0].ts < cutoff) {
    captionBuffer.shift();
  }
}

if (location.hostname.includes("youtube.com")) {
  const captionObserver = new MutationObserver(recordVisibleCaptions);
  captionObserver.observe(document.body, { childList: true, subtree: true, characterData: true });
}

// 2. LECTURE DOUBT CAPTURE & VIDEO SEEKING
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

function captureVideoDoubt() {
  const video = getActiveVideo();
  if (!video) {
    showToast("No active video found on this tab");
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

  chrome.runtime.sendMessage({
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

  showToast(`Doubt saved at ${timestamp}!`);
}

document.addEventListener("keydown", (e) => {
  if (e.altKey && e.shiftKey && e.key.toLowerCase() === "d") {
    e.preventDefault();
    captureVideoDoubt();
  }
});

// 3. AUTO-BIBLIOGRAPHY ON CTRL+C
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
  const { assignmentMode = false } = await chrome.storage.local.get("assignmentMode");
  if (!assignmentMode) return;

  const selected = window.getSelection()?.toString().trim() || "";
  if (selected.length < 15) return;

  const meta = extractMetadata();
  chrome.runtime.sendMessage({
    type: "LOG_BIB_ENTRY",
    payload: { ...meta, snippet: selected.slice(0, 100) }
  });

  showToast("Source logged to Bibliography");
});

// 4. SHADOW DOM TOASTS & BOSS-FIGHT HUD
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
        background: #0f172a; color: #f8fafc; border: 1px solid #38bdf8;
        padding: 10px 14px; border-radius: 10px; font-family: system-ui, sans-serif;
        font-size: 13px; font-weight: 600; box-shadow: 0 10px 25px rgba(0,0,0,0.4);
        animation: fadeInOut 2.2s ease forwards;
      }
      @keyframes fadeInOut {
        0% { opacity: 0; transform: translateY(8px); }
        12% { opacity: 1; transform: translateY(0); }
        85% { opacity: 1; }
        100% { opacity: 0; transform: translateY(4px); }
      }
    </style>
    <div class="toast">⚡ ${escapeHtml(text)}</div>
  `;
  setTimeout(() => { shadow.innerHTML = ""; }, 2300);
}

function showAchievementToast({ title, desc }) {
  let host = document.getElementById("studyos-ach-host");
  if (!host) {
    host = document.createElement("div");
    host.id = "studyos-ach-host";
    document.documentElement.appendChild(host);
  }
  const shadow = host.shadowRoot || host.attachShadow({ mode: "open" });
  shadow.innerHTML = `
    <style>
      .ach {
        position: fixed; bottom: 24px; right: 24px; z-index: 2147483647;
        width: 290px; background: #111827; color: #f8fafc;
        border: 2px solid #f59e0b; border-radius: 10px; padding: 12px 14px;
        font-family: system-ui, sans-serif; display: flex; gap: 12px; align-items: center;
        box-shadow: 0 14px 35px rgba(0,0,0,0.6); animation: slideUp 4s ease forwards;
      }
      .icon { font-size: 26px; }
      .kicker { font-size: 10px; text-transform: uppercase; letter-spacing: 1px; color: #fbbf24; font-weight: 700; }
      .title { font-size: 14px; font-weight: 700; margin: 2px 0; }
      .desc { font-size: 11px; color: #9ca3af; }
      @keyframes slideUp {
        0% { opacity: 0; transform: translateY(20px); }
        10% { opacity: 1; transform: translateY(0); }
        88% { opacity: 1; transform: translateY(0); }
        100% { opacity: 0; transform: translateY(10px); }
      }
    </style>
    <div class="ach">
      <div class="icon">🏆</div>
      <div>
        <div class="kicker">Achievement Unlocked (+50 XP)</div>
        <div class="title">${escapeHtml(title)}</div>
        <div class="desc">${escapeHtml(desc)}</div>
      </div>
    </div>
  `;
  setTimeout(() => { shadow.innerHTML = ""; }, 4100);
}

async function renderBossHud() {
  const { boss } = await chrome.storage.local.get("boss");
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
  const shadow = host.shadowRoot || host.attachShadow({ mode: "open" });
  shadow.innerHTML = `
    <style>
      .hud {
        position: fixed; bottom: 16px; left: 16px; z-index: 2147483645;
        background: rgba(15, 23, 42, 0.92); color: #f8fafc; border: 1px solid #334155;
        border-radius: 10px; padding: 8px 12px; width: 200px;
        font-family: system-ui, sans-serif; box-shadow: 0 8px 20px rgba(0,0,0,0.4);
      }
      .row { display: flex; justify-content: space-between; font-size: 11px; font-weight: 700; margin-bottom: 5px; }
      .bar { height: 7px; background: #1e293b; border-radius: 99px; overflow: hidden; }
      .fill { height: 100%; width: ${pct}%; background: linear-gradient(90deg, #ef4444, #f97316); transition: width 0.4s; }
    </style>
    <div class="hud">
      <div class="row"><span>👾 ${escapeHtml(boss.name.slice(0, 18))}</span><span>${boss.hp}/${boss.maxHp}</span></div>
      <div class="bar"><div class="fill"></div></div>
    </div>
  `;
}

chrome.runtime.onMessage.addListener((msg) => {
  if (msg.type === "SHOW_TOAST") showToast(msg.text);
  if (msg.type === "SHOW_ACHIEVEMENT") showAchievementToast(msg.payload);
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
  if (changes.boss) renderBossHud();
});
renderBossHud();
