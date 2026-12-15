const DEFAULT_DISTRACTIONS = [
  "instagram.com", "x.com", "twitter.com", "reddit.com", "netflix.com", "twitch.tv", "facebook.com"
];

const AVATAR_PRESETS = {
  amber:   { bg: "#2B1F0B", fg: "#F5A623" },
  emerald: { bg: "#0B261E", fg: "#34D399" },
  cobalt:  { bg: "#0E1E36", fg: "#60A5FA" },
  crimson: { bg: "#2D0F18", fg: "#F43F5E" },
  violet:  { bg: "#1E1636", fg: "#A78BFA" },
  slate:   { bg: "#1F232A", fg: "#E2E8F0" }
};

const TIERS = [
  { name: "INITIATE", min: 0 },
  { name: "APPRENTICE", min: 300 },
  { name: "SCHOLAR", min: 750 },
  { name: "VANGUARD", min: 1400 },
  { name: "ARCHIVIST", min: 2300 },
  { name: "GRANDMASTER", min: 3500 }
];

const QUESTS = [
  {
    id: "iron_focus_30", title: "Iron Focus", tier: "ENDURANCE",
    desc: "Stay focused for 30 consecutive minutes with zero distraction hits.",
    xp: 180, target: 30, unit: "min",
    progress: (s) => Math.floor((s.maxStreakSeconds || 0) / 60)
  },
  {
    id: "deep_work_120", title: "Deep Work Grind", tier: "ENDURANCE",
    desc: "Accumulate 120 total focused minutes inside Boss sessions.",
    xp: 350, target: 120, unit: "min",
    progress: (s) => Math.floor((s.focusSeconds || 0) / 60)
  },
  {
    id: "flawless_clear", title: "Flawless Execution", tier: "HARD",
    desc: "Defeat a 25+ minute Boss without letting it heal once.",
    xp: 220, target: 1, unit: "clear",
    progress: (s) => s.flawlessBosses || 0
  },
  {
    id: "midnight_grind", title: "Midnight Oil", tier: "ENDURANCE",
    desc: "Log 45 focused minutes between 11:00 PM and 4:00 AM.",
    xp: 260, target: 45, unit: "min",
    progress: (s) => Math.floor((s.nightFocusSeconds || 0) / 60)
  },
  {
    id: "boss_hunter_5", title: "Boss Hunter", tier: "MASTERY",
    desc: "Defeat 5 Study Bosses (minimum 25 min duration each).",
    xp: 450, target: 5, unit: "bosses",
    progress: (s) => s.bossesDefeated25Plus || 0
  },
  {
    id: "research_archivist", title: "Research Archivist", tier: "WORK",
    desc: "Clip 15 items to Cheat Sheet and log 8 unique bibliography sources.",
    xp: 200, target: 23, unit: "pts",
    progress: (s, ctx) => Math.min(15, s.clipsTotal || 0) + Math.min(8, ctx.bibCount || 0)
  },
  {
    id: "doubt_resolver", title: "Active Learner", tier: "WORK",
    desc: "Capture 10 lecture doubts and promote 5 resolved answers to Cheat Sheet.",
    xp: 240, target: 15, unit: "pts",
    progress: (s) => Math.min(10, s.doubtsCaptured || 0) + Math.min(5, s.doubtsPromoted || 0)
  },
  {
    id: "exam_packager", title: "Exam Ready", tier: "WORK",
    desc: "Export 3 compiled PDF Cheat Sheets (at least 5 items per sheet).",
    xp: 160, target: 3, unit: "exports",
    progress: (s) => s.pdfExports || 0
  }
];

function escapeHtml(str = "") {
  return String(str).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[c]));
}

function getInitials(name = "S") {
  const parts = String(name).trim().split(/[\s_]+/).filter(Boolean);
  if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase();
  return (parts[0] || "S").slice(0, 2).toUpperCase();
}

