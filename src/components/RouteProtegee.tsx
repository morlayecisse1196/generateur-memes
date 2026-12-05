import { Navigate, useLocation } from 'react-router-dom'
import type { ReactNode } from 'react'
import { useAuth } from '../hooks/useAuth'
import Chargement from './Chargement'

export default function RouteProtegee({ children }: { children: ReactNode }) {
  const { utilisateur, chargement } = useAuth()
  const emplacement = useLocation()

  if (chargement) return <Chargement />

  if (!utilisateur) {
    // On mémorise la page demandée pour y revenir après connexion.
    return <Navigate to="/connexion" state={{ retour: emplacement.pathname }} replace />
  }

  return <>{children}</>
}
