// Einheiten der Lebensmittel (fest pro Zutat, siehe database/01_schema.sql: g, ml, stk)

const LABEL = { g: 'g', ml: 'ml', stk: 'Stk.' }
const LABEL_LONG = { ...LABEL, stk: 'Stück' }

// "250 g", "1.500 ml", "3 Stk." (long: "3 Stück", z. B. im Rezeptdetail)
export function formatAmount(amount, unit, { long = false } = {}) {
  const label = (long ? LABEL_LONG : LABEL)[unit] ?? unit
  return `${Number(amount).toLocaleString('de-DE', { maximumFractionDigits: 1 })} ${label}`
}

// Startmenge beim Tippen auf "Hinzufügen"
export function defaultAmount(unit) {
  if (unit === 'stk') return 1
  if (unit === 'ml') return 200
  return 100
}

// Schrittweite für Plus/Minus: kleine Mengen fein (Gewürze), große Mengen grob (Kartoffeln)
function step(unit, amount, up) {
  if (unit === 'stk') return 1
  const a = up ? amount : amount - 0.001 // beim Verringern zählt die Stufe darunter (500 -> 450, 600 -> 500)
  if (a < 100) return 10
  if (a < 500) return 50
  if (a < 2000) return 100
  return 250
}

export function increase(amount, unit) {
  return amount + step(unit, amount, true)
}

// Ergebnis 0 heißt: aus dem Vorrat entfernen
export function decrease(amount, unit) {
  return Math.max(0, amount - step(unit, amount, false))
}
