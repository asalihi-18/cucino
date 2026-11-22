import { useEffect, useState } from 'react'
import { supabase } from '../lib/supabase.js'
import RecipeCard from '../components/RecipeCard.jsx'

// Startseite der App. Aktuell: alle Rezepte direkt aus Supabase.
// TODO Phase 3: nur zulässige Rezepte (Allergien, Ernährung) anzeigen
// TODO Phase 6: Reiter "Alle" / "Sofort kochbar", Status je Rezept, Sortierung nach Vorrat
export default function Recipes() {
  const [recipes, setRecipes] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    supabase
      .from('recipe')
      .select('id,title,photo_url,cook_minutes,difficulty,base_servings')
      .order('id')
      .then(({ data, error }) => (error ? setError(error.message) : setRecipes(data)))
  }, [])

  return (
    <div className="page">
      <h1>Passende Rezepte</h1>
      {error && <div className="error">{error}</div>}
      {recipes.map((r) => <RecipeCard key={r.id} recipe={r} />)}
    </div>
  )
}
