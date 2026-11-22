import { useParams } from 'react-router-dom'

// TODO Phase 3: Foto, Kochzeit, Schwierigkeit, Portionen, Zutatenliste (für die Haushaltsgröße), nummerierte Schritte
//   Daten: GET /recipes/{id} vom Backend
// TODO Phase 6: Status je Zutat ("Ausreichend", "Teilweise – fehlt 50 g", "Fehlt")
// TODO Phase 7/8: Buttons "Einkaufsliste ansehen" und "Gericht gekocht"
export default function RecipeDetail() {
  const { id } = useParams()
  return (
    <div className="page">
      <h1>Rezept {id}</h1>
      <p className="muted">Hier entsteht das Rezeptdetail (Phase 3).</p>
    </div>
  )
}
