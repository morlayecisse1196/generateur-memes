import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { CheckCircle2, Download, Images, PlusCircle } from 'lucide-react'
import { supabase, urlPublique } from '../lib/supabase'
import type { Meme } from '../lib/types'
import { nomDeFichier, telechargerBlob } from '../lib/telecharger'
import BoutonsPartage from '../components/BoutonsPartage'
import Chargement from '../components/Chargement'

export default function Succes() {
  const { id } = useParams<{ id: string }>()
  const [meme, setMeme] = useState<Meme | null>(null)
  const [erreur, setErreur] = useState<string | null>(null)
  const [fichier, setFichier] = useState<File | null>(null)

  useEffect(() => {
    if (!id) return
    let annule = false

    supabase
      .from('memes')
      .select('*')
      .eq('id', id)
      .single()
      .then(({ data, error }) => {
        if (annule) return
        if (error) setErreur('Ce mème est introuvable.')
        else setMeme(data as Meme)
      })

    return () => {
      annule = true
    }
  }, [id])

  // On récupère l'image une fois pour servir à la fois au téléchargement
  // et au partage natif, sans la retélécharger à chaque clic.
  useEffect(() => {
    if (!meme) return
    let annule = false

    fetch(urlPublique(meme.image_path))
      .then((r) => r.blob())
      .then((blob) => {
        if (!annule) {
          setFichier(new File([blob], nomDeFichier(meme.titre), { type: 'image/png' }))
        }
      })
      .catch(() => {
        /* Le partage natif sera simplement indisponible. */
      })

    return () => {
      annule = true
    }
  }, [meme])

  if (erreur) {
    return (
      <div className="py-24 text-center">
        <p className="text-slate-600">{erreur}</p>
        <Link to="/galerie" className="mt-4 inline-block text-sm text-marque-600 hover:underline">
          Retour à la galerie
        </Link>
      </div>
    )
  }

  if (!meme) return <Chargement />

  const url = urlPublique(meme.image_path)

  return (
    <div className="mx-auto max-w-lg px-4 py-12">
      <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-sm">
        <span className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-green-100">
          <CheckCircle2 className="h-9 w-9 text-green-600" />
        </span>

        <h1 className="mt-5 text-2xl font-semibold text-slate-800">
          Votre mème est prêt&nbsp;!
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Téléchargez-le ou partagez-le avec vos amis.
        </p>

        <img
          src={url}
          alt={meme.titre}
          className="mx-auto mt-6 max-h-96 w-auto rounded-xl border border-slate-200 shadow"
        />

        <button
          type="button"
          onClick={async () => {
            // Le fichier est déjà en mémoire dans le cas normal ; on ne le
            // retélécharge que si la récupération initiale a échoué.
            const blob: Blob = fichier ? fichier : await (await fetch(url)).blob()
            telechargerBlob(blob, nomDeFichier(meme.titre))
          }}
          className="mt-6 flex w-full items-center justify-center gap-2 rounded-lg bg-marque-600 py-3 text-sm font-semibold text-white transition hover:bg-marque-700"
        >
          <Download className="h-4 w-4" />
          Télécharger
        </button>

        <div className="mt-4">
          <BoutonsPartage url={url} titre={meme.titre} fichier={fichier} />
        </div>

        <div className="mt-8 flex items-center justify-center gap-4 border-t border-slate-200 pt-6 text-sm">
          <Link
            to="/editeur"
            className="flex items-center gap-1.5 text-marque-600 hover:underline"
          >
            <PlusCircle className="h-4 w-4" />
            Créer un autre mème
          </Link>
          <Link
            to="/galerie"
            className="flex items-center gap-1.5 text-slate-500 hover:text-marque-600"
          >
            <Images className="h-4 w-4" />
            Ma galerie
          </Link>
        </div>
      </div>
    </div>
  )
}