function buildAvatarHtml(prof = {}, fontSize = 13) {
  if (prof.avatarType === "upload" && prof.avatarData && prof.avatarData.startsWith("data:image/")) {
    return `<img class="avatar-img" src="${prof.avatarData}" alt="Avatar" />`;
  }
  const preset = AVATAR_PRESETS[prof.avatarPreset] || AVATAR_PRESETS.amber;
  return `<div class="avatar-monogram" style="background:${preset.bg}; color:${preset.fg}; font-size:${fontSize}px;">${escapeHtml(getInitials(prof.handle || "S"))}</div>`;
}

function formatAcademicInfo(prof = {}) {
  return [prof.course, prof.semester, prof.institution].map((s) => (s || "").trim()).filter(Boolean).join(" · ");
}

function getTierInfo(xp) {
  let current = TIERS[0];
  let next = TIERS[1];
  for (let i = 0; i < TIERS.length; i++) {
    if (xp >= TIERS[i].min) {
      current = TIERS[i];
      next = TIERS[i + 1] || null;
    }
  }
  const pct = next ? Math.min(100, Math.round(((xp - current.min) / (next.min - current.min)) * 100)) : 100;
  return { name: current.name, nextMin: next ? next.min : null, pct };
}

// NAVIGATION
document.querySelectorAll(".nav-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".nav-btn, .panel").forEach((el) => el.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
    if (btn.dataset.tab === "ranks") renderLeaderboard();
  });
});

document.querySelectorAll(".seg-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".seg-btn, .subpanel").forEach((el) => el.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`sub-${btn.dataset.sub}`).classList.add("active");
  });
});

// STUDENT PROFILE MODAL
let draftAvatar = { avatarType: "preset", avatarPreset: "amber", avatarData: "" };

function refreshModalAvatarPreview() {
  const preview = document.getElementById("modal-avatar-preview");
  const name = document.getElementById("prof-name").value.trim() || "Scholar";
  preview.innerHTML = buildAvatarHtml({ ...draftAvatar, handle: name }, 20);

  document.querySelectorAll(".preset-swatch").forEach((sw) => {
    const active = draftAvatar.avatarType === "preset" && draftAvatar.avatarPreset === sw.dataset.preset;
    sw.classList.toggle("active", active);
  });
}

async function openProfileModal() {
  const { profile = {} } = await chrome.storage.local.get("profile");
  document.getElementById("prof-name").value = profile.handle || "";
  document.getElementById("prof-course").value = profile.course || "";
  document.getElementById("prof-semester").value = profile.semester || "";
  document.getElementById("prof-college").value = profile.institution || "";
  document.getElementById("prof-goal").value = profile.goal || "";

  draftAvatar = {
    avatarType: profile.avatarType || "preset",
    avatarPreset: profile.avatarPreset || "amber",
    avatarData: profile.avatarData || ""
  };
  refreshModalAvatarPreview();
  document.getElementById("profile-modal").style.display = "flex";
}

function closeProfileModal() {
  document.getElementById("profile-modal").style.display = "none";
}

document.getElementById("open-profile-btn").addEventListener("click", openProfileModal);
document.getElementById("avatar-trigger").addEventListener("click", openProfileModal);
document.getElementById("close-profile-btn").addEventListener("click", closeProfileModal);
document.getElementById("cancel-profile-btn").addEventListener("click", closeProfileModal);
document.getElementById("profile-modal").addEventListener("click", (e) => {
  if (e.target.id === "profile-modal") closeProfileModal();
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") closeProfileModal();
});

document.getElementById("prof-name").addEventListener("input", refreshModalAvatarPreview);

document.querySelectorAll(".preset-swatch").forEach((sw) => {
  sw.addEventListener("click", () => {
    draftAvatar = { avatarType: "preset", avatarPreset: sw.dataset.preset, avatarData: "" };
    refreshModalAvatarPreview();
  });
});

document.getElementById("clear-avatar-btn").addEventListener("click", () => {
  draftAvatar = { avatarType: "preset", avatarPreset: "amber", avatarData: "" };
  document.getElementById("avatar-file-input").value = "";
  refreshModalAvatarPreview();
});

