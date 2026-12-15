function playTone(notes, wave = "triangle") {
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
