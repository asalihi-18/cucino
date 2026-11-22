-- Meal Companion: entfernt alles, was 01_schema.sql, 02_seed_katalog.sql und 03_seed_rezepte.sql angelegt haben.
-- ACHTUNG: löscht alle Daten dieser Tabellen (Rezepte, Profile, Vorrat …). Registrierte Nutzerkonten (Login) bleiben erhalten.
-- Danach 01_schema.sql, 02_seed_katalog.sql und 03_seed_rezepte.sql erneut der Reihe nach ausführen.

drop trigger  if exists on_auth_user_created on auth.users;
drop function if exists public.handle_new_user();

drop table if exists
  shopping_item_source, shopping_item, recipe_selection, swipe, pantry_item,
  user_ingredient_pref, user_goal, user_taste, user_allergen, profiles,
  recipe_step, recipe_ingredient, recipe,
  ingredient_allergen, ingredient, category, allergen
cascade;

drop type if exists
  rating_type, selection_status, difficulty_type, unit_type, pref_type,
  goal_type, taste_type, recipe_diet_type, diet_type
cascade;