document.getElementById("avatar-file-input").addEventListener("change", (e) => {
  const file = e.target.files?.[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    const img = new Image();
    img.onload = () => {
      const size = 128;
      const canvas = document.createElement("canvas");
      canvas.width = size;
      canvas.height = size;
      const ctx = canvas.getContext("2d");
      const minSide = Math.min(img.width, img.height);
      const sx = (img.width - minSide) / 2;
      const sy = (img.height - minSide) / 2;
      ctx.drawImage(img, sx, sy, minSide, minSide, 0, 0, size, size);
      draftAvatar = {
        avatarType: "upload",
        avatarPreset: draftAvatar.avatarPreset,
        avatarData: canvas.toDataURL("image/jpeg", 0.82)
      };
      refreshModalAvatarPreview();
    };
    img.src = reader.result;
  };
  reader.readAsDataURL(file);
});

document.getElementById("save-profile-btn").addEventListener("click", async () => {
  const handle = document.getElementById("prof-name").value.trim().slice(0, 24) || "Scholar";
  const course = document.getElementById("prof-course").value.trim().slice(0, 20);
  const semester = document.getElementById("prof-semester").value.trim().slice(0, 16);
  const institution = document.getElementById("prof-college").value.trim().slice(0, 40);
  const goal = document.getElementById("prof-goal").value.trim().slice(0, 64);

  const { profile = {} } = await chrome.storage.local.get("profile");
  const updated = {
    id: profile.id || crypto.randomUUID(),
    handle,
    course,
    semester,
    institution,
    goal,
    ...draftAvatar
  };

  await chrome.storage.local.set({ profile: updated });
  chrome.runtime.sendMessage({ type: "SYNC_GLOBAL_NOW" });
  setTimeout(renderLeaderboard, 400);
  closeProfileModal();
});

// HEADER & QUESTS
async function renderHeaderAndQuests() {
  const { stats = {}, profile = { handle: "Scholar" }, claimedQuests = {}, bibliography = [] } =
    await chrome.storage.local.get(["stats", "profile", "claimedQuests", "bibliography"]);

  const xp = stats.xp || 0;
  const focusMins = Math.floor((stats.focusSeconds || 0) / 60);
  const tier = getTierInfo(xp);

  document.getElementById("hdr-avatar").innerHTML = buildAvatarHtml(profile, 13);
  document.getElementById("hdr-handle").textContent = profile.handle || "Scholar";
  document.getElementById("hdr-tier").textContent = tier.name;

  const acad = formatAcademicInfo(profile);
  const acadEl = document.getElementById("hdr-academic");
  acadEl.textContent = acad || "Tap Profile to add course & college";
  acadEl.style.color = acad ? "#C5CBD4" : "#6B7280";

  document.getElementById("hdr-meta").textContent = `${focusMins}m focused · ${stats.bossesDefeated25Plus || 0} bosses`;
  document.getElementById("hdr-xp").textContent = `${xp.toLocaleString()} XP`;
  document.getElementById("hdr-next").textContent = tier.nextMin ? `Next: ${tier.nextMin}` : "MAX TIER";
  document.getElementById("hdr-xp-fill").style.width = `${tier.pct}%`;

  const goalEl = document.getElementById("hdr-goal");
  if (profile.goal && profile.goal.trim()) {
    goalEl.textContent = `Goal: ${profile.goal.trim()}`;
    goalEl.style.display = "block";
  } else {
    goalEl.style.display = "none";
  }

  const list = document.getElementById("quests-list");
  list.innerHTML = "";
  let claimedCount = 0;
  let readyCount = 0;

  QUESTS.forEach((q) => {
    const raw = q.progress(stats, { bibCount: bibliography.length });
    const val = Math.min(q.target, raw);
    const pct = Math.round((val / q.target) * 100);
    const isClaimed = Boolean(claimedQuests[q.id]);
    const isReady = !isClaimed && val >= q.target;

    if (isClaimed) claimedCount++;
    if (isReady) readyCount++;

    const card = document.createElement("div");
    card.className = `quest-card ${isReady ? "ready" : ""} ${isClaimed ? "claimed" : ""}`;
    card.innerHTML = `
      <div class="row-between" style="margin-bottom:4px;">
        <div class="row" style="gap:6px;">
          <span class="card-title">${escapeHtml(q.title)}</span>
          <span class="q-tier">${q.tier}</span>
        </div>
        <span class="mono-accent">+${q.xp} XP</span>
      </div>
      <div class="muted">${escapeHtml(q.desc)}</div>
      <div class="q-track"><div class="q-fill" style="width:${pct}%;"></div></div>
      <div class="card-foot">
        <span>${val} / ${q.target} ${q.unit}</span>
        <span>${isClaimed ? "CLAIMED" : isReady ? "READY TO CLAIM" : `${pct}%`}</span>
      </div>
      ${isReady ? `<button class="btn claim">Claim +${q.xp} XP</button>` : ""}
    `;

    if (isReady) {
      card.querySelector(".claim").addEventListener("click", () => {
        chrome.runtime.sendMessage({ type: "CLAIM_QUEST", questId: q.id });
      });
    }
    list.appendChild(card);
  });

  document.getElementById("quests-done-count").textContent = `${claimedCount}/${QUESTS.length}`;
  document.getElementById("quest-dot").style.display = readyCount > 0 ? "block" : "none";
}

