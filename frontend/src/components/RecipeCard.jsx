import { Link } from 'react-router-dom'

// TODO Phase 6: Status anzeigen ("Sofort kochbar" / "2 Zutaten fehlen") und Button "Auswahl"
export default function RecipeCard({ recipe }) {
  return (
    <Link to={`/recipes/${recipe.id}`} style={{ textDecoration: 'none', color: 'inherit' }}>
      <div className="card">
        {recipe.photo_url ? <img src={recipe.photo_url} alt={recipe.title} /> : <img alt="" />}
        <div className="body">
          <h3>{recipe.title}</h3>
          <div className="muted">
            {recipe.cook_minutes} Min. · {recipe.difficulty} · {recipe.base_servings} Portionen
          </div>
        </div>
      </div>
    </Link>
  )
}
