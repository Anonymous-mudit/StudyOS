function playTone(notes) {
  const ctx = new (window.AudioContext || window.webkitAudioContext)();
  let time = ctx.currentTime;

  notes.forEach(([freq, dur]) => {
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = "square";
    osc.frequency.setValueAtTime(freq, time);
    gain.gain.setValueAtTime(0.08, time);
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
  if (msg.sound === "achievement") playTone([[523, 0.1], [659, 0.1], [784, 0.12], [1046, 0.25]]);
  if (msg.sound === "victory") playTone([[440, 0.1], [554, 0.1], [659, 0.1], [880, 0.35]]);
  if (msg.sound === "heal") playTone([[300, 0.12], [220, 0.2]]);
});
