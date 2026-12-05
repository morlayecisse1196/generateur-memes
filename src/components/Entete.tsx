import { Link, NavLink } from 'react-router-dom'
import { ChevronDown, LogOut, UserRound } from 'lucide-react'
import { useState } from 'react'
import { useAuth } from '../hooks/useAuth'

const lienClasses = ({ isActive }: { isActive: boolean }) =>
  [
    'px-1 pb-1 text-sm font-medium transition-colors',
    isActive
      ? 'text-marque-600 border-b-2 border-marque-600'
      : 'text-slate-600 hover:text-marque-600',
  ].join(' ')

export default function Entete() {
  const { utilisateur, seDeconnecter } = useAuth()
  const [menuOuvert, setMenuOuvert] = useState(false)

  return (
    <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/90 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-6xl items-center gap-8 px-4">
        <Link to="/" className="flex items-center gap-2">
          <img src="/logo.png" alt="SUPINFO" className="h-8 w-8 object-contain" />
          <span className="font-semibold tracking-wide text-slate-800">SUPINFO</span>
        </Link>

        <nav className="flex items-center gap-6">
          <NavLink to="/" className={lienClasses} end>
            Accueil
          </NavLink>
          <NavLink to="/galerie" className={lienClasses}>
            Galerie
          </NavLink>
        </nav>

        <div className="ml-auto">
          {utilisateur ? (
            <div className="relative">
              <button
                type="button"
                onClick={() => setMenuOuvert((o) => !o)}
                className="flex items-center gap-2 rounded-full bg-marque-600 py-2 pl-2 pr-3 text-sm font-medium text-white transition hover:bg-marque-700"
              >
                <span className="flex h-6 w-6 items-center justify-center rounded-full bg-white/25">
                  <UserRound className="h-4 w-4" />
                </span>
                Mon espace
                <ChevronDown className="h-4 w-4" />
              </button>

              {menuOuvert && (
                <>
                  <div
                    className="fixed inset-0 z-10"
                    onClick={() => setMenuOuvert(false)}
                  />
                  <div className="absolute right-0 z-20 mt-2 w-60 rounded-xl border border-slate-200 bg-white p-2 shadow-lg">
                    <p className="truncate px-3 py-2 text-xs text-slate-500">
                      {utilisateur.email}
                    </p>
                    <button
                      type="button"
                      onClick={seDeconnecter}
                      className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-left text-sm text-slate-700 hover:bg-slate-100"
                    >
                      <LogOut className="h-4 w-4" />
                      Se déconnecter
                    </button>
                  </div>
                </>
              )}
            </div>
          ) : (
            <Link
              to="/connexion"
              className="rounded-full bg-marque-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-marque-700"
            >
              Se connecter
            </Link>
          )}
        </div>
      </div>
    </header>
  )
}