// NOTES & BIBLIOGRAPHY
function formatCitation(entry, style, index) {
  let fallback = "Web Source";
  try { fallback = new URL(entry.url).hostname.replace(/^www\./, ""); } catch {}
  const author = entry.author || fallback;
  const year = entry.date || "n.d.";
  const accessed = new Date(entry.accessedAt || Date.now()).toLocaleDateString("en-US", {
    year: "numeric", month: "short", day: "numeric"
  });
  if (style === "IEEE") return `[${index + 1}] ${author}, "${entry.title}," ${year}. [Online]. Available: ${entry.url}. [Accessed: ${accessed}].`;
  if (style === "MLA") return `${author}. "${entry.title}." Web. Accessed ${accessed}. <${entry.url}>.`;
  return `${author}. (${year}). ${entry.title}. Retrieved ${accessed}, from ${entry.url}`;
}

async function renderSheetAndBib() {
  const { cheatSheet = [], bibliography = [], assignmentMode = false, sheetTitle = "" } =
    await chrome.storage.local.get(["cheatSheet", "bibliography", "assignmentMode", "sheetTitle"]);

  const titleInput = document.getElementById("sheet-title");
  if (document.activeElement !== titleInput) titleInput.value = sheetTitle;
  document.getElementById("assignment-toggle").checked = assignmentMode;

  const sheetList = document.getElementById("sheet-list");
  sheetList.innerHTML = cheatSheet.length ? "" : `<div class="card muted">No clips yet. Right-click text or diagrams on any webpage to capture.</div>`;

  cheatSheet.forEach((item) => {
    const card = document.createElement("div");
    card.className = "card";
    let body = "";
    if (item.type === "code") body = `<pre><code>${escapeHtml(item.content)}</code></pre>`;
    else if (item.type === "image") body = `<img src="${escapeHtml(item.content)}" alt="Diagram" />`;
    else body = `<div style="white-space:pre-wrap; padding-right:16px;">${escapeHtml(item.content)}</div>`;

    card.innerHTML = `
      <button class="del-x">×</button>
      ${body}
      <div class="card-foot"><span>${escapeHtml((item.sourceTitle || "Manual").slice(0, 34))}</span><span>${item.type.toUpperCase()}</span></div>
    `;
    card.querySelector(".del-x").addEventListener("click", () => {
      chrome.storage.local.set({ cheatSheet: cheatSheet.filter((c) => c.id !== item.id) });
    });
    sheetList.appendChild(card);
  });

  const style = document.getElementById("citation-style").value;
  const bibList = document.getElementById("bib-list");
  bibList.innerHTML = bibliography.length ? "" : `<div class="card muted">Enable Assignment Mode and press Ctrl+C on any article to auto-log citations.</div>`;

  bibliography.forEach((entry, i) => {
    const card = document.createElement("div");
    card.className = "card";
    card.innerHTML = `
      <button class="del-x">×</button>
      <div style="padding-right:18px; line-height:1.45;">${escapeHtml(formatCitation(entry, style, i))}</div>
      <div class="card-foot"><span>"${escapeHtml((entry.snippet || "").slice(0, 40))}..."</span></div>
    `;
    card.querySelector(".del-x").addEventListener("click", () => {
      chrome.storage.local.set({ bibliography: bibliography.filter((b) => b.id !== entry.id) });
    });
    bibList.appendChild(card);
  });
}

