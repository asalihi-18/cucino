import { useEffect, useState } from "react";
import { supabase } from "../supabaseClient";
import { apiGet } from "../api";

const DIET_LABEL = { alles: "Alles", vegetarisch: "Vegetarisch", vegan: "Vegan", halal: "Halal" };

export default function ProfilePage() {
  const [me, setMe] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiGet("/api/me").then(setMe).catch((e) => setError(e.message));
  }, []);

  const profile = me?.profile;

  return (
    <div className="page">
      <main className="container">
        <section className="hero hero-small">
          <span className="hero-circle hero-circle-light" />
          <span className="hero-circle hero-circle-dark" />
          <p className="hero-label">Meal Companion</p>
          <h1 className="hero-title">
            Schön, dass
            <br />
            du da <em>bist.</em>
          </h1>
          <p className="hero-sub">{me?.email ?? "\u00A0"}</p>
        </section>

        {error && <p className="message message-error" role="alert">{error}</p>}

        <h2 className="section-title">Dein Profil</h2>
        <div className="card">
          {profile ? (
            <dl className="facts">
              <div><dt>Ernährung</dt><dd>{DIET_LABEL[profile.diet] ?? profile.diet}</dd></div>
              <div><dt>Personen im Haushalt</dt><dd>{profile.household_size}</dd></div>
              <div><dt>Maximale Kochzeit</dt><dd>{profile.max_cook_minutes ? `${profile.max_cook_minutes} Min.` : "Keine Angabe"}</dd></div>
            </dl>
          ) : (
            !error && <p className="muted">Profil wird geladen …</p>
          )}
        </div>

        <h2 className="section-title">Deine Rezepte</h2>
        <div className="card card-empty">
          <p className="muted">Noch keine Rezepte. Hier erscheinen bald Vorschläge, die zu deinem Vorrat passen.</p>
        </div>

        <button type="button" className="btn-secondary" onClick={() => supabase.auth.signOut()}>
          Abmelden
        </button>
      </main>
    </div>
  );
}
