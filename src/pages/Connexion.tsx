import { useState, type FormEvent } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom'
import { Loader2, Lock, Mail } from 'lucide-react'
import { supabase } from '../lib/supabase'
import { useAuth } from '../hooks/useAuth'

type Mode = 'connexion' | 'inscription'

export default function Connexion() {
  const { utilisateur, chargement } = useAuth()
  const navigate = useNavigate()
  const emplacement = useLocation()
  const retour = (emplacement.state as { retour?: string } | null)?.retour ?? '/editeur'

  const [mode, setMode] = useState<Mode>('connexion')
  const [email, setEmail] = useState('')
  const [motDePasse, setMotDePasse] = useState('')
  const [erreur, setErreur] = useState<string | null>(null)
  const [info, setInfo] = useState<string | null>(null)
  const [envoi, setEnvoi] = useState(false)

  if (!chargement && utilisateur) return <Navigate to={retour} replace />

  async function soumettre(e: FormEvent) {
    e.preventDefault()
    setErreur(null)
    setInfo(null)
    setEnvoi(true)

    try {
      if (mode === 'inscription') {
        const { data, error } = await supabase.auth.signUp({ email, password: motDePasse })
        if (error) throw error

        // Si la confirmation par e-mail est activée, aucune session n'est ouverte.
        if (!data.session) {
          setInfo(
            'Compte créé. Vérifiez votre boîte mail pour confirmer votre adresse, puis connectez-vous.',
          )
          setMode('connexion')
          return
        }
      } else {
        const { error } = await supabase.auth.signInWithPassword({
          email,
          password: motDePasse,
        })
        if (error) throw error
      }
      navigate(retour, { replace: true })
    } catch (e) {
      setErreur(traduireErreur(e))
    } finally {
      setEnvoi(false)
    }
  }

  return (
    <div className="mx-auto flex max-w-md flex-col px-4 py-14">
      <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <h1 className="text-2xl font-semibold text-slate-800">
          {mode === 'connexion' ? 'Connexion' : 'Créer un compte'}
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          {mode === 'connexion'
            ? 'Accédez à votre espace et à vos mèmes.'
            : 'Quelques secondes suffisent pour commencer.'}
        </p>

        <form onSubmit={soumettre} className="mt-6 space-y-4">
          <label className="block">
            <span className="mb-1 block text-sm font-medium text-slate-700">Adresse e-mail</span>
            <div className="relative">
              <Mail className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <input
                type="email"
                required
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full rounded-lg border border-slate-300 py-2.5 pl-9 pr-3 text-sm outline-none focus:border-marque-600 focus:ring-2 focus:ring-marque-100"
                placeholder="vous@exemple.com"
              />
            </div>
          </label>

          <label className="block">
            <span className="mb-1 block text-sm font-medium text-slate-700">Mot de passe</span>
            <div className="relative">
              <Lock className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <input
                type="password"
                required
                minLength={6}
                autoComplete={mode === 'connexion' ? 'current-password' : 'new-password'}
                value={motDePasse}
                onChange={(e) => setMotDePasse(e.target.value)}
                className="w-full rounded-lg border border-slate-300 py-2.5 pl-9 pr-3 text-sm outline-none focus:border-marque-600 focus:ring-2 focus:ring-marque-100"
                placeholder="6 caractères minimum"
              />
            </div>
          </label>

          {erreur && (
            <p className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{erreur}</p>
          )}
          {info && (
            <p className="rounded-lg bg-marque-50 px-3 py-2 text-sm text-marque-700">{info}</p>
          )}

          <button
            type="submit"
            disabled={envoi}
            className="flex w-full items-center justify-center gap-2 rounded-lg bg-marque-600 py-2.5 text-sm font-semibold text-white transition hover:bg-marque-700 disabled:opacity-60"
          >
            {envoi && <Loader2 className="h-4 w-4 animate-spin" />}
            {mode === 'connexion' ? 'Se connecter' : "S'inscrire"}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-slate-500">
          {mode === 'connexion' ? "Pas encore de compte ?" : 'Déjà inscrit ?'}{' '}
          <button
            type="button"
            onClick={() => {
              setMode(mode === 'connexion' ? 'inscription' : 'connexion')
              setErreur(null)
              setInfo(null)
            }}
            className="font-semibold text-marque-600 hover:underline"
          >
            {mode === 'connexion' ? 'Créer un compte' : 'Se connecter'}
          </button>
        </p>
      </div>

      <Link to="/" className="mt-6 text-center text-sm text-slate-500 hover:text-marque-600">
        ← Retour à l'accueil
      </Link>
    </div>
  )
}

/** Les messages de Supabase Auth sont en anglais : on les rend lisibles. */
function traduireErreur(e: unknown): string {
  const message = e instanceof Error ? e.message : String(e)
  if (message.includes('Invalid login credentials'))
    return 'E-mail ou mot de passe incorrect.'
  if (message.includes('User already registered'))
    return 'Un compte existe déjà avec cette adresse.'
  if (message.includes('Password should be'))
    return 'Le mot de passe doit contenir au moins 6 caractères.'
  if (message.includes('Email not confirmed'))
    return "Adresse e-mail non confirmée. Vérifiez votre boîte mail."
  if (message.includes('is invalid'))
    return "Cette adresse e-mail est refusée par le serveur. Utilisez une adresse réelle."
  if (message.includes('rate limit'))
    return (
      "Trop de tentatives d'inscription. Patientez une heure, ou désactivez la confirmation " +
      "par e-mail dans Supabase (Authentication → Sign In / Providers → Email)."
    )
  return message
}
