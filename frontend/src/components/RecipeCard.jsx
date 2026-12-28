import { Link } from 'react-router-dom'
import './RecipeCard.css'

const Check = () => (
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M4 12.5l5 5L20 6.5" />
  </svg>
)
const Clock = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <circle cx="12" cy="12" r="8.5" /><path d="M12 7.5V12l3 2" />
  </svg>
)
const Plus = () => (
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" aria-hidden="true">
    <path d="M12 5v14M5 12h14" />
  </svg>
)

// "Rettet Spinat und Tomaten" / "Rettet Brokkoli, Spinat und 2 weitere"
function rescueText(names) {
  if (names.length <= 2) return `Rettet ${names.join(' und ')}`
  return `Rettet ${names.slice(0, 2).join(', ')} und ${names.length - 2} weitere`
}

// Punkte wie im Design: gefüllt = ausreichend, blau = teilweise, leer = fehlt
function SupplyDots({ sufficient, partial, missing }) {
  const dots = [
    ...Array(sufficient).fill('ok'),
    ...Array(partial).fill('partial'),
    ...Array(missing).fill('missing'),
  ]
  return (
    <div className="rc-dots" aria-hidden="true">
      {dots.map((d, i) => <span key={i} className={`rc-dot rc-dot-${d}`} />)}
    </div>
  )
}

// Rezeptkarte für die Startseite (Feature 5): Foto, Name, Kochzeit, Schwierigkeit, Portionen,
// Hinweis "Sofort kochbar" / "2 Zutaten fehlen", "4 von 6 Zutaten ausreichend" und Button "Auswählen".
// Verbraucht das Rezept im Vorrat markierte Zutaten ("Bald verbrauchen"), steht das unter den Infos (r.rescues),
// ebenso "Günstig" und "Ausgewogen", wenn das Rezept zu einem persönlichen Ziel passt (r.goal_labels).
// tags (optional): zusätzliche Markierungen unter den Infos, z. B. "Gefällt mir" in der Bibliothek
export default function RecipeCard({ recipe: r, onToggleSelect, tags = null }) {
  const missingText = r.missing_count === 1 ? '1 Zutat fehlt' : `${r.missing_count} Zutaten fehlen`
  return (
    <article className={`rc-card${r.selected ? ' selected' : ''}`}>
      <Link to={`/recipes/${r.id}`} className="rc-top">
        <div className="rc-photo">
          {r.photo_url ? <img className="rc-photo-img" src={r.photo_url} alt="" loading="lazy" /> : <span className="rc-photo-empty">Foto</span>}
          {r.cookable ? (
            <span className="rc-status rc-status-ok"><Check /> Sofort kochbar</span>
          ) : (
            <span className="rc-status rc-status-missing">{missingText}</span>
          )}
        </div>
        <div className="rc-info">
          <h2 className="rc-name">{r.title}</h2>
          <p className="rc-meta">
            {r.cook_minutes} min · {r.difficulty} · {r.servings} {r.servings === 1 ? 'Portion' : 'Portionen'}
          </p>
          {(r.rescues?.length > 0 || r.goal_labels?.length > 0) && (
            <div className="rc-tags">
              {r.rescues?.length > 0 && <span className="rc-tag rc-tag-rescue"><Clock /> {rescueText(r.rescues)}</span>}
              {r.goal_labels?.map((label) => <span key={label} className="rc-tag">{label}</span>)}
            </div>
          )}
          {tags}
        </div>
      </Link>

      <div className="rc-bottom">
        <div className="rc-supply">
          <SupplyDots sufficient={r.sufficient} partial={r.partial} missing={r.missing} />
          <p><strong>{r.sufficient} von {r.total}</strong> Zutaten ausreichend</p>
        </div>
        <button
          type="button"
          className="rc-select"
          aria-pressed={r.selected}
          aria-label={`${r.title} ${r.selected ? 'abwählen' : 'auswählen'}`}
          onClick={() => onToggleSelect(r)}
        >
          {r.selected ? <><Check /> Ausgewählt</> : <><Plus /> Auswählen</>}
        </button>
      </div>
    </article>
  )
}
