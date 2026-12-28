import { Navigate, Outlet, Route, Routes } from 'react-router-dom'
import { useAuth } from './context/AuthContext.jsx'
import TabBar from './components/TabBar.jsx'
import Login from './pages/Login.jsx'
import Onboarding from './pages/Onboarding.jsx'
import Recipes from './pages/Recipes.jsx'
import RecipeDetail from './pages/RecipeDetail.jsx'
import Rating from './pages/Rating.jsx'
import Cook from './pages/Cook.jsx'
import Swipe from './pages/Swipe.jsx'
import Pantry from './pages/Pantry.jsx'
import Shopping from './pages/Shopping.jsx'
import Profile from './pages/Profile.jsx'
import Library from './pages/Library.jsx'

// Wer nicht angemeldet ist, kommt zum Login. Wer den Fragebogen noch nicht ausgefüllt hat, zum Fragebogen.
// tabs = false: Seite ohne Tab-Leiste (Kochmodus)
function RequireOnboarded({ tabs = true }) {
  const { session, profile, loading } = useAuth()
  if (loading) return <p className="center">Lädt …</p>
  if (!session) return <Navigate to="/login" replace />
  if (profile && !profile.onboarding_done) return <Navigate to="/onboarding" replace />
  return (
    <>
      <Outlet />
      {tabs && <TabBar />}
    </>
  )
}

function RequireLogin() {
  const { session, loading } = useAuth()
  if (loading) return <p className="center">Lädt …</p>
  if (!session) return <Navigate to="/login" replace />
  return <Outlet />
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<RequireLogin />}>
        <Route path="/onboarding" element={<Onboarding />} />
        <Route path="/swipe" element={<Swipe />} />
      </Route>
      {/* Die vier Reiter der App: Rezepte (Startseite), Vorrat, Einkauf, Profil */}
      <Route element={<RequireOnboarded />}>
        <Route path="/" element={<Recipes />} />
        <Route path="/recipes/:id" element={<RecipeDetail />} />
        <Route path="/recipes/:id/cooked" element={<Rating />} />
        <Route path="/pantry" element={<Pantry />} />
        <Route path="/shopping" element={<Shopping />} />
        <Route path="/profile" element={<Profile />} />
        <Route path="/library" element={<Library />} />
      </Route>
      <Route element={<RequireOnboarded tabs={false} />}>
        <Route path="/recipes/:id/cook" element={<Cook />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
