const DEFAULT_DISTRACTIONS = ["instagram.com", "x.com", "twitter.com", "reddit.com", "netflix.com", "twitch.tv"];

const ACHIEVEMENTS = {
  first_clip: { title: "Knowledge Hoarder", desc: "Saved your first item to the Cheat Sheet." },
  cheat_sheet_5: { title: "Exam Ready", desc: "Compiled 5+ items in your Cheat Sheet." },
  bib_3: { title: "Citation Ninja", desc: "Auto-logged 3+ sources in Bibliography." },
  boss_slayer: { title: "Boss Slayer", desc: "Defeated your first Study Boss!" },
  midnight_scholar: { title: "Midnight Scholar", desc: "Studied past midnight (12 AM – 4 AM)." },
  curious_mind: { title: "Curious Mind", desc: "Captured your first lecture doubt with Alt+D." },
  doubt_crusher: { title: "Doubt Crusher", desc: "Resolved and promoted a doubt to your Cheat Sheet." }
};

chrome.runtime.onInstalled.addListener(() => {
  chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true }).catch(console.error);
  chrome.contextMenus.removeAll(() => {
    chrome.contextMenus.create({ id: "clip-note", title: "StudyOS: Add Note to Cheat Sheet", contexts: ["selection"] });
    chrome.contextMenus.create({ id: "clip-code", title: "StudyOS: Add Code to Cheat Sheet", contexts: ["selection"] });
    chrome.contextMenus.create({ id: "clip-image", title: "StudyOS: Add Diagram to Cheat Sheet", contexts: ["image"] });
  });
});

async function playSound(sound) {
  try {
    const hasDoc = await chrome.offscreen.hasDocument();
    if (!hasDoc) {
      await chrome.offscreen.createDocument({
        url: "offscreen.html",
        reasons: ["AUDIO_PLAYBACK"],
        justification: "Play retro sound effects for StudyOS achievements and boss battles."
      });
    }
    chrome.runtime.sendMessage({ target: "offscreen", sound }).catch(() => {});
  } catch (err) {
    console.warn("Audio skipped:", err);
  }
}

async function unlockAchievement(id) {
  const def = ACHIEVEMENTS[id];
  if (!def) return;

  const { unlocked = {}, xp = 0 } = await chrome.storage.local.get(["unlocked", "xp"]);
  if (unlocked[id]) return;

  unlocked[id] = { ...def, unlockedAt: Date.now() };
  await chrome.storage.local.set({ unlocked, xp: xp + 50 });

  playSound("achievement");
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (tab?.id) {
    chrome.tabs.sendMessage(tab.id, { type: "SHOW_ACHIEVEMENT", payload: def }).catch(() => {});
  }
}

chrome.commands.onCommand.addListener(async (command) => {
  if (command !== "capture-doubt") return;
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (tab?.id) {
    chrome.tabs.sendMessage(tab.id, { type: "TRIGGER_DOUBT_CAPTURE" }).catch(() => {});
  }
});

chrome.alarms.onAlarm.addListener(async (alarm) => {
  if (alarm.name !== "boss-tick") return;

  const { boss, distractions = DEFAULT_DISTRACTIONS, xp = 0 } =
    await chrome.storage.local.get(["boss", "distractions", "xp"]);

  if (!boss || !boss.active) {
    chrome.alarms.clear("boss-tick");
    return;
  }

  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  const url = tab?.url || "";
  let host = "";
  try { host = new URL(url).hostname.replace(/^www\./, ""); } catch {}

  const isDistracted = distractions.some((d) => host === d || host.endsWith("." + d));
  const hour = new Date().getHours();
  if (hour >= 0 && hour < 4 && !isDistracted) unlockAchievement("midnight_scholar");

  if (isDistracted) {
    boss.hp = Math.min(boss.maxHp, boss.hp + 5);
    boss.lastEvent = `Distracted on ${host}! Boss healed +5 HP.`;
    playSound("heal");
  } else {
    boss.hp = Math.max(0, boss.hp - 5);
    boss.lastEvent = `Focused! Dealt 5 DMG to ${boss.name}.`;
  }

  if (boss.hp <= 0) {
    boss.active = false;
    boss.defeated = true;
    boss.lastEvent = `VICTORY! ${boss.name} defeated (+100 XP).`;
    chrome.alarms.clear("boss-tick");
    await chrome.storage.local.set({ boss, xp: xp + 100 });
    playSound("victory");
    unlockAchievement("boss_slayer");
  } else {
    await chrome.storage.local.set({ boss });
  }
});

async function saveCheatItem(item, tabId) {
  const { cheatSheet = [] } = await chrome.storage.local.get("cheatSheet");
  cheatSheet.unshift({ id: crypto.randomUUID(), createdAt: Date.now(), ...item });
  await chrome.storage.local.set({ cheatSheet });

  if (item.url) {
    await saveBibEntry({
      url: item.url,
      title: item.sourceTitle,
      author: "",
      date: "",
      snippet: item.type === "image" ? "[Clipped Diagram]" : item.content.slice(0, 90)
    });
  }

  if (cheatSheet.length >= 1) unlockAchievement("first_clip");
  if (cheatSheet.length >= 5) unlockAchievement("cheat_sheet_5");

  if (tabId) {
    chrome.tabs.sendMessage(tabId, { type: "SHOW_TOAST", text: "Saved to StudyOS Cheat Sheet!" }).catch(() => {});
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
  if (bibliography.length >= 3) unlockAchievement("bib_3");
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
    const maxHp = Math.max(10, minutes * 10);
    const boss = { name, hp: maxHp, maxHp, active: true, defeated: false, lastEvent: "Battle started!" };
    chrome.storage.local.set({ boss }).then(() => {
      chrome.alarms.create("boss-tick", { periodInMinutes: 0.5 });
      sendResponse({ ok: true });
    });
    return true;
  }

  if (msg.type === "STOP_BOSS") {
    chrome.alarms.clear("boss-tick");
    chrome.storage.local.set({ boss: null }).then(() => sendResponse({ ok: true }));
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
      await chrome.storage.local.set({ doubts });
      unlockAchievement("curious_mind");
      sendResponse({ ok: true });
    })();
    return true;
  }

  if (msg.type === "PROMOTE_DOUBT") {
    (async () => {
      const { doubts = [] } = await chrome.storage.local.get("doubts");
      const doubt = doubts.find((d) => d.id === msg.doubtId);
      if (!doubt) return sendResponse({ ok: false });

      const summaryParts = [`[Doubt @ ${doubt.timestamp}]`];
      if (doubt.captions) summaryParts.push(`Context: "${doubt.captions}"`);
      if (doubt.resolution?.trim()) summaryParts.push(`Answer: ${doubt.resolution.trim()}`);

      await saveCheatItem({
        type: "note",
        content: summaryParts.join("\n"),
        sourceTitle: `${doubt.videoTitle} (${doubt.timestamp})`,
        url: doubt.timestampUrl || doubt.url
      });

      doubt.promoted = true;
      await chrome.storage.local.set({ doubts });
      unlockAchievement("doubt_crusher");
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
