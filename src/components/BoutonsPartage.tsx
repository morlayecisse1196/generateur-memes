import { useState } from 'react'
import { Check, Facebook, Link2, MessageCircle, Share2, Twitter } from 'lucide-react'

type Props = {
  url: string
  titre: string
  /** Fichier à partager nativement sur mobile, si disponible. */
  fichier?: File | null
}

/**
 * Partage en deux niveaux :
 *  - mobile : navigator.share() envoie directement l'image dans l'application choisie ;
 *  - bureau : liens d'intention vers les réseaux + copie du lien public.
 */
export default function BoutonsPartage({ url, titre, fichier }: Props) {
  const [copie, setCopie] = useState(false)
  const texte = `${titre} — créé avec le Générateur de mèmes`

  const partageNatifDisponible =
    typeof navigator !== 'undefined' &&
    typeof navigator.share === 'function' &&
    (!fichier || navigator.canShare?.({ files: [fichier] }))

  async function partagerNativement() {
    try {
      await navigator.share(
        fichier
          ? { title: titre, text: texte, files: [fichier] }
          : { title: titre, text: texte, url },
      )
    } catch {
      // L'utilisateur a annulé : rien à signaler.
    }
  }

  async function copierLien() {
    await navigator.clipboard.writeText(url)
    setCopie(true)
    setTimeout(() => setCopie(false), 2000)
  }

  const reseaux = [
    {
      nom: 'Facebook',
      icone: Facebook,
      lien: `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(url)}`,
    },
    {
      nom: 'X',
      icone: Twitter,
      lien: `https://twitter.com/intent/tweet?text=${encodeURIComponent(texte)}&url=${encodeURIComponent(url)}`,
    },
    {
      nom: 'WhatsApp',
      icone: MessageCircle,
      lien: `https://wa.me/?text=${encodeURIComponent(`${texte} ${url}`)}`,
    },
  ]

  return (
    <div className="space-y-3">
      {partageNatifDisponible && (
        <button
          type="button"
          onClick={partagerNativement}
          className="flex w-full items-center justify-center gap-2 rounded-lg border border-slate-300 bg-white py-2.5 text-sm font-medium text-slate-700 transition hover:border-marque-500 hover:text-marque-600"
        >
          <Share2 className="h-4 w-4" />
          Partager
        </button>
      )}

      <div className="flex items-center justify-center gap-2">
        {reseaux.map(({ nom, icone: Icone, lien }) => (
          <a
            key={nom}
            href={lien}
            target="_blank"
            rel="noopener noreferrer"
            title={`Partager sur ${nom}`}
            className="flex h-10 w-10 items-center justify-center rounded-full border border-slate-300 text-slate-600 transition hover:border-marque-500 hover:bg-marque-50 hover:text-marque-600"
          >
            <Icone className="h-4 w-4" />
            <span className="sr-only">Partager sur {nom}</span>
          </a>
        ))}

        <button
          type="button"
          onClick={copierLien}
          title="Copier le lien"
          className="flex h-10 w-10 items-center justify-center rounded-full border border-slate-300 text-slate-600 transition hover:border-marque-500 hover:bg-marque-50 hover:text-marque-600"
        >
          {copie ? <Check className="h-4 w-4 text-green-600" /> : <Link2 className="h-4 w-4" />}
          <span className="sr-only">Copier le lien</span>
        </button>
      </div>

      {copie && <p className="text-center text-xs text-green-600">Lien copié&nbsp;!</p>}
    </div>
  )
}
