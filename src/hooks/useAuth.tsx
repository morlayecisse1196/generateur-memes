import {
  createContext,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react'
import type { Session, User } from '@supabase/supabase-js'
import { supabase } from '../lib/supabase'

type ContexteAuth = {
  session: Session | null
  utilisateur: User | null
  chargement: boolean
  seDeconnecter: () => Promise<void>
}

const Contexte = createContext<ContexteAuth | undefined>(undefined)

export function FournisseurAuth({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(null)
  const [chargement, setChargement] = useState(true)

  useEffect(() => {
    // Session déjà en cache (rafraîchissement de page) …
    supabase.auth.getSession().then(({ data }) => {
      setSession(data.session)
      setChargement(false)
    })

    // … puis tout changement ultérieur (connexion, déconnexion, token rafraîchi).
    const { data: abonnement } = supabase.auth.onAuthStateChange((_evenement, s) => {
      setSession(s)
      setChargement(false)
    })

    return () => abonnement.subscription.unsubscribe()
  }, [])

  const valeur = useMemo<ContexteAuth>(
    () => ({
      session,
      utilisateur: session?.user ?? null,
      chargement,
      seDeconnecter: async () => {
        await supabase.auth.signOut()
      },
    }),
    [session, chargement],
  )

  return <Contexte.Provider value={valeur}>{children}</Contexte.Provider>
}

export function useAuth() {
  const contexte = useContext(Contexte)
  if (!contexte) {
    throw new Error('useAuth doit être utilisé dans un FournisseurAuth.')
  }
  return contexte
}
