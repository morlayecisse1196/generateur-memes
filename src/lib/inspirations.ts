/**
 * Duos de légendes prêts à l'emploi, pour le bouton « Inspire-moi ».
 *
 * Le but n'est pas d'écrire le mème à la place de l'utilisateur, mais de lui
 * éviter la page blanche : il tire une proposition, puis la retouche.
 *
 * Les textes sont écrits en minuscules et mis en majuscules à l'affichage par
 * `dessinerMeme`, comme le reste de l'éditeur. Ils sont volontairement
 * génériques : une légende qui ne dépend pas de l'image fonctionne avec
 * n'importe quel modèle.
 */

export type Inspiration = {
  haut: string
  bas: string
}

export const INSPIRATIONS: Inspiration[] = [
  // Formats de mèmes classiques
  { haut: 'personne :', bas: 'absolument personne :' },
  { haut: 'ce que je devrais faire', bas: 'ce que je fais' },
  { haut: 'ça va bien se passer', bas: 'ça ne va pas bien se passer' },
  { haut: 'je gère la situation', bas: 'je ne gère rien du tout' },
  { haut: 'moi qui pensais', bas: 'avoir tout compris' },
  { haut: 'tout le monde : calme-toi', bas: 'moi, parfaitement calme :' },
  { haut: 'le plan', bas: 'la réalité' },
  { haut: 'ce que j’ai promis', bas: 'ce que j’ai livré' },
  { haut: 'première tentative', bas: 'quarante-septième tentative' },

  // Vie étudiante
  { haut: 'le projet est pour dans un mois', bas: 'le projet est pour demain' },
  { haut: 'moi expliquant mon projet', bas: 'le jury :' },
  { haut: 'j’ai révisé toute la nuit', bas: 'le sujet :' },
  { haut: 'le cours en amphi', bas: 'le cours la veille de l’examen' },
  { haut: 'quand le prof dit', bas: '« ce sera très simple »' },
  { haut: 'moi : je commence tôt cette fois', bas: 'moi, la veille à 3 h :' },
  { haut: 'la soutenance dans deux jours', bas: 'moi, parfaitement serein :' },

  // Développement
  { haut: 'ça marchait hier', bas: 'je n’ai rien touché' },
  { haut: 'ça compile', bas: 'personne ne sait pourquoi' },
  { haut: 'une dernière ligne', bas: 'et au lit' },
  { haut: 'ça marche sur ma machine', bas: 'alors c’est ton problème' },
  { haut: 'j’ai corrigé le bug', bas: 'j’ai créé trois bugs' },
  { haut: 'le code que j’ai écrit', bas: 'le code que je comprends' },
  { haut: 'moi relisant mon code', bas: 'd’il y a deux semaines' },
  { haut: 'j’ai trouvé la solution', bas: 'sur un forum de 2011' },

  // Quotidien
  { haut: 'le lundi matin', bas: 'résumé en une image' },
  { haut: 'moi : je vais me coucher tôt', bas: 'moi, à 3 h du matin :' },
  { haut: 'toujours pas prêt', bas: 'mais déjà en retard' },
  { haut: 'je pars dans cinq minutes', bas: 'quarante-cinq minutes plus tard' },
  { haut: 'quand on te dit', bas: '« fais comme chez toi »' },
  { haut: 'moi, loin de tout', bas: 'mon téléphone : 47 notifications' },
  { haut: 'la dernière part', bas: 'et six personnes autour' },
  { haut: 'moi : je mange équilibré', bas: 'moi, devant le frigo à minuit :' },
]

/**
 * Tire une inspiration au hasard, différente de celle déjà affichée.
 *
 * Sans cette précaution, un clic sur deux retomberait de temps en temps sur la
 * même proposition et le bouton semblerait cassé.
 */
export function inspirationAuHasard(precedente?: Inspiration): Inspiration {
  const choix = precedente
    ? INSPIRATIONS.filter((i) => i !== precedente)
    : INSPIRATIONS
  return choix[Math.floor(Math.random() * choix.length)]
}
