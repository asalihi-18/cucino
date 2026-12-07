import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api/backend.js'
import { formatAmount } from '../lib/units.js'
import './Shopping.css'

const CloseIcon = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" aria-hidden="true">
    <path d="M6 6l12 12M18 6L6 18" />
  </svg>
)
const CheckIcon = () => (
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M4 12.5l5 5L20 6.5" />
  </svg>
)
const ArrowIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M5 12h14M13 6l6 6-6 6" />
  </svg>
)

// Haken in der Anzeige setzen und den Zähler "x von y erledigt" neu berechnen
function withChecked(data, itemId, checked) {
  const sections = data.sections.map((s) => ({
    ...s,
    items: s.items.map((i) => (i.id === itemId ? { ...i, checked } : i)),
  }))
  return { ...data, sections, done: sections.flatMap((s) => s.items).filter((i) => i.checked).length }
}

// Einkaufsliste (Feature 4): nur die fehlenden Mengen der ausgewählten Gerichte, nach Supermarktabteilungen.
// Daten: GET /shopping, abhaken: PATCH /shopping/{id}, "Gekauftes in den Vorrat": POST /shopping/to-pantry,
// Gericht entfernen: DELETE /shopping/selection/{recipe_id}
export default function Shopping() {
  const [data, setData] = useState(null) // { selected, total, done, sections: [{ name, items }] }
  const [loadError, setLoadError] = useState('')
  const [actionError, setActionError] = useState('')
  const [moved, setMoved] = useState(null) // Anzahl der in den Vorrat gelegten Artikel (für den Hinweis)
  const [busy, setBusy] = useState(false)

  function load() {
    setLoadError('')
    return api('/shopping')
      .then(setData)
      .catch(() => setLoadError('Die Einkaufsliste konnte nicht geladen werden. Bitte prüfe deine Verbindung.'))
  }
  useEffect(() => { load() }, [])

  async function toggle(item) {
    const next = !item.checked
    setActionError('')
    setMoved(null)
    setData((d) => withChecked(d, item.id, next)) // sofort anzeigen, bei Fehler zurücknehmen
    try {
      await api(`/shopping/${item.id}`, { method: 'PATCH', body: JSON.stringify({ checked: next }) })
    } catch {
      setData((d) => withChecked(d, item.id, !next))
      setActionError('Der Haken konnte nicht gespeichert werden. Bitte versuche es noch einmal.')
    }
  }

  async function removeRecipe(recipeId) {
    setActionError('')
    setMoved(null)
    try {
      await api(`/shopping/selection/${recipeId}`, { method: 'DELETE' })
      await load() // Die Liste rechnet sich ohne dieses Gericht neu
    } catch {
      setActionError('Das Gericht konnte nicht entfernt werden. Bitte versuche es noch einmal.')
    }
  }

  async function toPantry() {
    setBusy(true)
    setActionError('')
    try {
      const res = await api('/shopping/to-pantry', { method: 'POST' })
      await load()
      setMoved(res.moved)
    } catch {
      setActionError('Die Artikel konnten nicht in den Vorrat gelegt werden. Bitte versuche es noch einmal.')
    } finally {
      setBusy(false)
    }
  }

  if (loadError) {
    return (
      <div className="sh-page">
        <h1 className="sh-title">Dein <em>Einkauf</em></h1>
        <div className="sh-message">
          <p>{loadError}</p>
          <button type="button" className="sh-link" onClick={load}>Nochmal versuchen</button>
        </div>
      </div>
    )
  }
  if (!data) return <div className="sh-page"><p className="sh-loading">Einkaufsliste wird geladen …</p></div>

  const hasList = data.total > 0
  const percent = hasList ? (data.done / data.total) * 100 : 0

  return (
    <div className={`sh-page${hasList ? ' has-cta' : ''}`}>
      <h1 className="sh-title">Dein <em>Einkauf</em></h1>
      <p className="sh-sub">Nur, was für deine Gerichte fehlt</p>

      {data.selected.length > 0 && (
        <div className="sh-chips" aria-label="Ausgewählte Gerichte">
          {data.selected.map((r) => (
            <button key={r.recipe_id} type="button" className="sh-chip" aria-label={`${r.title} aus der Auswahl entfernen`}
              onClick={() => removeRecipe(r.recipe_id)}>
              <span>{r.title}</span>
              <CloseIcon />
            </button>
          ))}
        </div>
      )}

      {actionError && <p className="sh-error" role="alert">{actionError}</p>}
      {moved !== null && moved > 0 && (
        <p className="sh-note" role="status">
          {moved === 1 ? '1 Artikel wurde in deinen Vorrat gelegt.' : `${moved} Artikel wurden in deinen Vorrat gelegt.`}
        </p>
      )}

      {data.selected.length === 0 && (
        <div className="sh-empty">
          <p>Du hast noch keine Gerichte ausgewählt. Wähle auf der Rezepte-Seite ein oder mehrere Gerichte, dann steht hier, was dir fehlt.</p>
          <Link to="/" className="sh-link">Zu den Rezepten</Link>
        </div>
      )}

      {data.selected.length > 0 && !hasList && (
        <div className="sh-empty">
          <p>{moved ? 'Alles erledigt: Für deine Gerichte ist jetzt alles zu Hause.' : 'Für deine Gerichte ist alles zu Hause. Du musst nichts einkaufen.'}</p>
          <Link to="/" className="sh-link">Zu den Rezepten</Link>
        </div>
      )}

      {hasList && (
        <>
          <p className="sh-progress-label">{data.done} von {data.total} erledigt</p>
          <div className="sh-progress" role="progressbar" aria-valuemin={0} aria-valuemax={data.total} aria-valuenow={data.done}>
            <div style={{ width: `${percent}%` }} />
          </div>

          {data.sections.map((section) => (
            <section key={section.name}>
              <h2 className="sh-section-title">{section.name}</h2>
              <ul className="sh-list">
                {section.items.map((item) => (
                  <li key={item.id} className={`sh-row${item.checked ? ' done' : ''}`}>
                    <button type="button" role="checkbox" aria-checked={item.checked} className="sh-row-btn" onClick={() => toggle(item)}>
                      <span className="sh-box" aria-hidden="true">{item.checked && <CheckIcon />}</span>
                      <span className="sh-row-text">
                        <span className="sh-name">{item.name}</span>
                        <span className="sh-for">für {item.recipes.join(', ')}</span>
                      </span>
                      <span className="sh-amount">{formatAmount(item.amount_missing, item.unit, { long: true })}</span>
                    </button>
                  </li>
                ))}
              </ul>
            </section>
          ))}

          <div className="sh-cta-wrap">
            <button type="button" className="sh-cta" onClick={toPantry} disabled={busy || data.done === 0}>
              <span>{busy ? 'Wird in den Vorrat gelegt …' : 'Gekauftes in den Vorrat legen'}</span>
              <span className="sh-cta-circle"><ArrowIcon /></span>
            </button>
          </div>
        </>
      )}
    </div>
  )
}
