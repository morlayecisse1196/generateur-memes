import { createClient } from '@supabase/supabase-js'

const url = import.meta.env.VITE_SUPABASE_URL
const cle = import.meta.env.VITE_SUPABASE_ANON_KEY

if (!url || !cle) {
  throw new Error(
    "Variables d'environnement manquantes. Copiez .env.example en .env et renseignez " +
      'VITE_SUPABASE_URL et VITE_SUPABASE_ANON_KEY (voir le README).',
  )
}

export const supabase = createClient(url, cle)

/** Nom du bucket de stockage des images. */
export const BUCKET = 'memes'

/** Reconstruit l'URL publique d'une image à partir de son chemin en base. */
export function urlPublique(chemin: string): string {
  return supabase.storage.from(BUCKET).getPublicUrl(chemin).data.publicUrl
}
