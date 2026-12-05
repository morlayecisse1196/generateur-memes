import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { CalendarDays, Download, Images, PlusCircle, Trash2 } from 'lucide-react'
import { BUCKET, supabase, urlPublique } from '../lib/supabase'
import type { Meme } from '../lib/types'
import { nomDeFichier, telechargerBlob } from '../lib/telecharger'
import Chargement from '../components/Chargement'

export default function Galerie() {
  const [memes, setMemes] = useState<Meme[]>([])
  const [chargement, setChargement] = useState(true)
  const [erreur, setErreur] = useState<string | null>(null)

  const charger = useCallback(async () => {
    setChargement(true)
    const { data, error } = await supabase
      .from('memes')
      .select('*')
      .order('created_at', { ascending: false })

    if (error) setErreur(error.message)
    else setMemes((data ?? []) as Meme[])
    setChargement(false)
  }, [])

  useEffect(() => {
    void charger()
  }, [charger])

  /** Supprime la ligne en base ET le fichier dans le Storage. */
  async function supprimer(meme: Meme) {
    if (!confirm(`Supprimer définitivement « ${meme.titre} » ?`)) return

    const { error } = await supabase.from('memes').delete().eq('id', meme.id)
    if (error) {
      setErreur(error.message)
      return
    }

    // L'erreur du Storage ne doit pas être avalée : sans elle, un fichier
    // orphelin resterait dans le bucket sans que personne ne le sache.
    const { error: erreurStorage } = await supabase.storage
      .from(BUCKET)
      .remove([meme.image_path])
    if (erreurStorage) {
      setErreur(
        `Le mème a été supprimé, mais son image est restée dans le stockage : ${erreurStorage.message}`,
      )
    }

    setMemes((liste) => liste.filter((m) => m.id !== meme.id))
  }

  async function toutSupprimer() {
    if (memes.length === 0) return
    if (
      !confirm(
        `Supprimer définitivement vos ${memes.length} mème(s) ? Cette action est irréversible.`,
      )
    )
      return

    const ids = memes.map((m) => m.id)
    const chemins = memes.map((m) => m.image_path)

    const { error } = await supabase.from('memes').delete().in('id', ids)
    if (error) {
      setErreur(error.message)
      return
    }

    const { error: erreurStorage } = await supabase.storage.from(BUCKET).remove(chemins)
    if (erreurStorage) {
      setErreur(
        `Les mèmes ont été supprimés, mais leurs images sont restées dans le stockage : ${erreurStorage.message}`,
      )
    }

    setMemes([])
  }

  async function telecharger(meme: Meme) {
    const blob = await fetch(urlPublique(meme.image_path)).then((r) => r.blob())
    telechargerBlob(blob, nomDeFichier(meme.titre))
  }

  return (
    <div className="mx-auto max-w-6xl px-4 py-8">
      <div className="flex flex-wrap items-center gap-4">
        <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-marque-50 text-marque-600">
          <Images className="h-5 w-5" />
        </span>
        <div>
          <h1 className="text-2xl font-semibold text-slate-800">Ma Galerie</h1>
          <p className="text-sm text-slate-500">Retrouvez tous vos mèmes créés</p>
        </div>

        {memes.length > 0 && (
          <button
            type="button"
            onClick={toutSupprimer}
            className="ml-auto flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm font-medium text-red-600 transition hover:bg-red-100"
          >
            <Trash2 className="h-4 w-4" />
            Tout supprimer
          </button>
        )}
      </div>

      {erreur && (
        <p className="mt-6 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{erreur}</p>
      )}

      {chargement ? (
        <Chargement texte="Chargement de vos mèmes…" />
      ) : memes.length === 0 ? (
        <div className="mt-10 flex flex-col items-center gap-4 rounded-2xl border border-dashed border-slate-300 bg-white py-20 text-center">
          <Images className="h-12 w-12 text-slate-300" />
          <p className="text-slate-500">Vous n'avez pas encore créé de mème.</p>
          <Link
            to="/editeur"
            className="flex items-center gap-2 rounded-full bg-marque-600 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-marque-700"
          >
            <PlusCircle className="h-4 w-4" />
            Créer mon premier mème
          </Link>
        </div>
      ) : (
        <div className="mt-6 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {memes.map((meme) => (
            <article
              key={meme.id}
              className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm transition hover:shadow-md"
            >
              <Link to={`/succes/${meme.id}`} className="block bg-slate-100">
                <img
                  src={urlPublique(meme.image_path)}
                  alt={meme.titre}
                  loading="lazy"
                  className="h-52 w-full object-cover"
                />
              </Link>

              <div className="px-3 py-2">
                <p className="truncate text-sm font-medium text-slate-700">{meme.titre}</p>

                <div className="mt-1 flex items-center gap-2">
                  <span className="flex items-center gap-1 text-xs text-slate-400">
                    <CalendarDays className="h-3.5 w-3.5" />
                    {new Date(meme.created_at).toLocaleDateString('fr-FR', {
                      day: '2-digit',
                      month: 'short',
                      year: 'numeric',
                    })}
                  </span>

                  <button
                    type="button"
                    onClick={() => void telecharger(meme)}
                    title="Télécharger"
                    className="ml-auto text-slate-400 transition hover:text-marque-600"
                  >
                    <Download className="h-4 w-4" />
                    <span className="sr-only">Télécharger {meme.titre}</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => void supprimer(meme)}
                    title="Supprimer"
                    className="text-slate-400 transition hover:text-red-600"
                  >
                    <Trash2 className="h-4 w-4" />
                    <span className="sr-only">Supprimer {meme.titre}</span>
                  </button>
                </div>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  )
}