// BOSS HUD TAB
async function renderBossTab() {
  const { boss, stats = {}, distractions = DEFAULT_DISTRACTIONS } =
    await chrome.storage.local.get(["boss", "stats", "distractions"]);

  document.getElementById("boss-streak").textContent = `${Math.floor((stats.currentStreakSeconds || 0) / 60)}m`;
  document.getElementById("boss-best").textContent = `${Math.floor((stats.maxStreakSeconds || 0) / 60)}m`;

  const spawnBox = document.getElementById("boss-spawn-box");
  const activeBox = document.getElementById("boss-active-box");

  if (boss && boss.active) {
    spawnBox.style.display = "none";
    activeBox.style.display = "block";
    document.getElementById("active-boss-name").textContent = boss.name;
    document.getElementById("active-boss-hp").textContent = `${boss.hp} / ${boss.maxHp} HP`;
    document.getElementById("active-boss-bar").style.width = `${Math.round((boss.hp / boss.maxHp) * 100)}%`;
    document.getElementById("boss-hits").textContent = `Distractions: ${boss.distractionsHit || 0}`;
    const qEl = document.getElementById("boss-quality");
    if ((boss.distractionsHit || 0) === 0) {
      qEl.textContent = "FLAWLESS"; qEl.className = "tag-emerald";
    } else if (boss.distractionsHit <= 3) {
      qEl.textContent = "CLEAN"; qEl.className = "mono-accent";
    } else {
      qEl.textContent = "SLOPPY (50% XP)"; qEl.className = "tag-crimson";
    }
    document.getElementById("boss-log").textContent = boss.lastEvent || "";
  } else {
    spawnBox.style.display = "flex";
    activeBox.style.display = "none";
  }

  const tagsEl = document.getElementById("distract-tags");
  tagsEl.innerHTML = "";
  distractions.forEach((d) => {
    const chip = document.createElement("span");
    chip.className = "domain-chip";
    chip.innerHTML = `${escapeHtml(d)}<button title="Remove">×</button>`;
    chip.querySelector("button").addEventListener("click", () => {
      chrome.storage.local.set({ distractions: distractions.filter((x) => x !== d) });
    });
    tagsEl.appendChild(chip);
  });
}

