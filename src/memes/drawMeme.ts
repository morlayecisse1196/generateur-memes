/**
 * Moteur de rendu du mème.
 *
 * Un seul et même code dessine l'aperçu à l'écran et l'image exportée :
 * ce qui est vu est exactement ce qui est téléchargé.
 */

export type OptionsMeme = {
  texteHaut: string
  texteBas: string
  police: string
  couleur: string
  taille: number
}

export const OPTIONS_PAR_DEFAUT: OptionsMeme = {
  texteHaut: '',
  texteBas: '',
  police: 'Anton',
  couleur: '#FFFFFF',
  taille: 36,
}

/** Largeur maximale du rendu : au-delà, le fichier grossit sans gain visible. */
const LARGEUR_MAX = 1080

/**
 * Largeur de référence pour la taille de police.
 * La taille choisie dans l'interface est exprimée pour une image de 500 px ;
 * on la met à l'échelle de l'image réelle, sinon « 36 px » serait énorme sur
 * une vignette et minuscule sur une photo d'appareil photo.
 */
const LARGEUR_REFERENCE = 500

/** Découpe un texte en lignes qui tiennent dans `largeurMax`. */
function decouperEnLignes(
  ctx: CanvasRenderingContext2D,
  texte: string,
  largeurMax: number,
): string[] {
  const lignes: string[] = []

  for (const paragraphe of texte.split('\n')) {
    const mots = paragraphe.split(/\s+/).filter(Boolean)
    if (mots.length === 0) {
      lignes.push('')
      continue
    }

    let ligneCourante = mots[0]
    for (let i = 1; i < mots.length; i++) {
      const essai = `${ligneCourante} ${mots[i]}`
      if (ctx.measureText(essai).width <= largeurMax) {
        ligneCourante = essai
      } else {
        lignes.push(ligneCourante)
        ligneCourante = mots[i]
      }
    }
    lignes.push(ligneCourante)
  }

  return lignes
}

/** Dessine un bloc de texte, ancré en haut ou en bas du canvas. */
function dessinerBloc(
  ctx: CanvasRenderingContext2D,
  texte: string,
  ancrage: 'haut' | 'bas',
  canvas: HTMLCanvasElement,
  options: OptionsMeme,
  echelle: number,
) {
  if (!texte.trim()) return

  const taillePx = options.taille * echelle
  const marge = canvas.width * 0.04

  ctx.font = `${taillePx}px "${options.police}", Impact, sans-serif`
  ctx.textAlign = 'center'
  ctx.fillStyle = options.couleur
  ctx.strokeStyle = '#000000'
  ctx.lineWidth = Math.max(2, taillePx / 7)
  ctx.lineJoin = 'round'
  ctx.miterLimit = 2

  // Ombre portée : garde le texte lisible sur un fond clair ET sur un fond chargé.
  ctx.shadowColor = 'rgba(0, 0, 0, 0.45)'
  ctx.shadowBlur = taillePx / 8
  ctx.shadowOffsetY = taillePx / 24

  const lignes = decouperEnLignes(ctx, texte.toUpperCase(), canvas.width - marge * 2)
  const hauteurLigne = taillePx * 1.1
  const x = canvas.width / 2

  lignes.forEach((ligne, i) => {
    const y =
      ancrage === 'haut'
        ? marge + taillePx * 0.85 + i * hauteurLigne
        : canvas.height - marge - (lignes.length - 1 - i) * hauteurLigne

    // Le contour est tracé avant le remplissage : sinon il mange la moitié des lettres.
    ctx.strokeText(ligne, x, y)
    ctx.fillText(ligne, x, y)
  })

  ctx.shadowColor = 'transparent'
  ctx.shadowBlur = 0
  ctx.shadowOffsetY = 0
}

/**
 * Dessine l'image et ses textes dans le canvas fourni.
 * Le canvas est redimensionné aux dimensions du rendu final.
 */
export function dessinerMeme(
  canvas: HTMLCanvasElement,
  image: HTMLImageElement,
  options: OptionsMeme,
) {
  const ctx = canvas.getContext('2d')
  if (!ctx) return

  const ratio = Math.min(1, LARGEUR_MAX / image.naturalWidth)
  canvas.width = Math.round(image.naturalWidth * ratio)
  canvas.height = Math.round(image.naturalHeight * ratio)

  ctx.clearRect(0, 0, canvas.width, canvas.height)
  ctx.drawImage(image, 0, 0, canvas.width, canvas.height)

  const echelle = canvas.width / LARGEUR_REFERENCE
  dessinerBloc(ctx, options.texteHaut, 'haut', canvas, options, echelle)
  dessinerBloc(ctx, options.texteBas, 'bas', canvas, options, echelle)
}

/** Charge un fichier local en image utilisable par le canvas. */
export function chargerImageDepuisFichier(fichier: File): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const url = URL.createObjectURL(fichier)
    const image = new Image()
    image.onload = () => {
      URL.revokeObjectURL(url)
      resolve(image)
    }
    image.onerror = () => {
      URL.revokeObjectURL(url)
      reject(new Error("Impossible de lire cette image."))
    }
    image.src = url
  })
}

/**
 * Charge une image servie par l'application elle-même (dossier `public/`).
 *
 * L'URL doit rester sur la même origine que la page : une image venue d'un
 * autre domaine « contaminerait » le canvas, et `canvasVersBlob` échouerait
 * au moment de l'export. C'est la raison pour laquelle les modèles sont
 * livrés avec l'application plutôt que chargés depuis un service extérieur.
 */
export function chargerImageDepuisUrl(url: string): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const image = new Image()
    image.onload = () => resolve(image)
    image.onerror = () => reject(new Error("Ce modèle n'a pas pu être chargé."))
    image.src = url
  })
}

/** Exporte le canvas en PNG. */
export function canvasVersBlob(canvas: HTMLCanvasElement): Promise<Blob> {
  return new Promise((resolve, reject) => {
    canvas.toBlob(
      (blob) =>
        blob ? resolve(blob) : reject(new Error("L'export de l'image a échoué.")),
      'image/png',
    )
  })
}
