(async function () {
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
