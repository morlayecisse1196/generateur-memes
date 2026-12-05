export type Meme = {
  id: string
  user_id: string
  titre: string
  image_path: string
  texte_haut: string
  texte_bas: string
  police: string
  couleur: string
  taille: number
  created_at: string
}

/** Polices proposées dans l'éditeur. */
export const POLICES = [
  { valeur: 'Anton', libelle: 'Impact' },
  { valeur: 'Bebas Neue', libelle: 'Bebas Neue' },
  { valeur: 'Montserrat', libelle: 'Montserrat' },
  { valeur: 'Comic Neue', libelle: 'Comic' },
] as const

/** Couleurs proposées dans l'éditeur. */
export const COULEURS = [
  { valeur: '#FFFFFF', libelle: 'Blanc' },
  { valeur: '#000000', libelle: 'Noir' },
  { valeur: '#FACC15', libelle: 'Jaune' },
  { valeur: '#EF4444', libelle: 'Rouge' },
  { valeur: '#22C55E', libelle: 'Vert' },
  { valeur: '#3B82F6', libelle: 'Bleu' },
] as const

export const TAILLES = [24, 30, 36, 44, 54, 68] as const
