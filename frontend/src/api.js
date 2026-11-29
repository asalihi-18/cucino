import { supabase } from "./supabaseClient";

/** GET gegen das Python-Backend, mit dem Token der angemeldeten Nutzerin. */
export async function apiGet(path) {
  const { data } = await supabase.auth.getSession();
  const token = data.session?.access_token;
  const res = await fetch(path, { headers: { Authorization: `Bearer ${token}` } });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Fehler ${res.status}`);
  }
  return res.json();
}
