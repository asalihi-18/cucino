// Zeitangaben in den Zubereitungsschritten finden (für die Timer im Kochmodus)

// "20 Minuten", "6 bis 8 Minuten", "35-40 Min."
const TIME = /(letzten\s+)?(?:(\d+)\s*(?:bis|-|–)\s*)?(\d+)\s*Min(?:uten?|\.)/gi

// "15 Minuten köcheln lassen"  -> [{ minutes: 15, max: null }]
// "6 bis 8 Minuten braten"     -> [{ minutes: 6, max: 8 }]   (klingelt nach der kürzeren Zeit, damit nichts anbrennt)
// "die letzten 5 Minuten mitgaren" beschreibt einen Zeitpunkt und keine Dauer, dafür gibt es keinen Timer.
// Steht dieselbe Dauer zweimal im Schritt, reicht ein Timer.
export function findTimers(text) {
  const found = []
  for (const [, last, from, to] of text.matchAll(TIME)) {
    if (last) continue
    const minutes = Number(from ?? to)
    if (minutes > 0 && !found.some((t) => t.minutes === minutes)) {
      found.push({ minutes, max: from ? Number(to) : null })
    }
  }
  return found
}

// 754 Sekunden -> "12:34"
export function formatClock(seconds) {
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`
}
