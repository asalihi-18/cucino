import { createClient } from "@supabase/supabase-js";

const url = import.meta.env.VITE_SUPABASE_URL;
const key = import.meta.env.VITE_SUPABASE_ANON_KEY;

if (!url || !key) {
  console.error("VITE_SUPABASE_URL oder VITE_SUPABASE_ANON_KEY fehlt in frontend/.env");
}

export const supabase = createClient(url || "http://localhost", key || "missing-key");
