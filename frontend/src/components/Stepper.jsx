// Plus/Minus-Auswahl, z. B. für Haushaltsgröße und Vorratsmengen
export default function Stepper({ value, onChange, min = 0, step = 1, unit = '' }) {
  return (
    <div className="stepper">
      <button type="button" onClick={() => onChange(Math.max(min, value - step))}>−</button>
      <span>{value}{unit && ` ${unit}`}</span>
      <button type="button" onClick={() => onChange(value + step)}>+</button>
    </div>
  )
}
