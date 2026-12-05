import { Route, Routes } from 'react-router-dom'
import Entete from './components/Entete'
import RouteProtegee from './components/RouteProtegee'
import Accueil from './pages/Accueil'
import Connexion from './pages/Connexion'
import Editeur from './pages/Editeur'
import Succes from './pages/Succes'
import Galerie from './pages/Galerie'

export default function App() {
  return (
    <div className="flex min-h-full flex-col">
      <Entete />
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<Accueil />} />
          <Route path="/connexion" element={<Connexion />} />
          <Route
            path="/editeur"
            element={
              <RouteProtegee>
                <Editeur />
              </RouteProtegee>
            }
          />
          <Route
            path="/succes/:id"
            element={
              <RouteProtegee>
                <Succes />
              </RouteProtegee>
            }
          />
          <Route
            path="/galerie"
            element={
              <RouteProtegee>
                <Galerie />
              </RouteProtegee>
            }
          />
          <Route
            path="*"
            element={
              <p className="py-24 text-center text-slate-500">Page introuvable.</p>
            }
          />
        </Routes>
      </main>
      <footer className="border-t border-slate-200 bg-white py-6 text-center text-xs text-slate-400">
        Générateur de mèmes — mini-projet d'admission SUPINFO B.Eng.3 / M.Eng.1
      </footer>
    </div>
  )
}
