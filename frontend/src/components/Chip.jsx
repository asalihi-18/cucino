// Auswahlchip für den Fragebogen (Allergien, "mag ich", Geschmack ...)
export default function Chip({ label, selected, onClick }) {
  return (
    <button type="button" className={`chip${selected ? ' selected' : ''}`} onClick={onClick}>
      {selected ? '✓ ' : ''}{label}
    </button>
  )
}
