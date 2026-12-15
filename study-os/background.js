importScripts("realtime_config.js");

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
