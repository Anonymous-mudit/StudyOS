document.querySelectorAll(".tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab, .panel").forEach((el) => el.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
  });
});

const sheetList = document.getElementById("sheet-list");
const bibList = document.getElementById("bib-list");
const sheetTitleInput = document.getElementById("sheet-title");
const assignToggle = document.getElementById("assignment-toggle");
const styleSelect = document.getElementById("citation-style");

function escapeHtml(str = "") {
  return String(str).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[c]));
}

function formatCitation(entry, style, index) {
  let fallbackAuthor = "Web Source";
  try { fallbackAuthor = new URL(entry.url).hostname.replace(/^www\./, ""); } catch {}
  const author = entry.author || fallbackAuthor;
  const year = entry.date || "n.d.";
  const accessed = new Date(entry.accessedAt || Date.now()).toLocaleDateString("en-US", {
    year: "numeric", month: "short", day: "numeric"
  });

  if (style === "IEEE") {
    return `[${index + 1}] ${author}, "${entry.title}," ${year}. [Online]. Available: ${entry.url}. [Accessed: ${accessed}].`;
  }
  if (style === "MLA") {
    return `${author}. "${entry.title}." Web. Accessed ${accessed}. <${entry.url}>.`;
  }
  return `${author}. (${year}). ${entry.title}. Retrieved ${accessed}, from ${entry.url}`;
}

async function renderSheetAndBib() {
  const { cheatSheet = [], bibliography = [], assignmentMode = false, sheetTitle = "" } =
    await chrome.storage.local.get(["cheatSheet", "bibliography", "assignmentMode", "sheetTitle"]);

  assignToggle.checked = assignmentMode;
  if (document.activeElement !== sheetTitleInput) sheetTitleInput.value = sheetTitle;

  sheetList.innerHTML = cheatSheet.length
    ? ""
    : `<p class="hint">No items yet. Right-click text or images on any page to clip them here.</p>`;

  cheatSheet.forEach((item) => {
    const card = document.createElement("div");
    card.className = "card";
    let bodyHtml = "";
    if (item.type === "code") bodyHtml = `<pre><code>${escapeHtml(item.content)}</code></pre>`;
    else if (item.type === "image") bodyHtml = `<img src="${escapeHtml(item.content)}" alt="Diagram" />`;
    else bodyHtml = `<div style="white-space:pre-wrap;">${escapeHtml(item.content)}</div>`;

    card.innerHTML = `
      <button class="del-btn">✕</button>
      ${bodyHtml}
      <div class="card-meta"><span>${escapeHtml(item.sourceTitle || "Manual Note").slice(0, 38)}</span><span>${escapeHtml(item.type.toUpperCase())}</span></div>
    `;
    card.querySelector(".del-btn").addEventListener("click", async () => {
      const updated = cheatSheet.filter((c) => c.id !== item.id);
      await chrome.storage.local.set({ cheatSheet: updated });
    });
    sheetList.appendChild(card);
  });

  const style = styleSelect.value;
  bibList.innerHTML = bibliography.length
    ? ""
    : `<p class="hint">Turn on Assignment Mode and copy text from any site to build your reference list.</p>`;

  bibliography.forEach((entry, idx) => {
    const formatted = formatCitation(entry, style, idx);
    const card = document.createElement("div");
    card.className = "card";
    card.innerHTML = `
      <button class="del-btn">✕</button>
      <div style="padding-right:18px; line-height:1.4;">${escapeHtml(formatted)}</div>
      <div class="card-meta"><span>Snippet: "${escapeHtml((entry.snippet || "").slice(0, 45))}..."</span></div>
    `;
    card.querySelector(".del-btn").addEventListener("click", async () => {
      const updated = bibliography.filter((b) => b.id !== entry.id);
      await chrome.storage.local.set({ bibliography: updated });
    });
    bibList.appendChild(card);
  });
}

async function renderBossAndAchievements() {
  const { boss, xp = 0, unlocked = {} } = await chrome.storage.local.get(["boss", "xp", "unlocked"]);
  const level = Math.floor(xp / 100) + 1;
  document.getElementById("player-level").textContent = `Level ${level} Scholar`;
  document.getElementById("player-xp").textContent = `${xp} XP`;

  const spawnBox = document.getElementById("boss-spawn-box");
  const activeBox = document.getElementById("boss-active-box");

  if (boss && boss.active) {
    spawnBox.style.display = "none";
    activeBox.style.display = "block";
    document.getElementById("active-boss-name").textContent = `👾 ${boss.name}`;
    document.getElementById("active-boss-hp").textContent = `${boss.hp}/${boss.maxHp} HP`;
    document.getElementById("active-boss-bar").style.width = `${Math.round((boss.hp / boss.maxHp) * 100)}%`;
    document.getElementById("boss-log").textContent = boss.lastEvent || "";
  } else {
    spawnBox.style.display = "flex";
    activeBox.style.display = "none";
  }

  const achList = document.getElementById("ach-list");
  const entries = Object.values(unlocked);
  achList.innerHTML = entries.length
    ? entries.map((a) => `
        <div class="card">
          <strong>🏆 ${escapeHtml(a.title)}</strong>
          <div class="sub">${escapeHtml(a.desc)}</div>
        </div>
      `).join("")
    : `<p class="hint">Clip notes, log sources, or defeat a boss to unlock trophies!</p>`;
}