// DOUBTS TAB
async function renderDoubts() {
  const { doubts = [] } = await chrome.storage.local.get("doubts");
  const list = document.getElementById("doubts-list");
  if (!doubts.length) {
    list.innerHTML = `<div class="card muted">No lecture doubts saved yet. Play a video and press Alt+D.</div>`;
    return;
  }

  list.innerHTML = "";
  doubts.forEach((doubt) => {
    const card = document.createElement("div");
    card.className = "card";
    card.innerHTML = `
      <button class="del-x">×</button>
      <div class="row" style="margin-bottom:6px; padding-right:18px;">
        <button class="btn subtle jump-btn" style="padding:3px 7px; font-family:var(--mono); color:var(--amber);">${escapeHtml(doubt.timestamp)}</button>
        <span class="card-title" style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${escapeHtml(doubt.videoTitle)}</span>
      </div>
      ${doubt.captions ? `<div class="log-box" style="margin-bottom:7px;">"${escapeHtml(doubt.captions)}"</div>` : ""}
      <textarea class="res-input" rows="2" placeholder="Write resolved explanation...">${escapeHtml(doubt.resolution || "")}</textarea>
      <div class="row" style="margin-top:6px;">
        <button class="btn subtle search-btn" style="flex:1;">Search</button>
        <button class="btn ${doubt.promoted ? "subtle" : "primary"} promote-btn" style="flex:1.5;">
          ${doubt.promoted ? "Promoted" : "Promote to Sheet"}
        </button>
      </div>
    `;

    card.querySelector(".jump-btn").addEventListener("click", () => {
      chrome.runtime.sendMessage({ type: "JUMP_TO_DOUBT", payload: doubt });
    });
    card.querySelector(".res-input").addEventListener("change", async (e) => {
      const { doubts: curr = [] } = await chrome.storage.local.get("doubts");
      const target = curr.find((d) => d.id === doubt.id);
      if (target) {
        target.resolution = e.target.value;
        await chrome.storage.local.set({ doubts: curr });
      }
    });
    card.querySelector(".search-btn").addEventListener("click", () => {
      const q = encodeURIComponent(`${doubt.videoTitle} ${doubt.captions || doubt.resolution}`.trim());
      chrome.tabs.create({ url: `https://www.google.com/search?q=${q}` });
    });
    card.querySelector(".promote-btn").addEventListener("click", () => {
      chrome.runtime.sendMessage({ type: "PROMOTE_DOUBT", doubtId: doubt.id });
    });
    card.querySelector(".del-x").addEventListener("click", () => {
      chrome.storage.local.set({ doubts: doubts.filter((d) => d.id !== doubt.id) });
    });
    list.appendChild(card);
  });
}

// LIVE LEADERBOARD (REAL USERS ONLY + 35s AUTO-REFRESH)
let rtSocket = null;
let rtHeartbeat = null;
let rtRef = 1;

function setRealtimeStatus(state, countText) {
  const dot = document.getElementById("rt-dot");
  const statusEl = document.getElementById("rt-status-text");
  const countEl = document.getElementById("rt-user-count");
  if (dot) dot.style.background = state === "live" ? "#34D399" : state === "error" ? "#F43F5E" : "#F5A623";
  if (statusEl) statusEl.textContent = state === "error" ? "Leaderboard Offline" : "Live Leaderboard";
  if (countEl && countText) countEl.textContent = countText;
}

