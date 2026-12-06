/**
 * Les images de départ proposées dans l'éditeur.
 *
 * Elles sont livrées avec l'application, dans `public/modeles/`, et donc
 * servies par la même origine que la page : le canvas n'est pas contaminé et
 * l'export PNG reste possible (voir `chargerImageDepuisUrl`).
 *
 * Toutes ont été redimensionnées à 1080 px de large, la largeur maximale du
 * moteur de rendu : en charger de plus grandes ne changerait rien au résultat
 * tout en alourdissant le dépôt.
 */

export type Modele = {
  /** Nom du fichier dans `public/modeles/`. */
  fichier: string
  /** Libellé affiché sous la vignette. */
  nom: string
}

export const MODELES: Modele[] = [
  { fichier: 'chat-blase.jpg', nom: 'Chat blasé' },
  { fichier: 'le-doute.jpg', nom: 'Le doute' },
  { fichier: 'la-surprise.jpg', nom: 'La surprise' },
  { fichier: 'carlin-en-jean.jpg', nom: 'Carlin en jean' },
  { fichier: 'chut.jpg', nom: 'Chut' },
  { fichier: 'chat-a-lunettes.jpg', nom: 'Chat à lunettes' },
  { fichier: 'vache-curieuse.jpg', nom: 'Vache curieuse' },
  { fichier: 'chat-chaos.jpg', nom: 'Chat et chaos' },
]

/** Chemin public d'un modèle, utilisable directement comme `src` d'image. */
export function urlModele(modele: Modele): string {
  return `${import.meta.env.BASE_URL}modeles/${modele.fichier}`
}
