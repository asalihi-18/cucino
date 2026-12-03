// Plus/Minus-Auswahl, z. B. für Haushaltsgröße und Vorratsmengen
export default function Stepper({ value, onChange, min = 0, max = Infinity, step = 1, unit = '', label = 'Menge' }) {
  return (
    <div className="stepper">
      <button type="button" aria-label={`${label} verringern`} disabled={value <= min}
        onClick={() => onChange(Math.max(min, value - step))}>−</button>
      <span aria-live="polite">{value}{unit && ` ${unit}`}</span>
      <button type="button" aria-label={`${label} erhöhen`} disabled={value >= max}
        onClick={() => onChange(Math.min(max, value + step))}>+</button>
    </div>
  )
}