function connectRealtime() {
  const cfg = self.STUDYOS_DB || {};
  if (!cfg.url || !cfg.key || cfg.url.includes("YOUR_PROJECT_ID")) {
    setRealtimeStatus("error", "Add Supabase URL & key in .env, then run build_studyos.py");
    return;
  }
  if (rtSocket && (rtSocket.readyState === WebSocket.OPEN || rtSocket.readyState === WebSocket.CONNECTING)) return;

  const host = cfg.url.replace(/^https?:\/\//, "");
  const wsUrl = `wss://${host}/realtime/v1/websocket?apikey=${encodeURIComponent(cfg.key)}&vsn=1.0.0`;
  rtSocket = new WebSocket(wsUrl);

  rtSocket.onopen = () => {
    rtSocket.send(JSON.stringify({
      topic: "realtime:public:studyos_leaderboard",
      event: "phx_join",
      payload: {
        config: {
          broadcast: { self: false },
          presence: { key: "" },
          postgres_changes: [{ event: "*", schema: "public", table: "studyos_leaderboard" }]
        }
      },
      ref: String(++rtRef)
    }));
    clearInterval(rtHeartbeat);
    rtHeartbeat = setInterval(() => {
      if (rtSocket?.readyState === WebSocket.OPEN) {
        rtSocket.send(JSON.stringify({ topic: "phoenix", event: "heartbeat", payload: {}, ref: String(++rtRef) }));
      }
    }, 25000);
  };

  rtSocket.onmessage = (evt) => {
    try {
      const msg = JSON.parse(evt.data);
      if (msg.event === "phx_reply" && msg.topic === "realtime:public:studyos_leaderboard" && msg.payload?.status === "ok") {
        setRealtimeStatus("live");
      }
      if (msg.event === "postgres_changes") {
        renderLeaderboard();
      }
    } catch {}
  };

  rtSocket.onclose = () => {
    clearInterval(rtHeartbeat);
    setRealtimeStatus("connecting");
    setTimeout(connectRealtime, 4000);
  };
}

async function renderLeaderboard() {
  const cfg = self.STUDYOS_DB || {};
  const listEl = document.getElementById("leaderboard-list");
  const { profile = { id: "me", handle: "Scholar" } } = await chrome.storage.local.get("profile");

  if (!cfg.url || !cfg.key || cfg.url.includes("YOUR_PROJECT_ID")) {
    setRealtimeStatus("error", "Setup required");
    listEl.innerHTML = `<div class="card muted">Add your Supabase URL and Publishable Key to <b>.env</b>, run <b>python build_studyos.py</b>, and reload the extension.</div>`;
    return;
  }

  const headers = { apikey: cfg.key };
  if (cfg.key.startsWith("eyJ")) headers.Authorization = `Bearer ${cfg.key}`;

  let entries = [];
  try {
    const res = await fetch(`${cfg.url}/rest/v1/studyos_leaderboard?select=*&order=xp.desc&limit=50`, { headers });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const rows = await res.json();
    entries = rows.map((r) => {
      const isMe = r.user_id === profile.id;
      return {
        id: r.user_id,
        handle: r.handle || "Scholar",
        course: r.course || "",
        xp: r.xp || 0,
        focusMinutes: r.focus_minutes || 0,
        bosses: r.bosses_defeated || 0,
        avatarType: isMe ? profile.avatarType : "preset",
        avatarPreset: isMe ? profile.avatarPreset : (r.avatar_preset || "slate"),
        avatarData: isMe ? profile.avatarData : "",
        isMe
      };
    });
    const isLive = rtSocket?.readyState === WebSocket.OPEN;
    setRealtimeStatus(
      isLive ? "live" : "connecting",
      `${entries.length} real user${entries.length === 1 ? "" : "s"} · refreshes every 35s`
    );
  } catch (err) {
    setRealtimeStatus("error", "Connection failed — check URL/key");
    listEl.innerHTML = `<div class="card muted">Could not reach Supabase (${escapeHtml(err.message)}). Verify your URL, Publishable key, and SQL policies.</div>`;
    return;
  }

  if (!entries.length) {
    listEl.innerHTML = `<div class="card muted">No users synced yet. Save your profile from the top bar to appear first.</div>`;
    return;
  }

  listEl.innerHTML = "";
  entries.forEach((user, idx) => {
    const rank = idx + 1;
    const tier = getTierInfo(user.xp);
    const hrs = (user.focusMinutes / 60).toFixed(1);
    const subParts = [user.course, tier.name, `${hrs}h`, `${user.bosses} bosses`].filter(Boolean).join(" · ");

    const row = document.createElement("div");
    row.className = `lb-row ${rank <= 3 ? `rank-${rank}` : ""} ${user.isMe ? "is-me" : ""}`;
    row.innerHTML = `
      <div class="lb-pos">#${rank}</div>
      <div class="avatar-slot sm">${buildAvatarHtml(user, 10)}</div>
      <div style="min-width:0;">
        <div class="lb-name">
          ${escapeHtml(user.handle)}
          ${user.isMe ? `<span class="you-tag">YOU</span>` : ""}
        </div>
        <div class="mono-sub" style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${escapeHtml(subParts)}</div>
      </div>
      <div class="lb-xp">${user.xp.toLocaleString()} XP</div>
    `;
    listEl.appendChild(row);
  });
}

// EVENT BINDINGS
document.getElementById("sheet-title").addEventListener("input", (e) => {
  chrome.storage.local.set({ sheetTitle: e.target.value });
});

document.getElementById("add-note-btn").addEventListener("click", async () => {
  const input = document.getElementById("manual-note");
  const text = input.value.trim();
  if (!text) return;
  const { cheatSheet = [] } = await chrome.storage.local.get("cheatSheet");
  cheatSheet.unshift({ id: crypto.randomUUID(), type: "note", content: text, sourceTitle: "Manual Note", url: "" });
  await chrome.storage.local.set({ cheatSheet });
  input.value = "";
});

document.getElementById("clear-sheet-btn").addEventListener("click", () => {
  if (confirm("Clear all Cheat Sheet items?")) chrome.storage.local.set({ cheatSheet: [] });
});

document.getElementById("export-pdf-btn").addEventListener("click", () => {
  chrome.runtime.sendMessage({ type: "LOG_PDF_EXPORT" });
  chrome.tabs.create({ url: chrome.runtime.getURL("print.html") });
});

document.getElementById("assignment-toggle").addEventListener("change", (e) => {
  chrome.storage.local.set({ assignmentMode: e.target.checked });
});

document.getElementById("citation-style").addEventListener("change", renderSheetAndBib);

document.getElementById("copy-bib-btn").addEventListener("click", async () => {
  const { bibliography = [] } = await chrome.storage.local.get("bibliography");
  const style = document.getElementById("citation-style").value;
  await navigator.clipboard.writeText(bibliography.map((e, i) => formatCitation(e, style, i)).join("\n\n"));
  const btn = document.getElementById("copy-bib-btn");
  btn.textContent = "Copied";
  setTimeout(() => (btn.textContent = "Copy All"), 1400);
});

document.getElementById("clear-bib-btn").addEventListener("click", () => {
  if (confirm("Clear all Bibliography references?")) chrome.storage.local.set({ bibliography: [] });
});

document.getElementById("capture-now-btn").addEventListener("click", async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (tab?.id) chrome.tabs.sendMessage(tab.id, { type: "TRIGGER_DOUBT_CAPTURE" }).catch(() => {});
});

