// Klingelton für die Timer im Kochmodus, ohne Audiodatei.
let ctx = null

// Browser erlauben Ton erst nach einem Tipp, deshalb beim Starten des Timers aufrufen.
export function unlockAlarm() {
  const Audio = window.AudioContext ?? window.webkitAudioContext
  if (!Audio) return
  ctx ??= new Audio()
  ctx.resume().catch(() => {})
}

export function playAlarm() {
  navigator.vibrate?.([300, 150, 300, 150, 300])
  if (!ctx) return
  for (let i = 0; i < 6; i += 1) {
    const start = ctx.currentTime + i * 0.35 + (i >= 3 ? 0.5 : 0) // zweimal drei Töne
    const tone = ctx.createOscillator()
    const volume = ctx.createGain()
    tone.frequency.value = 880
    volume.gain.setValueAtTime(0.0001, start)
    volume.gain.exponentialRampToValueAtTime(0.4, start + 0.02)
    volume.gain.exponentialRampToValueAtTime(0.0001, start + 0.25)
    tone.connect(volume).connect(ctx.destination)
    tone.start(start)
    tone.stop(start + 0.27)
  }
}
