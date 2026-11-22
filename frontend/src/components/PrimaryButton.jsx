export default function PrimaryButton({ children, onClick, disabled, type = 'button' }) {
  return (
    <button type={type} className="btn" onClick={onClick} disabled={disabled}>
      <span>{children}</span>
      <span className="arrow">→</span>
    </button>
  )
}
