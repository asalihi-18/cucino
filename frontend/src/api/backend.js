import { supabase } from '../lib/supabase.js'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Ruft das Python-Backend auf und schickt den Token der angemeldeten Person mit.
export async function api(path, options = {}) {
  const { data } = await supabase.auth.getSession()
  const token = data.session?.access_token
  const res = await fetch(API_URL + path, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || `Fehler ${res.status}`)
  }
  return res.json()
}
