import { useEffect, useState } from 'react'
import { api } from '../api/backend.js'
import { formatAmount } from '../lib/units.js'

const amount = (value, unit) => (value > 0 ? formatAmount(value, unit, { long: true }) : 'aufgebraucht')

// "Dein Vorrat" auf der Bewertungsseite: zeigt, was das Gericht verbraucht hat, und zieht es auf Knopfdruck ab.
// Ohne Tipp auf den Button bleibt der Vorrat unverändert.
// Daten: GET /pantry/cooked/{id} (Vorschau), POST /pantry/cooked/{id} (abziehen)
// children: weitere Buttons unter der Liste (Link "Zum Vorrat")
export default function PantryUpdate({ recipeId, children }) {
  const [changes, setChanges] = useState(null)
  const [done, setDone] = useState(null) // Antwort des Backends nach dem Abziehen, nötig für "Rückgängig"
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    api(`/pantry/cooked/${recipeId}`)
      .then((r) => setChanges(r.changes))
      .catch(() => setError('Dein Vorrat konnte nicht geladen werden.'))
  }, [recipeId])

  async function run(action, message) {
    setBusy(true)
    setError('')
    try {
      await action()
    } catch {
      setError(message)
    }
    setBusy(false)
  }

  const subtract = () => run(async () => {
    const result = await api(`/pantry/cooked/${recipeId}`, { method: 'POST' })
    setChanges(result.changes)
    setDone(result)
  }, 'Der Vorrat konnte nicht angepasst werden. Bitte versuche es noch einmal.')

  // Alte Mengen wieder eintragen, dazu Markierung "Bald verbrauchen" und Auswahl, falls sie dadurch weg waren
  const undo = () => run(async () => {
    const put = (path, body) => api(path, { method: 'PUT', body: JSON.stringify(body) })
    await Promise.all(done.changes.map(async (c) => {
      await put(`/pantry/${c.id}`, { amount: c.before })
      if (c.use_soon) await put(`/pantry/${c.id}/use-soon`, { enabled: true })
    }))
    if (done.was_selected) await api(`/shopping/selection/${recipeId}`, { method: 'POST' })
    setDone(null)
  }, 'Das Rückgängigmachen hat nicht ganz geklappt. Bitte versuche es noch einmal.')

  return (
    <section className="fb-pantry">
      <h2>Dein Vorrat</h2>
      <p role="status">
        {done ? 'Die verbrauchten Zutaten sind abgezogen.'
          : changes?.length === 0 ? 'Von den Zutaten für dieses Gericht ist nichts in deinem Vorrat.'
            : 'Hast du nach Rezept gekocht? Dann zieh die verbrauchten Zutaten von deinem Vorrat ab.'}
      </p>

      {changes?.length > 0 && (
        <ul className="fb-changes">
          {changes.map((c) => (
            <li key={c.id}>
              <span>{c.name}</span>
              <span className="fb-change">
                {amount(c.before, c.unit)} <span aria-label="danach">→</span> <strong>{amount(c.after, c.unit)}</strong>
              </span>
            </li>
          ))}
        </ul>
      )}
      {error && <p className="fb-error" role="alert">{error}</p>}

      <div className="fb-pantry-actions">
        {changes?.length > 0 && (done
          ? <button type="button" className="fb-pantry-plain" onClick={undo} disabled={busy}>Rückgängig</button>
          : <button type="button" className="fb-pantry-link" onClick={subtract} disabled={busy}>Vom Vorrat abziehen</button>)}
        {children}
      </div>
    </section>
  )
}