document.getElementById("clear-doubts-btn").addEventListener("click", () => {
  if (confirm("Clear all saved doubts?")) chrome.storage.local.set({ doubts: [] });
});

document.getElementById("spawn-boss-btn").addEventListener("click", () => {
  const name = document.getElementById("boss-name").value.trim() || "Exam Boss";
  const minutes = Number(document.getElementById("boss-mins").value);
  chrome.runtime.sendMessage({ type: "SPAWN_BOSS", payload: { name, minutes } });
});

document.getElementById("stop-boss-btn").addEventListener("click", () => {
  if (confirm("Abandon encounter? You will receive 0 XP and your streak will reset.")) {
    chrome.runtime.sendMessage({ type: "STOP_BOSS" });
  }
});

document.getElementById("add-distract-btn").addEventListener("click", async () => {
  const input = document.getElementById("distract-input");
  const clean = input.value.trim().toLowerCase().replace(/^https?:\/\/(www\.)?/, "").split("/")[0];
  if (!clean) return;
  const { distractions = DEFAULT_DISTRACTIONS } = await chrome.storage.local.get("distractions");
  if (!distractions.includes(clean)) {
    await chrome.storage.local.set({ distractions: [...distractions, clean] });
  }
  input.value = "";
});

chrome.storage.onChanged.addListener((changes) => {
  if (changes.cheatSheet || changes.bibliography || changes.assignmentMode || changes.sheetTitle) renderSheetAndBib();
  if (changes.boss || changes.distractions || changes.stats) renderBossTab();
  if (changes.doubts) renderDoubts();
  if (changes.stats || changes.claimedQuests || changes.profile || changes.bibliography) renderHeaderAndQuests();
  if (changes.stats || changes.profile) renderLeaderboard();
});

renderHeaderAndQuests();
renderSheetAndBib();
renderBossTab();
renderDoubts();
chrome.runtime.sendMessage({ type: "SYNC_GLOBAL_NOW" });
setTimeout(renderLeaderboard, 350);
connectRealtime();

// Auto-refresh leaderboard every 35 seconds while Side Panel is open
setInterval(() => {
  renderLeaderboard();
  connectRealtime();
}, 35000);