async function renderDoubts() {
  const { doubts = [] } = await chrome.storage.local.get("doubts");
  const list = document.getElementById("doubts-list");

  if (!doubts.length) {
    list.innerHTML = `<p class="hint">No doubts captured yet. Play a lecture video and press <b>Alt+D</b> whenever something is confusing.</p>`;
    return;
  }

  list.innerHTML = "";
  doubts.forEach((doubt) => {
    const card = document.createElement("div");
    card.className = "card";
    card.innerHTML = `
      <button class="del-btn" title="Delete doubt">✕</button>
      <div style="display:flex; align-items:center; gap:6px; margin-bottom:6px; padding-right:18px;">
        <button class="jump-btn" style="background:#0284c7; color:#fff; padding:3px 8px; font-size:11px;">▶ ${escapeHtml(doubt.timestamp)}</button>
        <strong style="font-size:12px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${escapeHtml(doubt.videoTitle)}</strong>
      </div>
      ${doubt.captions ? `<div style="font-size:11px; color:#cbd5e1; background:#0f172a; padding:6px 8px; border-radius:6px; margin-bottom:6px;">"${escapeHtml(doubt.captions)}"</div>` : ""}
      <textarea class="res-input" rows="2" placeholder="Jot down the answer once resolved...">${escapeHtml(doubt.resolution || "")}</textarea>
      <div class="btn-row" style="margin-top:6px; margin-bottom:0;">
        <button class="search-btn" style="flex:1;">Search Concept</button>
        <button class="promote-btn primary" style="flex:1.4; ${doubt.promoted ? "background:#22c55e;" : ""}">
          ${doubt.promoted ? "Promoted ✓" : "Promote to Cheat Sheet"}
        </button>
      </div>
    `;

    card.querySelector(".jump-btn").addEventListener("click", () => {
      chrome.runtime.sendMessage({ type: "JUMP_TO_DOUBT", payload: doubt });
    });

    card.querySelector(".res-input").addEventListener("change", async (e) => {
      const { doubts: current = [] } = await chrome.storage.local.get("doubts");
      const target = current.find((d) => d.id === doubt.id);
      if (target) {
        target.resolution = e.target.value;
        await chrome.storage.local.set({ doubts: current });
      }
    });

    card.querySelector(".search-btn").addEventListener("click", () => {
      const q = encodeURIComponent(`${doubt.videoTitle} ${doubt.captions || doubt.resolution}`.trim());
      chrome.tabs.create({ url: `https://www.google.com/search?q=${q}` });
    });

    card.querySelector(".promote-btn").addEventListener("click", () => {
      chrome.runtime.sendMessage({ type: "PROMOTE_DOUBT", doubtId: doubt.id });
    });

    card.querySelector(".del-btn").addEventListener("click", async () => {
      const updated = doubts.filter((d) => d.id !== doubt.id);
      await chrome.storage.local.set({ doubts: updated });
    });

    list.appendChild(card);
  });
}

// Event bindings
sheetTitleInput.addEventListener("input", () => chrome.storage.local.set({ sheetTitle: sheetTitleInput.value }));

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
  chrome.tabs.create({ url: chrome.runtime.getURL("print.html") });
});

assignToggle.addEventListener("change", () => chrome.storage.local.set({ assignmentMode: assignToggle.checked }));
styleSelect.addEventListener("change", renderSheetAndBib);

document.getElementById("copy-bib-btn").addEventListener("click", async () => {
  const { bibliography = [] } = await chrome.storage.local.get("bibliography");
  const style = styleSelect.value;
  const text = bibliography.map((e, i) => formatCitation(e, style, i)).join("\n\n");
  await navigator.clipboard.writeText(text);
  const btn = document.getElementById("copy-bib-btn");
  btn.textContent = "Copied!";
  setTimeout(() => (btn.textContent = "Copy All"), 1500);
});

document.getElementById("clear-bib-btn").addEventListener("click", () => {
  if (confirm("Clear all Bibliography references?")) chrome.storage.local.set({ bibliography: [] });
});

document.getElementById("spawn-boss-btn").addEventListener("click", () => {
  const name = document.getElementById("boss-name").value.trim() || "Exam Boss";
  const minutes = Number(document.getElementById("boss-mins").value);
  chrome.runtime.sendMessage({ type: "SPAWN_BOSS", payload: { name, minutes } });
});

document.getElementById("stop-boss-btn").addEventListener("click", () => {
  chrome.runtime.sendMessage({ type: "STOP_BOSS" });
});

document.getElementById("capture-now-btn").addEventListener("click", async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (tab?.id) chrome.tabs.sendMessage(tab.id, { type: "TRIGGER_DOUBT_CAPTURE" }).catch(() => {});
});

document.getElementById("clear-doubts-btn").addEventListener("click", () => {
  if (confirm("Clear all saved lecture doubts?")) chrome.storage.local.set({ doubts: [] });
});

chrome.storage.onChanged.addListener(() => {
  renderSheetAndBib();
  renderBossAndAchievements();
  renderDoubts();
});

renderSheetAndBib();
renderBossAndAchievements();
renderDoubts();
