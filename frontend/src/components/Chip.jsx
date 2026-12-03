// Auswahlchip für den Fragebogen (Allergien, "mag ich", Geschmack ...)
// tone="blue": gewählt in Hellblau statt Bordeaux (z. B. "Das mag ich")
export default function Chip({ label, selected, onClick, tone }) {
  return (
    <button
      type="button"
      className={`chip${selected ? ' selected' : ''}${tone ? ` chip-${tone}` : ''}`}
      aria-pressed={selected}
      onClick={onClick}
    >
      {selected && (
        <svg className="chip-check" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor"
          strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          <path d="M4 12.5l5 5L20 6.5" />
        </svg>
      )}
      {label}
    </button>
  )
}
