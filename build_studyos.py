import json
import struct
import zipfile
import zlib
from pathlib import Path

ROOT = Path("study-os")
ENV_PATH = Path(".env")
ENV_EXAMPLE_PATH = Path(".env.example")
GITIGNORE_PATH = Path(".gitignore")

DEFAULT_PROJECT_URL = "https://xozmtpyhwinfylvyzrus.supabase.co"

ICON_SIZES = [16, 32, 48, 128]
SOURCE_CANDIDATES = [
    "Gemini_Generated_Image_tqdtxetqdtxetqdt.jpg",
    "logo.jpg",
    "logo.png",
    "icon.png",
]

GITIGNORE_ENTRIES = [
    ".env",
    "study-os/realtime_config.js",
    "study-os.zip",
    "__pycache__/",
    "*.pyc",
    ".DS_Store",
    "Thumbs.db",
]

ENV_EXAMPLE_CONTENT = """SUPABASE_URL=https://YOUR_PROJECT_ID.supabase.co
SUPABASE_KEY=sb_publishable_YOUR_KEY_HERE
"""


def _write_png(path: Path, width: int, height: int, rgb_bytes: bytes) -> None:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack("!I", len(data))
            + tag
            + data
            + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw.extend(rgb_bytes[y * stride : (y + 1) * stride])

    ihdr = struct.pack("!IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )
    path.write_bytes(png)


def _point_in_poly(x: float, y: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def _render_fallback_icons(icons_dir: Path) -> None:
    amber_poly = [
        (0.20, 0.35), (0.50, 0.175), (0.80, 0.35), (0.80, 0.415),
        (0.73, 0.455), (0.64, 0.405), (0.69, 0.375), (0.50, 0.265),
        (0.28, 0.395), (0.59, 0.575), (0.50, 0.625), (0.20, 0.455),
    ]
    white_poly = [(1.0 - x, 1.0 - y) for (x, y) in amber_poly]

    bg = (17, 19, 23)
    amber = (245, 166, 35)
    white = (244, 245, 247)
    samples = 4

    for size in ICON_SIZES:
        buf = bytearray(size * size * 3)
        idx = 0
        for py in range(size):
            for px in range(size):
                r = g = b = 0
                for sy in range(samples):
                    ny = (py + (sy + 0.5) / samples) / size
                    for sx in range(samples):
                        nx = (px + (sx + 0.5) / samples) / size
                        if _point_in_poly(nx, ny, amber_poly):
                            c = amber
                        elif _point_in_poly(nx, ny, white_poly):
                            c = white
                        else:
                            c = bg
                        r += c[0]
                        g += c[1]
                        b += c[2]
                total = samples * samples
                buf[idx] = r // total
                buf[idx + 1] = g // total
                buf[idx + 2] = b // total
                idx += 3
        _write_png(icons_dir / f"icon{size}.png", size, size, bytes(buf))


def generate_icons(icons_dir: Path) -> str:
    icons_dir.mkdir(exist_ok=True)
    src = next((Path(name) for name in SOURCE_CANDIDATES if Path(name).exists()), None)

    if src:
        try:
            from PIL import Image

            with Image.open(src) as img:
                img = img.convert("RGBA")
                side = min(img.size)
                left = (img.width - side) // 2
                top = (img.height - side) // 2
                img = img.crop((left, top, left + side, top + side))
                resample = getattr(Image, "Resampling", Image).LANCZOS
                for size in ICON_SIZES:
                    img.resize((size, size), resample).save(icons_dir / f"icon{size}.png", "PNG")
            return f"resized from {src.name}"
        except ImportError:
            pass

    _render_fallback_icons(icons_dir)
    return "rendered vector PNGs (pure-Python fallback)"


def ensure_git_safety() -> None:
    existing_lines = (
        GITIGNORE_PATH.read_text(encoding="utf-8").splitlines()
        if GITIGNORE_PATH.exists()
        else []
    )
    existing_set = {line.strip() for line in existing_lines}
    missing = [entry for entry in GITIGNORE_ENTRIES if entry not in existing_set]
    if missing:
        prefix = "\n" if existing_lines and existing_lines[-1].strip() else ""
        addition = "# StudyOS secrets & generated local files\n" + "\n".join(missing) + "\n"
        GITIGNORE_PATH.write_text(
            "\n".join(existing_lines) + prefix + addition,
            encoding="utf-8",
        )

    if not ENV_EXAMPLE_PATH.exists():
        ENV_EXAMPLE_PATH.write_text(ENV_EXAMPLE_CONTENT, encoding="utf-8")

    if not ENV_PATH.exists():
        ENV_PATH.write_text(
            f"SUPABASE_URL={DEFAULT_PROJECT_URL}\n"
            f"SUPABASE_KEY=PASTE_YOUR_PUBLISHABLE_KEY_HERE\n",
            encoding="utf-8",
        )
        raise SystemExit(
            "Created .gitignore, .env.example, and .env.\n"
            "Next step: Open .env, paste your Supabase Publishable key (sb_publishable_... or anon eyJ...), "
            "save it, and run 'python build_studyos.py' again."
        )


def load_env() -> tuple[str, str]:
    env = {}
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")

    url = env.get("SUPABASE_URL", "").rstrip("/")
    key = env.get("SUPABASE_KEY", "")

    if not url or not key or "YOUR_PROJECT_ID" in url or "PASTE_YOUR" in key or "YOUR_KEY_HERE" in key:
        raise SystemExit("Error: Fill in valid SUPABASE_URL and SUPABASE_KEY inside .env first.")

    if key.startswith("sb_secret_") or "service_role" in key:
        raise SystemExit(
            "Security block: Do NOT use a secret/service_role key in a Chrome extension.\n"
            "Use your Supabase Publishable key (sb_publishable_...) or legacy anon key instead."
        )

    return url, key


FILES = {
    "manifest.json": r"""{
  "manifest_version": 3,
  "name": "StudyOS — Tactical Student Workspace",
  "version": "4.2.1",
  "description": "Exam Cheat-Sheet Compiler, Auto-Bibliography, Hardcore Focus Bosses, Time-Gated Quests, Live Leaderboard, and Doubt Collector.",
  "icons": {
    "16": "icons/icon16.png",
    "32": "icons/icon32.png",
    "48": "icons/icon48.png",
    "128": "icons/icon128.png"
  },
  "permissions": [
    "sidePanel",
    "storage",
    "unlimitedStorage",
    "contextMenus",
    "tabs",
    "alarms",
    "offscreen"
  ],
  "host_permissions": [
    "https://*.supabase.co/*",
    "wss://*.supabase.co/*"
  ],
  "commands": {
    "capture-doubt": {
      "suggested_key": {
        "default": "Alt+D",
        "mac": "Alt+D"
      },
      "description": "Capture current video timestamp and captions as a Lecture Doubt"
    }
  },
  "action": {
    "default_title": "Open StudyOS",
    "default_icon": {
      "16": "icons/icon16.png",
      "32": "icons/icon32.png",
      "48": "icons/icon48.png",
      "128": "icons/icon128.png"
    }
  },
  "side_panel": {
    "default_path": "sidepanel.html"
  },
  "background": {
    "service_worker": "background.js"
  },
  "content_scripts": [
    {
      "matches": ["https://*/*", "http://*/*"],
      "js": ["content.js"],
      "run_at": "document_idle"
    }
  ]
}
""",

    "background.js": r"""importScripts("realtime_config.js");

const DEFAULT_DISTRACTIONS = [
  "instagram.com", "x.com", "twitter.com", "reddit.com", "netflix.com", "twitch.tv", "facebook.com"
];

const DEFAULT_STATS = {
  xp: 0,
  focusSeconds: 0,
  currentStreakSeconds: 0,
  maxStreakSeconds: 0,
  nightFocusSeconds: 0,
  bossesDefeated25Plus: 0,
  flawlessBosses: 0,
  clipsTotal: 0,
  doubtsCaptured: 0,
  doubtsPromoted: 0,
  pdfExports: 0
};

const QUESTS = [
  {
    id: "iron_focus_30",
    title: "Iron Focus",
    tier: "ENDURANCE",
    desc: "Stay focused for 30 consecutive minutes with zero distraction hits.",
    xp: 180,
    target: 30,
    progress: (s) => Math.floor((s.maxStreakSeconds || 0) / 60)
  },
  {
    id: "deep_work_120",
    title: "Deep Work Grind",
    tier: "ENDURANCE",
    desc: "Accumulate 120 total focused minutes inside Boss sessions.",
    xp: 350,
    target: 120,
    progress: (s) => Math.floor((s.focusSeconds || 0) / 60)
  },
  {
    id: "flawless_clear",
    title: "Flawless Execution",
    tier: "HARD",
    desc: "Defeat a 25+ minute Boss without letting it heal once.",
    xp: 220,
    target: 1,
    progress: (s) => s.flawlessBosses || 0
  },
  {
    id: "midnight_grind",
    title: "Midnight Oil",
    tier: "ENDURANCE",
    desc: "Log 45 focused minutes between 11:00 PM and 4:00 AM.",
    xp: 260,
    target: 45,
    progress: (s) => Math.floor((s.nightFocusSeconds || 0) / 60)
  },
  {
    id: "boss_hunter_5",
    title: "Boss Hunter",
    tier: "MASTERY",
    desc: "Defeat 5 Study Bosses (minimum 25 min duration each).",
    xp: 450,
    target: 5,
    progress: (s) => s.bossesDefeated25Plus || 0
  },
  {
    id: "research_archivist",
    title: "Research Archivist",
    tier: "WORK",
    desc: "Clip 15 items to Cheat Sheet and log 8 unique bibliography sources.",
    xp: 200,
    target: 23,
    progress: (s, ctx) => Math.min(15, s.clipsTotal || 0) + Math.min(8, ctx.bibCount || 0)
  },
  {
    id: "doubt_resolver",
    title: "Active Learner",
    tier: "WORK",
    desc: "Capture 10 lecture doubts and promote 5 resolved answers to Cheat Sheet.",
    xp: 240,
    target: 15,
    progress: (s) => Math.min(10, s.doubtsCaptured || 0) + Math.min(5, s.doubtsPromoted || 0)
  },
  {
    id: "exam_packager",
    title: "Exam Ready",
    tier: "WORK",
    desc: "Export 3 compiled PDF Cheat Sheets (at least 5 items per sheet).",
    xp: 160,
    target: 3,
    progress: (s) => s.pdfExports || 0
  }
];

async function ensureProfile() {
  const { profile } = await chrome.storage.local.get("profile");
  if (profile && profile.id) return profile;

  const suffix = Math.floor(1000 + Math.random() * 9000);
  const created = {
    id: crypto.randomUUID(),
    handle: profile?.handle || `Scholar_${suffix}`,
    course: profile?.course || "",
    semester: profile?.semester || "",
    institution: profile?.institution || "",
    goal: profile?.goal || "",
    avatarType: profile?.avatarType || "preset",
    avatarPreset: profile?.avatarPreset || "amber",
    avatarData: profile?.avatarData || ""
  };
  await chrome.storage.local.set({ profile: created });
  return created;
}

chrome.runtime.onInstalled.addListener(async () => {
  chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true }).catch(console.error);
  chrome.contextMenus.removeAll(() => {
    chrome.contextMenus.create({ id: "clip-note", title: "StudyOS: Clip Note", contexts: ["selection"] });
    chrome.contextMenus.create({ id: "clip-code", title: "StudyOS: Clip Code Block", contexts: ["selection"] });
    chrome.contextMenus.create({ id: "clip-image", title: "StudyOS: Clip Diagram", contexts: ["image"] });
  });

  const existing = await chrome.storage.local.get("stats");
  if (!existing.stats) await chrome.storage.local.set({ stats: DEFAULT_STATS });
  await ensureProfile();
});

async function getStats() {
  const { stats } = await chrome.storage.local.get("stats");
  return { ...DEFAULT_STATS, ...(stats || {}) };
}

async function playSound(sound) {
  try {
    const hasDoc = await chrome.offscreen.hasDocument();
    if (!hasDoc) {
      await chrome.offscreen.createDocument({
        url: "offscreen.html",
        reasons: ["AUDIO_PLAYBACK"],
        justification: "Play crisp audio feedback for StudyOS quests and focus bosses."
      });
    }
    chrome.runtime.sendMessage({ target: "offscreen", sound }).catch(() => {});
  } catch {}
}

async function notifyActiveTab(type, payload) {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (tab?.id) {
    chrome.tabs.sendMessage(tab.id, { type, payload }).catch(() => {});
  }
}

async function checkQuestReadiness(stats) {
  const { claimedQuests = {}, notifiedQuests = {}, bibliography = [] } =
    await chrome.storage.local.get(["claimedQuests", "notifiedQuests", "bibliography"]);

  let changed = false;
  for (const q of QUESTS) {
    if (claimedQuests[q.id] || notifiedQuests[q.id]) continue;
    const prog = q.progress(stats, { bibCount: bibliography.length });
    if (prog >= q.target) {
      notifiedQuests[q.id] = true;
      changed = true;
      playSound("achievement");
      notifyActiveTab("SHOW_QUEST_READY", { title: q.title, xp: q.xp });
    }
  }
  if (changed) await chrome.storage.local.set({ notifiedQuests });
}

async function pushGlobalScore(stats) {
  const cfg = self.STUDYOS_DB || {};
  if (!cfg.url || !cfg.key || cfg.url.includes("YOUR_PROJECT_ID")) return;

  const profile = await ensureProfile();
  const headers = {
    apikey: cfg.key,
    "Content-Type": "application/json",
    Prefer: "resolution=merge-duplicates"
  };
  if (cfg.key.startsWith("eyJ")) headers.Authorization = `Bearer ${cfg.key}`;

  try {
    await fetch(`${cfg.url}/rest/v1/studyos_leaderboard?on_conflict=user_id`, {
      method: "POST",
      headers,
      body: JSON.stringify({
        user_id: profile.id,
        handle: profile.handle || "Scholar",
        course: profile.course || "",
        avatar_preset: profile.avatarPreset || "amber",
        xp: stats.xp || 0,
        focus_minutes: Math.floor((stats.focusSeconds || 0) / 60),
        bosses_defeated: stats.bossesDefeated25Plus || 0,
        updated_at: new Date().toISOString()
      })
    });
  } catch (err) {
    console.warn("Realtime score push failed:", err);
  }
}

chrome.commands.onCommand.addListener(async (command) => {
  if (command !== "capture-doubt") return;
  notifyActiveTab("TRIGGER_DOUBT_CAPTURE", {});
});

chrome.alarms.onAlarm.addListener(async (alarm) => {
  if (alarm.name !== "boss-tick") return;

  const { boss, distractions = DEFAULT_DISTRACTIONS } =
    await chrome.storage.local.get(["boss", "distractions"]);

  if (!boss || !boss.active) {
    chrome.alarms.clear("boss-tick");
    return;
  }

  const stats = await getStats();
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  let host = "";
  try { host = new URL(tab?.url || "").hostname.replace(/^www\./, ""); } catch {}

  const isDistracted = distractions.some((d) => host === d || host.endsWith("." + d));
  const hour = new Date().getHours();

  if (isDistracted) {
    boss.hp = Math.min(boss.maxHp, boss.hp + 5);
    boss.distractionsHit = (boss.distractionsHit || 0) + 1;
    boss.status = "distracted";
    boss.lastEvent = `BREACH on ${host} — Boss healed +5 HP (Streak reset)`;
    stats.currentStreakSeconds = 0;
    playSound("heal");
  } else {
    boss.hp = Math.max(0, boss.hp - 5);
    boss.status = "focused";
    boss.lastEvent = `Focused — Dealt 5 DMG (${Math.floor((stats.currentStreakSeconds + 30) / 60)}m streak)`;
    stats.focusSeconds += 30;
    stats.currentStreakSeconds += 30;
    if (stats.currentStreakSeconds > stats.maxStreakSeconds) {
      stats.maxStreakSeconds = stats.currentStreakSeconds;
    }
    if (hour >= 23 || hour < 4) {
      stats.nightFocusSeconds += 30;
    }
  }

  if (boss.hp <= 0) {
    boss.active = false;
    boss.defeated = true;
    chrome.alarms.clear("boss-tick");

    const baseXp = Math.round(boss.minutes * 2.5);
    const sloppy = (boss.distractionsHit || 0) > 3;
    const earnedXp = sloppy ? Math.round(baseXp * 0.5) : baseXp;

    stats.xp += earnedXp;
    if (boss.minutes >= 25) {
      stats.bossesDefeated25Plus += 1;
      if ((boss.distractionsHit || 0) === 0) {
        stats.flawlessBosses += 1;
      }
    }

    boss.lastEvent = sloppy
      ? `CLEARED (Sloppy: ${boss.distractionsHit} hits) — +${earnedXp} XP`
      : `DEFEATED (${boss.distractionsHit === 0 ? "FLAWLESS" : "CLEAN"}) — +${earnedXp} XP`;

    await chrome.storage.local.set({ boss, stats });
    playSound("victory");
    notifyActiveTab("SHOW_TOAST", { text: `${boss.name} defeated (+${earnedXp} XP)` });
    await checkQuestReadiness(stats);
    pushGlobalScore(stats);
  } else {
    await chrome.storage.local.set({ boss, stats });
    await checkQuestReadiness(stats);
  }
});

async function saveCheatItem(item, tabId) {
  const { cheatSheet = [] } = await chrome.storage.local.get("cheatSheet");
  cheatSheet.unshift({ id: crypto.randomUUID(), createdAt: Date.now(), ...item });

  const stats = await getStats();
  stats.clipsTotal += 1;
  await chrome.storage.local.set({ cheatSheet, stats });

  if (item.url) {
    await saveBibEntry({
      url: item.url,
      title: item.sourceTitle,
      author: "",
      date: "",
      snippet: item.type === "image" ? "[Clipped Diagram]" : item.content.slice(0, 90)
    });
  }

  await checkQuestReadiness(stats);
  if (tabId) {
    chrome.tabs.sendMessage(tabId, { type: "SHOW_TOAST", payload: { text: "Clipped to Cheat Sheet" } }).catch(() => {});
  }
}

async function saveBibEntry(entry) {
  if (!entry.url || entry.url.startsWith("chrome://")) return;
  const { bibliography = [] } = await chrome.storage.local.get("bibliography");
  const existingIdx = bibliography.findIndex((b) => b.url === entry.url);

  if (existingIdx !== -1) {
    bibliography[existingIdx] = {
      ...bibliography[existingIdx],
      snippet: entry.snippet || bibliography[existingIdx].snippet,
      accessedAt: new Date().toISOString()
    };
  } else {
    bibliography.unshift({ id: crypto.randomUUID(), accessedAt: new Date().toISOString(), ...entry });
  }
  await chrome.storage.local.set({ bibliography });
  const stats = await getStats();
  await checkQuestReadiness(stats);
}

chrome.contextMenus.onClicked.addListener((info, tab) => {
  const sourceTitle = tab?.title || "Untitled Page";
  const url = tab?.url || info.pageUrl || "";
  if (info.menuItemId === "clip-note" && info.selectionText) {
    saveCheatItem({ type: "note", content: info.selectionText.trim(), sourceTitle, url }, tab?.id);
  } else if (info.menuItemId === "clip-code" && info.selectionText) {
    saveCheatItem({ type: "code", content: info.selectionText, sourceTitle, url }, tab?.id);
  } else if (info.menuItemId === "clip-image" && info.srcUrl) {
    saveCheatItem({ type: "image", content: info.srcUrl, sourceTitle, url }, tab?.id);
  }
});

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.type === "LOG_BIB_ENTRY") {
    saveBibEntry(msg.payload).then(() => sendResponse({ ok: true }));
    return true;
  }

  if (msg.type === "SPAWN_BOSS") {
    const { name, minutes } = msg.payload;
    const dur = Math.max(15, Number(minutes) || 25);
    const maxHp = dur * 10;
    const boss = {
      name,
      minutes: dur,
      hp: maxHp,
      maxHp,
      active: true,
      defeated: false,
      distractionsHit: 0,
      status: "focused",
      lastEvent: `Engagement started (${dur}m / ${maxHp} HP). Stay focused.`
    };
    chrome.storage.local.set({ boss }).then(() => {
      chrome.alarms.create("boss-tick", { periodInMinutes: 0.5 });
      sendResponse({ ok: true });
    });
    return true;
  }

  if (msg.type === "STOP_BOSS") {
    chrome.alarms.clear("boss-tick");
    getStats().then(async (stats) => {
      stats.currentStreakSeconds = 0;
      await chrome.storage.local.set({ boss: null, stats });
      sendResponse({ ok: true });
    });
    return true;
  }

  if (msg.type === "CLAIM_QUEST") {
    (async () => {
      const quest = QUESTS.find((q) => q.id === msg.questId);
      if (!quest) return sendResponse({ ok: false });

      const stats = await getStats();
      const { claimedQuests = {}, bibliography = [] } =
        await chrome.storage.local.get(["claimedQuests", "bibliography"]);

      if (claimedQuests[quest.id]) return sendResponse({ ok: false });
      const prog = quest.progress(stats, { bibCount: bibliography.length });
      if (prog < quest.target) return sendResponse({ ok: false });

      claimedQuests[quest.id] = Date.now();
      stats.xp += quest.xp;
      await chrome.storage.local.set({ claimedQuests, stats });
      playSound("victory");
      pushGlobalScore(stats);
      sendResponse({ ok: true, xp: quest.xp });
    })();
    return true;
  }

  if (msg.type === "LOG_PDF_EXPORT") {
    (async () => {
      const { cheatSheet = [] } = await chrome.storage.local.get("cheatSheet");
      if (cheatSheet.length >= 5) {
        const stats = await getStats();
        stats.pdfExports += 1;
        await chrome.storage.local.set({ stats });
        await checkQuestReadiness(stats);
      }
      sendResponse({ ok: true });
    })();
    return true;
  }

  if (msg.type === "SYNC_GLOBAL_NOW") {
    getStats().then((stats) => pushGlobalScore(stats).then(() => sendResponse({ ok: true })));
    return true;
  }

  if (msg.type === "SAVE_DOUBT") {
    (async () => {
      const { doubts = [] } = await chrome.storage.local.get("doubts");
      doubts.unshift({
        id: crypto.randomUUID(),
        createdAt: Date.now(),
        resolution: "",
        promoted: false,
        ...msg.payload
      });
      const stats = await getStats();
      stats.doubtsCaptured += 1;
      await chrome.storage.local.set({ doubts, stats });
      await checkQuestReadiness(stats);
      sendResponse({ ok: true });
    })();
    return true;
  }

  if (msg.type === "PROMOTE_DOUBT") {
    (async () => {
      const { doubts = [] } = await chrome.storage.local.get("doubts");
      const doubt = doubts.find((d) => d.id === msg.doubtId);
      if (!doubt) return sendResponse({ ok: false });

      const parts = [`[Lecture @ ${doubt.timestamp}]`];
      if (doubt.captions) parts.push(`Context: "${doubt.captions}"`);
      if (doubt.resolution?.trim()) parts.push(`Resolution: ${doubt.resolution.trim()}`);

      await saveCheatItem({
        type: "note",
        content: parts.join("\n"),
        sourceTitle: `${doubt.videoTitle} (${doubt.timestamp})`,
        url: doubt.timestampUrl || doubt.url
      });

      if (!doubt.promoted) {
        doubt.promoted = true;
        const stats = await getStats();
        stats.doubtsPromoted += 1;
        await chrome.storage.local.set({ doubts, stats });
        await checkQuestReadiness(stats);
      }
      sendResponse({ ok: true });
    })();
    return true;
  }

  if (msg.type === "JUMP_TO_DOUBT") {
    (async () => {
      const { url, timestampUrl, seconds } = msg.payload;
      const baseUrl = url.split("#")[0];
      const tabs = await chrome.tabs.query({});
      const match = tabs.find((t) => t.url && t.url.split("&t=")[0].split("#")[0] === baseUrl.split("&t=")[0]);

      if (match?.id) {
        await chrome.tabs.update(match.id, { active: true });
        chrome.tabs.sendMessage(match.id, { type: "SEEK_VIDEO", seconds }).catch(() => {});
      } else {
        chrome.tabs.create({ url: timestampUrl || url });
      }
      sendResponse({ ok: true });
    })();
    return true;
  }
});
""",

    "content.js": r"""function escapeHtml(str = "") {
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
""",

    "sidepanel.html": r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>StudyOS</title>
  <link rel="stylesheet" href="sidepanel.css" />
</head>
<body>
  <!-- BRAND STRIP WITH OFFICIAL LOGO -->
  <div class="brand-strip">
    <div class="brand-left">
      <img src="icons/icon32.png" alt="StudyOS" class="brand-logo" />
      <span class="brand-name">STUDYOS</span>
      <span class="version-tag">v4.2.1</span>
    </div>
    <button id="open-profile-btn" class="edit-pill" title="Edit Student Profile">
      <svg viewBox="0 0 24 24"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
      <span>Profile</span>
    </button>
  </div>

  <!-- PERSISTENT STUDENT PROFILE HEADER -->
  <header class="profile-bar">
    <div class="profile-top">
      <button id="avatar-trigger" class="identity-btn" title="Edit name, student info & avatar">
        <div id="hdr-avatar" class="avatar-slot"></div>
        <div class="id-text">
          <div class="handle-row">
            <span id="hdr-handle" class="handle">Scholar</span>
            <span id="hdr-tier" class="tier-pill">INITIATE</span>
          </div>
          <div id="hdr-academic" class="academic-line">Tap Profile to add course &amp; college</div>
          <div id="hdr-meta" class="mono-sub">0m focused · 0 bosses</div>
        </div>
      </button>
      <div class="xp-readout">
        <div id="hdr-xp" class="xp-val">0 XP</div>
        <div id="hdr-next" class="mono-sub">Next: 300</div>
      </div>
    </div>
    <div id="hdr-goal" class="goal-banner" style="display:none;"></div>
    <div class="xp-track"><div id="hdr-xp-fill" class="xp-fill"></div></div>
  </header>

  <!-- 5-TAB NAVIGATION -->
  <nav class="nav-rail">
    <button class="nav-btn active" data-tab="notes">
      <svg viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/></svg>
      <span>Notes</span>
    </button>
    <button class="nav-btn" data-tab="doubts">
      <svg viewBox="0 0 24 24"><polygon points="23 7 16 12 23 17 23 7"/><rect x="1" y="5" width="15" height="14" rx="2"/></svg>
      <span>Doubts</span>
    </button>
    <button class="nav-btn" data-tab="boss">
      <svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="12" x2="15" y2="14"/></svg>
      <span>Boss</span>
    </button>
    <button class="nav-btn" data-tab="quests">
      <svg viewBox="0 0 24 24"><path d="M12 2l3 7h7l-5.5 4.2L18.5 21 12 16.8 5.5 21l2-7.8L2 9h7z"/></svg>
      <span>Quests</span>
      <span id="quest-dot" class="dot-badge" style="display:none;"></span>
    </button>
    <button class="nav-btn" data-tab="ranks">
      <svg viewBox="0 0 24 24"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>
      <span>Ranks</span>
    </button>
  </nav>

  <main class="workspace">
    <!-- TAB 1: NOTES (CHEAT SHEET + BIBLIOGRAPHY) -->
    <section id="tab-notes" class="panel active">
      <div class="segmented">
        <button class="seg-btn active" data-sub="sheet">Cheat Sheet</button>
        <button class="seg-btn" data-sub="bib">Bibliography</button>
      </div>

      <div id="sub-sheet" class="subpanel active">
        <div class="stack">
          <input id="sheet-title" type="text" placeholder="Sheet title (e.g., OS Unit 4 Revision)" />
          <div class="row">
            <button id="export-pdf-btn" class="btn primary">Export 2-Col PDF</button>
            <button id="clear-sheet-btn" class="btn ghost-danger">Clear</button>
          </div>
          <div class="composer">
            <textarea id="manual-note" rows="2" placeholder="Add formula, definition, or syntax..."></textarea>
            <button id="add-note-btn" class="btn subtle">Add Note</button>
          </div>
        </div>
        <p class="caption">Right-click text, code, or diagrams on any tab → <b>StudyOS</b>.</p>
        <div id="sheet-list" class="list"></div>
      </div>

      <div id="sub-bib" class="subpanel">
        <div class="card row-between" style="margin-bottom:10px;">
          <div>
            <div class="card-title">Assignment Mode</div>
            <div class="muted">Auto-capture metadata on Ctrl+C</div>
          </div>
          <label class="switch">
            <input type="checkbox" id="assignment-toggle" />
            <span class="slider"></span>
          </label>
        </div>
        <div class="row" style="margin-bottom:10px;">
          <select id="citation-style">
            <option value="APA">APA 7th</option>
            <option value="IEEE">IEEE</option>
            <option value="MLA">MLA 9th</option>
          </select>
          <button id="copy-bib-btn" class="btn primary">Copy All</button>
          <button id="clear-bib-btn" class="btn ghost-danger">Clear</button>
        </div>
        <div id="bib-list" class="list"></div>
      </div>
    </section>

    <!-- TAB 2: LECTURE DOUBTS -->
    <section id="tab-doubts" class="panel">
      <div class="row" style="margin-bottom:8px;">
        <button id="capture-now-btn" class="btn primary">Capture Current Video</button>
        <button id="clear-doubts-btn" class="btn ghost-danger">Clear</button>
      </div>
      <p class="caption">Press <b>Alt+D</b> (or <b>Alt+Shift+D</b>) during lectures to grab timestamp + 30s captions.</p>
      <div id="doubts-list" class="list"></div>
    </section>

    <!-- TAB 3: HARDCORE BOSS FIGHT -->
    <section id="tab-boss" class="panel">
      <div class="stat-grid">
        <div class="stat-box">
          <div class="stat-label">CURRENT STREAK</div>
          <div id="boss-streak" class="stat-num">0m</div>
        </div>
        <div class="stat-box">
          <div class="stat-label">BEST STREAK</div>
          <div id="boss-best" class="stat-num">0m</div>
        </div>
      </div>

      <div id="boss-spawn-box" class="card stack">
        <div class="card-title">Initiate Focus Encounter</div>
        <div class="muted">XP scales with session length. Retreating grants 0 XP; >3 distractions cuts XP in half.</div>
        <input id="boss-name" type="text" placeholder="Target chapter or task..." />
        <select id="boss-mins">
          <option value="25" selected>25 min · 250 HP · +63 XP (Counts for Quests)</option>
          <option value="45">45 min · 450 HP · +113 XP (Counts for Quests)</option>
          <option value="60">60 min · 600 HP · +150 XP (Counts for Quests)</option>
          <option value="15">15 min · 150 HP · +38 XP (Warmup only)</option>
        </select>
        <button id="spawn-boss-btn" class="btn primary">Engage Boss</button>
      </div>

      <div id="boss-active-box" class="card boss-card" style="display:none;">
        <div class="row-between" style="margin-bottom:8px;">
          <div class="card-title" id="active-boss-name">Boss</div>
          <span class="mono-accent" id="active-boss-hp">250 / 250 HP</span>
        </div>
        <div class="hp-track"><div id="active-boss-bar" class="hp-fill"></div></div>
        <div class="row-between" style="margin:8px 0 10px;">
          <span id="boss-hits" class="mono-sub">Distractions: 0</span>
          <span id="boss-quality" class="tag-emerald">FLAWLESS</span>
        </div>
        <div id="boss-log" class="log-box"></div>
        <button id="stop-boss-btn" class="btn ghost-danger" style="width:100%; margin-top:10px;">Abandon Encounter (0 XP)</button>
      </div>

      <div class="card stack" style="margin-top:10px;">
        <div class="card-title">Distraction Domains</div>
        <div class="muted">Visiting these heals the Boss and resets your streak.</div>
        <div class="row">
          <input id="distract-input" type="text" placeholder="e.g., youtube.com" />
          <button id="add-distract-btn" class="btn subtle">Add</button>
        </div>
        <div id="distract-tags" class="tag-wrap"></div>
      </div>
    </section>

    <!-- TAB 4: HARD TIME-GATED QUESTS -->
    <section id="tab-quests" class="panel">
      <div class="section-head">
        <div>
          <div class="card-title">Active Contracts</div>
          <div class="muted">Sustained work only. Complete objectives to claim XP.</div>
        </div>
        <span id="quests-done-count" class="mono-accent">0/8</span>
      </div>
      <div id="quests-list" class="list"></div>
    </section>

    <!-- TAB 5: LIVE LEADERBOARD (REAL USERS ONLY) -->
    <section id="tab-ranks" class="panel">
      <div class="card row-between" style="margin-bottom:10px;">
        <div class="row" style="gap:8px;">
          <span id="rt-dot" style="width:8px; height:8px; border-radius:50%; background:#F5A623; display:inline-block; flex-shrink:0;"></span>
          <div>
            <div class="card-title" id="rt-status-text">Live Leaderboard</div>
            <div class="mono-sub" id="rt-user-count">Auto-refreshes every 35s</div>
          </div>
        </div>
      </div>
      <div id="leaderboard-list" class="lb-table"></div>
    </section>
  </main>

  <!-- STUDENT PROFILE & AVATAR MODAL -->
  <div id="profile-modal" class="modal-backdrop" style="display:none;">
    <div class="modal-card">
      <div class="row-between" style="margin-bottom:12px;">
        <div class="card-title" style="font-size:14px;">Student Profile</div>
        <button id="close-profile-btn" class="del-x" style="position:static; font-size:16px;">×</button>
      </div>

      <div class="avatar-editor">
        <div id="modal-avatar-preview" class="avatar-preview"></div>
        <div class="stack" style="flex:1;">
          <div class="row">
            <label for="avatar-file-input" class="btn subtle" style="cursor:pointer; text-align:center; flex:1;">Upload Photo</label>
            <button id="clear-avatar-btn" class="btn ghost-danger" type="button">Reset</button>
          </div>
          <input id="avatar-file-input" type="file" accept="image/*" style="display:none;" />
          <div class="preset-row" id="avatar-presets">
            <button type="button" class="preset-swatch" data-preset="amber" style="--sw:#F5A623;" title="Amber"></button>
            <button type="button" class="preset-swatch" data-preset="emerald" style="--sw:#34D399;" title="Emerald"></button>
            <button type="button" class="preset-swatch" data-preset="cobalt" style="--sw:#60A5FA;" title="Cobalt"></button>
            <button type="button" class="preset-swatch" data-preset="crimson" style="--sw:#F43F5E;" title="Crimson"></button>
            <button type="button" class="preset-swatch" data-preset="violet" style="--sw:#A78BFA;" title="Violet"></button>
            <button type="button" class="preset-swatch" data-preset="slate" style="--sw:#E2E8F0;" title="Monochrome"></button>
          </div>
        </div>
      </div>

      <div class="stack" style="margin-top:12px;">
        <label class="field">
          <span>Full Name / Callsign</span>
          <input id="prof-name" type="text" maxlength="24" placeholder="e.g., Alex Verma" />
        </label>
        <div class="field-grid">
          <label class="field">
            <span>Course / Major</span>
            <input id="prof-course" type="text" maxlength="20" placeholder="e.g., BCA, CS" />
          </label>
          <label class="field">
            <span>Semester / Year</span>
            <input id="prof-semester" type="text" maxlength="16" placeholder="e.g., Sem 5" />
          </label>
        </div>
        <label class="field">
          <span>College / School</span>
          <input id="prof-college" type="text" maxlength="40" placeholder="e.g., State University" />
        </label>
        <label class="field">
          <span>Current Goal / Bio</span>
          <input id="prof-goal" type="text" maxlength="64" placeholder="e.g., Acing OS & AI Finals" />
        </label>
      </div>

      <div class="row" style="margin-top:14px;">
        <button id="cancel-profile-btn" class="btn subtle" type="button">Cancel</button>
        <button id="save-profile-btn" class="btn primary" type="button">Save Profile</button>
      </div>
    </div>
  </div>

  <script src="realtime_config.js"></script>
  <script src="sidepanel.js"></script>
</body>
</html>
""",

    "sidepanel.css": r"""* { box-sizing: border-box; }
:root {
  --bg: #0A0B0D;
  --surface: #121418;
  --surface-2: #181B21;
  --border: #232730;
  --text: #F2F4F7;
  --muted: #8A9099;
  --amber: #F5A623;
  --amber-dim: rgba(245, 166, 35, 0.14);
  --emerald: #34D399;
  --emerald-dim: rgba(52, 211, 153, 0.14);
  --crimson: #F43F5E;
  --crimson-dim: rgba(244, 63, 94, 0.14);
  --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}

body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, sans-serif;
  font-size: 12.5px;
  line-height: 1.4;
}

/* BRAND STRIP */
.brand-strip {
  display: flex; justify-content: space-between; align-items: center;
  padding: 8px 14px; background: #0D0E11; border-bottom: 1px solid var(--border);
}
.brand-left { display: flex; align-items: center; gap: 7px; }
.brand-logo { width: 18px; height: 18px; border-radius: 4px; display: block; }
.brand-name { font-family: var(--mono); font-weight: 700; font-size: 11.5px; letter-spacing: 1.1px; color: var(--text); }
.version-tag { font-family: var(--mono); font-size: 9.5px; color: var(--muted); }
.edit-pill {
  display: inline-flex; align-items: center; gap: 5px;
  background: var(--surface-2); color: var(--text); border: 1px solid var(--border);
  border-radius: 5px; padding: 4px 8px; font-size: 11px; font-weight: 600; cursor: pointer;
}
.edit-pill:hover { border-color: var(--amber); color: var(--amber); }
.edit-pill svg { width: 11px; height: 11px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }

/* PROFILE HEADER */
.profile-bar {
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  padding: 11px 14px 10px;
}
.profile-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 8px; }
.identity-btn {
  display: flex; align-items: center; gap: 10px; min-width: 0; flex: 1;
  background: transparent; border: none; padding: 0; color: inherit; text-align: left; cursor: pointer;
}
.identity-btn:hover .avatar-slot { border-color: var(--amber); }
.id-text { min-width: 0; flex: 1; }
.handle-row { display: flex; align-items: center; gap: 6px; }
.handle { font-weight: 700; font-size: 13.5px; letter-spacing: -0.1px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.academic-line { font-size: 11px; color: #C5CBD4; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; margin-top: 1px; }
.goal-banner {
  font-size: 11px; color: #CBD5E1; background: var(--bg); border: 1px solid var(--border);
  border-left: 2px solid var(--amber); border-radius: 4px; padding: 5px 8px; margin-bottom: 8px;
}

/* AVATARS */
.avatar-slot {
  width: 38px; height: 38px; border-radius: 8px; border: 1px solid var(--border);
  overflow: hidden; flex-shrink: 0; display: flex; align-items: center; justify-content: center;
  background: var(--surface-2); transition: border-color 0.15s;
}
.avatar-slot.sm { width: 28px; height: 28px; border-radius: 6px; }
.avatar-preview {
  width: 60px; height: 60px; border-radius: 10px; border: 1px solid var(--border);
  overflow: hidden; flex-shrink: 0; display: flex; align-items: center; justify-content: center;
  background: var(--bg);
}
.avatar-img { width: 100%; height: 100%; object-fit: cover; display: block; }
.avatar-monogram {
  width: 100%; height: 100%; display: flex; align-items: center; justify-content: center;
  font-family: var(--mono); font-weight: 700; letter-spacing: 0.5px;
}

.tier-pill {
  font-family: var(--mono); font-size: 9px; font-weight: 700; letter-spacing: 0.6px;
  padding: 2px 5px; border-radius: 4px; background: var(--amber-dim); color: var(--amber);
  border: 1px solid rgba(245, 166, 35, 0.28); flex-shrink: 0;
}
.xp-readout { text-align: right; flex-shrink: 0; }
.xp-val { font-family: var(--mono); font-weight: 700; font-size: 13.5px; color: var(--amber); }
.mono-sub { font-family: var(--mono); font-size: 10px; color: var(--muted); }
.mono-accent { font-family: var(--mono); font-size: 11px; font-weight: 700; color: var(--amber); }
.xp-track { height: 4px; background: #1E222A; border-radius: 2px; overflow: hidden; }
.xp-fill { height: 100%; width: 0%; background: var(--amber); transition: width 0.35s ease; }

/* NAV RAIL */
.nav-rail {
  display: grid; grid-template-columns: repeat(5, 1fr);
  background: var(--surface); border-bottom: 1px solid var(--border);
  padding: 0 4px;
}
.nav-btn {
  position: relative; background: transparent; border: none; color: var(--muted);
  padding: 9px 2px 8px; cursor: pointer; display: flex; flex-direction: column;
  align-items: center; gap: 4px; font-size: 10px; font-weight: 600;
  border-bottom: 2px solid transparent; transition: color 0.15s;
}
.nav-btn svg {
  width: 15px; height: 15px; fill: none; stroke: currentColor;
  stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round;
}
.nav-btn:hover { color: var(--text); }
.nav-btn.active { color: var(--amber); border-bottom-color: var(--amber); }
.dot-badge {
  position: absolute; top: 6px; right: 16px; width: 6px; height: 6px;
  border-radius: 50%; background: var(--emerald);
}

/* WORKSPACE */
.workspace { padding: 12px 14px 20px; }
.panel, .subpanel { display: none; }
.panel.active, .subpanel.active { display: block; }

.segmented {
  display: grid; grid-template-columns: 1fr 1fr; gap: 4px;
  background: var(--surface); border: 1px solid var(--border);
  padding: 3px; border-radius: 7px; margin-bottom: 12px;
}
.seg-btn {
  background: transparent; border: none; color: var(--muted);
  padding: 6px; border-radius: 5px; cursor: pointer; font-size: 11.5px; font-weight: 600;
}
.seg-btn.active { background: var(--surface-2); color: var(--text); box-shadow: inset 0 0 0 1px var(--border); }

/* CONTROLS */
.stack { display: flex; flex-direction: column; gap: 8px; }
.row { display: flex; gap: 6px; align-items: center; }
.row-between { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.section-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }

input, textarea, select {
  width: 100%; background: var(--bg); color: var(--text);
  border: 1px solid var(--border); border-radius: 6px;
  padding: 8px 10px; font-size: 12px; font-family: inherit; outline: none;
}
input:focus, textarea:focus, select:focus { border-color: var(--amber); }
.composer { display: flex; flex-direction: column; gap: 6px; }

.btn {
  border-radius: 6px; border: 1px solid transparent; padding: 7.5px 11px;
  font-size: 11.5px; font-weight: 600; cursor: pointer; white-space: nowrap;
  transition: opacity 0.15s, border-color 0.15s;
}
.btn:hover { opacity: 0.9; }
.btn.primary { background: var(--amber); color: #0A0B0D; flex: 1; }
.btn.subtle { background: var(--surface-2); color: var(--text); border-color: var(--border); }
.btn.ghost-danger { background: var(--crimson-dim); color: #FDA4AF; border-color: rgba(244, 63, 94, 0.25); }
.btn.claim { background: var(--emerald); color: #06281E; font-weight: 700; width: 100%; margin-top: 8px; }

.caption { font-size: 11px; color: var(--muted); margin: 8px 0 10px; }
.muted { font-size: 11px; color: var(--muted); }
.card-title { font-weight: 600; font-size: 12.5px; color: var(--text); }

/* CARDS & LISTS */
.list { display: flex; flex-direction: column; gap: 8px; }
.card {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 8px; padding: 11px; position: relative;
}
.card pre {
  background: var(--bg); border: 1px solid var(--border); padding: 8px;
  border-radius: 5px; overflow-x: auto; font-family: var(--mono); font-size: 11px;
  color: #E2E8F0; margin: 4px 0;
}
.card img { max-width: 100%; border-radius: 5px; margin-top: 4px; background: #fff; }
.card-foot {
  display: flex; justify-content: space-between; margin-top: 7px;
  font-family: var(--mono); font-size: 10px; color: var(--muted);
}
.del-x {
  position: absolute; top: 8px; right: 8px; background: transparent;
  border: none; color: var(--muted); cursor: pointer; font-size: 12px; padding: 2px 5px;
}
.del-x:hover { color: var(--crimson); }

/* BOSS & STATS */
.stat-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 10px; }
.stat-box {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 8px; padding: 9px 11px;
}
.stat-label { font-family: var(--mono); font-size: 9.5px; color: var(--muted); letter-spacing: 0.6px; }
.stat-num { font-family: var(--mono); font-size: 17px; font-weight: 700; color: var(--text); margin-top: 2px; }
.boss-card { border-color: rgba(245, 166, 35, 0.4); }
.hp-track { height: 7px; background: var(--bg); border: 1px solid var(--border); border-radius: 3px; overflow: hidden; }
.hp-fill { height: 100%; width: 100%; background: var(--crimson); transition: width 0.35s ease; }
.log-box {
  font-family: var(--mono); font-size: 11px; color: #CBD5E1;
  background: var(--bg); border: 1px solid var(--border);
  border-radius: 5px; padding: 7px 9px;
}
.tag-emerald { font-family: var(--mono); font-size: 10px; font-weight: 700; color: var(--emerald); }
.tag-crimson { font-family: var(--mono); font-size: 10px; font-weight: 700; color: var(--crimson); }
.tag-wrap { display: flex; flex-wrap: wrap; gap: 5px; }
.domain-chip {
  display: inline-flex; align-items: center; gap: 5px;
  font-family: var(--mono); font-size: 10.5px; background: var(--bg);
  border: 1px solid var(--border); padding: 3px 7px; border-radius: 4px;
}
.domain-chip button { background: none; border: none; color: var(--muted); cursor: pointer; padding: 0; font-size: 11px; }
.domain-chip button:hover { color: var(--crimson); }

/* QUEST CARDS */
.quest-card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 11px; }
.quest-card.ready { border-color: var(--emerald); }
.quest-card.claimed { opacity: 0.58; }
.q-tier {
  font-family: var(--mono); font-size: 9px; font-weight: 700; letter-spacing: 0.7px;
  padding: 2px 5px; border-radius: 3px; background: var(--surface-2); color: var(--muted);
  border: 1px solid var(--border);
}
.q-track { height: 5px; background: var(--bg); border-radius: 3px; overflow: hidden; margin-top: 8px; }
.q-fill { height: 100%; background: var(--amber); transition: width 0.3s; }
.quest-card.ready .q-fill, .quest-card.claimed .q-fill { background: var(--emerald); }

/* LEADERBOARD */
.lb-table { display: flex; flex-direction: column; gap: 6px; }
.lb-row {
  display: grid; grid-template-columns: 26px 28px 1fr auto; align-items: center; gap: 8px;
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 7px; padding: 8px 10px;
}
.lb-row.rank-1 { border-left: 3px solid #F5A623; }
.lb-row.rank-2 { border-left: 3px solid #CBD5E1; }
.lb-row.rank-3 { border-left: 3px solid #CD7F32; }
.lb-row.is-me { background: #171510; border-color: rgba(245, 166, 35, 0.45); }
.lb-pos { font-family: var(--mono); font-weight: 700; font-size: 11.5px; color: var(--muted); }
.lb-row.rank-1 .lb-pos { color: #F5A623; }
.lb-name { font-weight: 600; font-size: 12px; display: flex; align-items: center; gap: 5px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.you-tag {
  font-family: var(--mono); font-size: 8.5px; padding: 1px 4px; border-radius: 3px;
  background: var(--amber); color: #0A0B0D; font-weight: 700; flex-shrink: 0;
}
.lb-xp { font-family: var(--mono); font-weight: 700; font-size: 12px; color: var(--text); text-align: right; }

/* PROFILE MODAL */
.modal-backdrop {
  position: fixed; inset: 0; z-index: 999; background: rgba(5, 6, 8, 0.82);
  backdrop-filter: blur(4px); display: flex; align-items: center; justify-content: center;
  padding: 12px;
}
.modal-card {
  width: 100%; max-height: 92vh; overflow-y: auto;
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 10px; padding: 14px; box-shadow: 0 20px 50px rgba(0, 0, 0, 0.7);
}
.avatar-editor { display: flex; gap: 12px; align-items: center; }
.preset-row { display: flex; gap: 6px; }
.preset-swatch {
  width: 22px; height: 22px; border-radius: 5px; border: 2px solid transparent;
  background: var(--sw); cursor: pointer; padding: 0;
}
.preset-swatch.active { border-color: #FFFFFF; transform: scale(1.08); }
.field { display: flex; flex-direction: column; gap: 4px; }
.field span { font-size: 10.5px; font-weight: 600; color: var(--muted); }
.field-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }

/* TOGGLE SWITCH */
.switch { position: relative; width: 38px; height: 20px; flex-shrink: 0; }
.switch input { opacity: 0; width: 0; height: 0; }
.slider { position: absolute; inset: 0; background: #2A2F3A; border-radius: 99px; cursor: pointer; transition: 0.2s; }
.slider:before {
  content: ""; position: absolute; height: 14px; width: 14px; left: 3px; bottom: 3px;
  background: #F2F4F7; border-radius: 50%; transition: 0.2s;
}
.switch input:checked + .slider { background: var(--emerald); }
.switch input:checked + .slider:before { transform: translateX(18px); }
""",

    "sidepanel.js": r"""const DEFAULT_DISTRACTIONS = [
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
""",

    "print.html": r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>StudyOS — Cheat Sheet</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; color: #111; margin: 24px; }
    header { display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid #111; padding-bottom: 8px; margin-bottom: 16px; }
    h1 { margin: 0; font-size: 19px; letter-spacing: -0.2px; }
    .columns { column-count: 2; column-gap: 20px; }
    .item {
      break-inside: avoid; border: 1px solid #d1d5db; border-radius: 5px;
      padding: 10px; margin-bottom: 12px; font-size: 11.5px; line-height: 1.45;
      white-space: pre-wrap;
    }
    .item pre {
      background: #f3f4f6; padding: 8px; border-radius: 4px; font-size: 10.5px;
      font-family: ui-monospace, Menlo, monospace; white-space: pre-wrap; word-break: break-word; margin: 4px 0;
    }
    .item img { max-width: 100%; height: auto; display: block; margin: 4px 0; }
    .src { font-size: 9px; color: #6b7280; margin-top: 6px; font-family: ui-monospace, Menlo, monospace; }
    @media print {
      body { margin: 10mm; }
      .no-print { display: none; }
    }
  </style>
</head>
<body>
  <header>
    <h1 id="title">Exam Cheat Sheet</h1>
    <button class="no-print" id="print-btn" style="padding:6px 12px; cursor:pointer;">Print / Save PDF</button>
  </header>
  <div id="content" class="columns"></div>
  <script src="print.js"></script>
</body>
</html>
""",

    "print.js": r"""(async function () {
  const { cheatSheet = [], sheetTitle = "Exam Cheat Sheet" } =
    await chrome.storage.local.get(["cheatSheet", "sheetTitle"]);

  document.getElementById("title").textContent = sheetTitle || "Exam Cheat Sheet";
  const container = document.getElementById("content");

  cheatSheet.forEach((item) => {
    const div = document.createElement("div");
    div.className = "item";

    if (item.type === "code") {
      const pre = document.createElement("pre");
      pre.textContent = item.content;
      div.appendChild(pre);
    } else if (item.type === "image") {
      const img = document.createElement("img");
      img.src = item.content;
      div.appendChild(img);
    } else {
      const p = document.createElement("div");
      p.textContent = item.content;
      div.appendChild(p);
    }

    if (item.sourceTitle) {
      const src = document.createElement("div");
      src.className = "src";
      src.textContent = `Source: ${item.sourceTitle}`;
      div.appendChild(src);
    }
    container.appendChild(div);
  });

  document.getElementById("print-btn").addEventListener("click", () => window.print());
  setTimeout(() => window.print(), 400);
})();
""",

    "offscreen.html": r"""<!DOCTYPE html>
<html>
<head><meta charset="UTF-8" /></head>
<body><script src="offscreen.js"></script></body>
</html>
""",

    "offscreen.js": r"""function playTone(notes, wave = "triangle") {
  const ctx = new (window.AudioContext || window.webkitAudioContext)();
  let time = ctx.currentTime;

  notes.forEach(([freq, dur]) => {
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = wave;
    osc.frequency.setValueAtTime(freq, time);
    gain.gain.setValueAtTime(0.07, time);
    gain.gain.exponentialRampToValueAtTime(0.001, time + dur);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(time);
    osc.stop(time + dur);
    time += dur;
  });
}

chrome.runtime.onMessage.addListener((msg) => {
  if (msg.target !== "offscreen") return;
  if (msg.sound === "achievement") playTone([[587, 0.09], [880, 0.16]], "triangle");
  if (msg.sound === "victory") playTone([[440, 0.08], [659, 0.08], [880, 0.24]], "triangle");
  if (msg.sound === "heal") playTone([[240, 0.12], [180, 0.18]], "sawtooth");
});
"""
}


def build() -> None:
    ensure_git_safety()
    supabase_url, supabase_key = load_env()

    ROOT.mkdir(exist_ok=True)
    icons_dir = ROOT / "icons"
    icon_mode = generate_icons(icons_dir)

    for filename, content in FILES.items():
        (ROOT / filename).write_text(content.strip() + "\n", encoding="utf-8")

    config_js = (
        "self.STUDYOS_DB = {\n"
        f"  url: {json.dumps(supabase_url)},\n"
        f"  key: {json.dumps(supabase_key)}\n"
        "};\n"
    )
    (ROOT / "realtime_config.js").write_text(config_js, encoding="utf-8")

    zip_path = Path("study-os.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(ROOT.rglob("*")):
            if f.is_file():
                zf.write(f, arcname=f.as_posix())

    print(f"Built {ROOT}/ v4.2.1 ({len(FILES) + 1} files + 4 icons [{icon_mode}]) and {zip_path}")
    print("Git-ignored (safe from GitHub): .env, study-os/realtime_config.js, study-os.zip")


if __name__ == "__main__":
    build()