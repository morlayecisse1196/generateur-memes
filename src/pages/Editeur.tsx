import { useCallback, useEffect, useRef, useState, type ChangeEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Eye, ImageIcon, Loader2, Save, Shuffle, UploadCloud } from 'lucide-react'
import ChoixModele from '../components/ChoixModele'
import { BUCKET, supabase } from '../lib/supabase'
import { useAuth } from '../hooks/useAuth'
import { COULEURS, POLICES, TAILLES } from '../lib/types'
import { inspirationAuHasard, type Inspiration } from '../lib/inspirations'
import { urlModele, type Modele } from '../lib/modeles'
import {
  canvasVersBlob,
  chargerImageDepuisFichier,
  chargerImageDepuisUrl,
  dessinerMeme,
  OPTIONS_PAR_DEFAUT,
  type OptionsMeme,
} from '../memes/drawMeme'

const TAILLE_MAX_OCTETS = 10 * 1024 * 1024 // doit rester aligné sur le bucket Supabase

export default function Editeur() {
  const { utilisateur } = useAuth()
  const navigate = useNavigate()

  const canvasRef = useRef<HTMLCanvasElement>(null)
  const imageRef = useRef<HTMLImageElement | null>(null)
  const inputFichierRef = useRef<HTMLInputElement>(null)

  const [nomFichier, setNomFichier] = useState<string | null>(null)
  const [modeleChoisi, setModeleChoisi] = useState<string | null>(null)
  const [options, setOptions] = useState<OptionsMeme>(OPTIONS_PAR_DEFAUT)
  const [titre, setTitre] = useState('')
  const [survol, setSurvol] = useState(false)
  const [erreur, setErreur] = useState<string | null>(null)
  const [enregistrement, setEnregistrement] = useState(false)
  const [policesPretes, setPolicesPretes] = useState(false)
  const [inspiration, setInspiration] = useState<Inspiration | undefined>()

  // Les polices doivent être chargées AVANT le premier dessin, sinon le canvas
  // rend une police de repli et l'aperçu ne correspond pas au résultat final.
  useEffect(() => {
    document.fonts.ready.then(() => setPolicesPretes(true))
  }, [])

  const redessiner = useCallback(() => {
    const canvas = canvasRef.current
    const image = imageRef.current
    if (!canvas || !image) return
    dessinerMeme(canvas, image, options)
  }, [options])

  // Aperçu en temps réel : tout changement d'option — ou une nouvelle image —
  // relance le rendu. `nomFichier` sert de déclencheur : le canvas n'est monté
  // dans le DOM qu'une fois une image chargée, donc on ne peut pas dessiner avant.
  useEffect(() => {
    if (policesPretes) redessiner()
  }, [redessiner, policesPretes, nomFichier])

  async function accepterFichier(fichier: File | undefined) {
    if (!fichier) return
    setErreur(null)

    if (!fichier.type.startsWith('image/')) {
      setErreur('Ce fichier n’est pas une image. Formats acceptés : JPG, PNG, GIF, WEBP.')
      return
    }
    if (fichier.size > TAILLE_MAX_OCTETS) {
      setErreur('Image trop lourde : 10 Mo maximum.')
      return
    }

    try {
      imageRef.current = await chargerImageDepuisFichier(fichier)
      setModeleChoisi(null)
      setNomFichier(fichier.name)
      if (!titre) setTitre(fichier.name.replace(/\.[^.]+$/, ''))
    } catch (e) {
      setErreur(e instanceof Error ? e.message : "Impossible de lire cette image.")
    }
  }

  function surChangementFichier(e: ChangeEvent<HTMLInputElement>) {
    void accepterFichier(e.target.files?.[0])
  }

  async function choisirModele(modele: Modele) {
    setErreur(null)
    try {
      imageRef.current = await chargerImageDepuisUrl(urlModele(modele))
      setModeleChoisi(modele.fichier)
      setNomFichier(modele.nom)
      if (!titre) setTitre(modele.nom)
    } catch (e) {
      setErreur(e instanceof Error ? e.message : "Ce modèle n'a pas pu être chargé.")
    }
  }

  function inspirer() {
    const tirage = inspirationAuHasard(inspiration)
    setInspiration(tirage)
    setOptions((o) => ({ ...o, texteHaut: tirage.haut, texteBas: tirage.bas }))
  }

  async function enregistrer() {
    const canvas = canvasRef.current
    if (!canvas || !imageRef.current || !utilisateur) return

    setEnregistrement(true)
    setErreur(null)

    try {
      const blob = await canvasVersBlob(canvas)
      const chemin = `${utilisateur.id}/${crypto.randomUUID()}.png`

      const { error: erreurUpload } = await supabase.storage
        .from(BUCKET)
        .upload(chemin, blob, { contentType: 'image/png' })
      if (erreurUpload) throw erreurUpload

      const { data, error: erreurInsert } = await supabase
        .from('memes')
        .insert({
          user_id: utilisateur.id,
          titre: titre.trim() || 'Mème sans titre',
          image_path: chemin,
          texte_haut: options.texteHaut,
          texte_bas: options.texteBas,
          police: options.police,
          couleur: options.couleur,
          taille: options.taille,
        })
        .select('id')
        .single()

      if (erreurInsert) {
        // L'enregistrement en base a échoué : on ne laisse pas de fichier orphelin.
        await supabase.storage.from(BUCKET).remove([chemin])
        throw erreurInsert
      }

      navigate(`/succes/${data.id}`)
    } catch (e) {
      setErreur(
        e instanceof Error ? e.message : "L'enregistrement du mème a échoué.",
      )
    } finally {
      setEnregistrement(false)
    }
  }

  const imageChargee = Boolean(nomFichier)

  return (
    <div className="mx-auto max-w-6xl px-4 py-8">
      <Link to="/" className="text-sm text-slate-500 hover:text-marque-600">
        ← Retour à l'accueil
      </Link>

      <h1 className="mt-3 text-3xl font-semibold text-slate-800">Éditeur de mèmes</h1>
      <p className="mt-1 text-sm text-slate-500">
        Personnalisez votre image en quelques clics&nbsp;!
      </p>

      <div className="mt-6 grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]">
        {/* ---------- Colonne gauche : les réglages ---------- */}
        <div className="space-y-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          {/* 1. Image */}
          <section>
            <h2 className="mb-3 text-sm font-semibold text-slate-700">
              1. Télécharger une image
            </h2>

            <button
              type="button"
              onClick={() => inputFichierRef.current?.click()}
              onDragOver={(e) => {
                e.preventDefault()
                setSurvol(true)
              }}
              onDragLeave={() => setSurvol(false)}
              onDrop={(e) => {
                e.preventDefault()
                setSurvol(false)
                void accepterFichier(e.dataTransfer.files?.[0])
              }}
              className={[
                'flex w-full flex-col items-center gap-2 rounded-xl border-2 border-dashed px-6 py-8 text-center transition',
                survol
                  ? 'border-marque-600 bg-marque-50'
                  : 'border-slate-300 bg-slate-50 hover:border-marque-500 hover:bg-marque-50',
              ].join(' ')}
            >
              <UploadCloud className="h-8 w-8 text-marque-600" />
              <span className="text-sm font-medium text-marque-700">
                Glissez-déposez une image ici
              </span>
              <span className="text-xs text-slate-500">ou cliquez pour parcourir</span>
              <span className="text-xs text-slate-400">
                Formats acceptés : JPG, PNG, GIF, WEBP — 10 Mo max
              </span>
            </button>

            <input
              ref={inputFichierRef}
              type="file"
              accept="image/*"
              onChange={surChangementFichier}
              className="hidden"
            />

            {nomFichier && (
              <p className="mt-2 flex items-center gap-2 text-xs text-slate-500">
                <ImageIcon className="h-3.5 w-3.5" />
                {nomFichier}
              </p>
            )}

            <div className="mt-4">
              <ChoixModele selection={modeleChoisi} onChoisir={choisirModele} />
            </div>
          </section>

          {/* 2. Textes */}
          <section>
            <h2 className="mb-3 text-sm font-semibold text-slate-700">2. Ajouter du texte</h2>
            <div className="space-y-3">
              <input
                type="text"
                value={options.texteHaut}
                onChange={(e) => setOptions({ ...options, texteHaut: e.target.value })}
                placeholder="Texte en haut…"
                className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-marque-600 focus:ring-2 focus:ring-marque-100"
              />
              <input
                type="text"
                value={options.texteBas}
                onChange={(e) => setOptions({ ...options, texteBas: e.target.value })}
                placeholder="Texte en bas…"
                className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-marque-600 focus:ring-2 focus:ring-marque-100"
              />

              <button
                type="button"
                onClick={inspirer}
                className="flex w-full items-center justify-center gap-2 rounded-lg border border-marque-600 bg-white py-2.5 text-sm font-semibold text-marque-600 transition hover:bg-marque-50"
              >
                <Shuffle className="h-4 w-4" />
                Inspire-moi
              </button>
              <p className="text-xs text-slate-400">
                Remplit les deux champs avec une légende au hasard. À vous de la
                retoucher ensuite.
              </p>
            </div>
          </section>

          {/* 3. Personnalisation */}
          <section>
            <h2 className="mb-3 text-sm font-semibold text-slate-700">3. Personnaliser</h2>
            <div className="grid grid-cols-3 gap-3">
              <label className="block">
                <span className="mb-1 block text-xs text-slate-500">Police</span>
                <select
                  value={options.police}
                  onChange={(e) => setOptions({ ...options, police: e.target.value })}
                  className="w-full rounded-lg border border-slate-300 px-2 py-2 text-sm outline-none focus:border-marque-600"
                >
                  {POLICES.map((p) => (
                    <option key={p.valeur} value={p.valeur}>
                      {p.libelle}
                    </option>
                  ))}
                </select>
              </label>

              <label className="block">
                <span className="mb-1 block text-xs text-slate-500">Couleur</span>
                <select
                  value={options.couleur}
                  onChange={(e) => setOptions({ ...options, couleur: e.target.value })}
                  className="w-full rounded-lg border border-slate-300 px-2 py-2 text-sm outline-none focus:border-marque-600"
                >
                  {COULEURS.map((c) => (
                    <option key={c.valeur} value={c.valeur}>
                      {c.libelle}
                    </option>
                  ))}
                </select>
              </label>

              <label className="block">
                <span className="mb-1 block text-xs text-slate-500">Taille</span>
                <select
                  value={options.taille}
                  onChange={(e) =>
                    setOptions({ ...options, taille: Number(e.target.value) })
                  }
                  className="w-full rounded-lg border border-slate-300 px-2 py-2 text-sm outline-none focus:border-marque-600"
                >
                  {TAILLES.map((t) => (
                    <option key={t} value={t}>
                      {t}px
                    </option>
                  ))}
                </select>
              </label>
            </div>
          </section>

          {/* Titre + enregistrement */}
          <section className="border-t border-slate-200 pt-5">
            <label className="block">
              <span className="mb-1 block text-xs text-slate-500">
                Titre du mème (pour retrouver vos créations dans la galerie)
              </span>
              <input
                type="text"
                value={titre}
                onChange={(e) => setTitre(e.target.value)}
                placeholder="Mon super mème"
                className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-marque-600 focus:ring-2 focus:ring-marque-100"
              />
            </label>

            {erreur && (
              <p className="mt-3 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
                {erreur}
              </p>
            )}

            <button
              type="button"
              onClick={enregistrer}
              disabled={!imageChargee || enregistrement}
              className="mt-4 flex w-full items-center justify-center gap-2 rounded-lg bg-marque-600 py-3 text-sm font-semibold text-white transition hover:bg-marque-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {enregistrement ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Save className="h-4 w-4" />
              )}
              Enregistrer mon mème
            </button>
          </section>
        </div>

        {/* ---------- Colonne droite : l'aperçu ---------- */}
        <div className="rounded-2xl border border-slate-200 bg-white shadow-sm">
          <div className="flex items-center gap-2 border-b border-slate-200 px-5 py-3">
            <Eye className="h-4 w-4 text-marque-600" />
            <h2 className="text-sm font-semibold text-slate-700">Aperçu</h2>
            <span className="ml-auto text-xs text-slate-400">temps réel</span>
          </div>

          <div className="flex min-h-80 items-center justify-center bg-slate-100 p-5">
            {imageChargee ? (
              <canvas
                ref={canvasRef}
                className="max-h-[32rem] w-auto max-w-full rounded-lg shadow"
              />
            ) : (
              <div className="flex flex-col items-center gap-2 text-slate-400">
                <ImageIcon className="h-10 w-10" />
                <p className="text-sm">Votre aperçu apparaîtra ici</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
