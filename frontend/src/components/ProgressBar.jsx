// Fortschritt für den Fragebogen ("1 von 3") und die Einkaufsliste
export default function ProgressBar({ value, max }) {
  return (
    <div className="progress">
      <div style={{ width: `${max ? (value / max) * 100 : 0}%` }} />
    </div>
  )
}
