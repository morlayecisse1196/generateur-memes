import { MODELES, urlModele, type Modele } from '../lib/modeles'

type Props = {
  /** Modèle actuellement sélectionné, pour le mettre en évidence. */
  selection: string | null
  onChoisir: (modele: Modele) => void
}

/**
 * Grille des images de départ.
 *
 * Les vignettes utilisent le fichier complet plutôt qu'une miniature dédiée :
 * les modèles pèsent une centaine de kilo-octets chacun, et l'image est de
 * toute façon nécessaire dès que l'utilisateur en choisit une. Garder deux
 * jeux de fichiers à synchroniser ne se justifierait pas ici.
 */
export default function ChoixModele({ selection, onChoisir }: Props) {
  return (
    <div>
      <p className="mb-2 text-xs text-slate-500">
        …ou partez d'une de nos images :
      </p>

      <ul className="grid grid-cols-4 gap-2">
        {MODELES.map((modele) => {
          const actif = selection === modele.fichier
          return (
            <li key={modele.fichier}>
              <button
                type="button"
                onClick={() => onChoisir(modele)}
                title={modele.nom}
                aria-pressed={actif}
                className={[
                  'group block w-full overflow-hidden rounded-lg border-2 transition',
                  actif
                    ? 'border-marque-600 ring-2 ring-marque-100'
                    : 'border-transparent hover:border-marque-400',
                ].join(' ')}
              >
                <img
                  src={urlModele(modele)}
                  alt={modele.nom}
                  loading="lazy"
                  className="aspect-square w-full object-cover"
                />
                <span className="block truncate bg-slate-50 px-1 py-1 text-[10px] text-slate-600 group-hover:bg-marque-50">
                  {modele.nom}
                </span>
              </button>
            </li>
          )
        })}
      </ul>
    </div>
  )
}
