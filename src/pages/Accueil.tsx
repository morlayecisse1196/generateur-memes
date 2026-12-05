import { Link } from 'react-router-dom'
import {
  ArrowRight,
  Eye,
  Images,
  PlusCircle,
  Share2,
  Type,
  Upload,
} from 'lucide-react'

const atouts = [
  { icone: Upload, titre: "Téléchargement d'images" },
  { icone: Type, titre: 'Ajout de texte' },
  { icone: Eye, titre: 'Aperçu en temps réel' },
  { icone: Share2, titre: 'Téléchargement et partage' },
  { icone: Images, titre: 'Galerie' },
]

export default function Accueil() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-10">
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-marque-900 via-marque-700 to-marque-600 px-8 py-14 text-white sm:px-14">
        <div className="relative z-10 max-w-xl">
          <h1 className="font-titre text-5xl leading-tight tracking-wide sm:text-6xl">
            Générateur
            <br />
            de <span className="text-marque-100">Mèmes</span>
          </h1>
          <p className="mt-5 text-lg text-white/80">
            Créez, personnalisez et partagez vos mèmes&nbsp;!
          </p>
          <Link
            to="/editeur"
            className="mt-8 inline-flex items-center gap-2 rounded-full bg-white px-6 py-3 text-sm font-semibold text-marque-700 shadow-lg transition hover:bg-marque-50"
          >
            <PlusCircle className="h-5 w-5" />
            Créer un mème
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>

        {/* Halo décoratif, purement visuel */}
        <div
          aria-hidden
          className="pointer-events-none absolute -right-24 -top-24 h-80 w-80 rounded-full bg-white/10 blur-2xl"
        />
      </section>

      <section className="mt-8 grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-5">
        {atouts.map(({ icone: Icone, titre }) => (
          <div
            key={titre}
            className="flex flex-col items-center gap-3 rounded-2xl border border-slate-200 bg-white px-4 py-6 text-center shadow-sm"
          >
            <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-marque-50 text-marque-600">
              <Icone className="h-5 w-5" />
            </span>
            <p className="text-sm font-medium text-slate-700">{titre}</p>
          </div>
        ))}
      </section>
    </div>
  )
}
