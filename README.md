# Générateur de Mèmes

Application web permettant de téléverser une image, d'y ajouter du texte personnalisé, de voir
le résultat en temps réel, puis de télécharger, partager et retrouver ses créations dans une
galerie personnelle.

Mini-projet d'admission SUPINFO B.Eng.3 / M.Eng.1.

> 📄 **Dossier technique complet** — technologies, architecture détaillée, installation pas à pas
> et création d'un projet Supabase depuis zéro, migrations comprises.
> Disponible en [PDF](docs/dossier-technique.pdf) et en
> [Word](docs/dossier-technique.docx) (25 pages).
>
> Les deux formats sont produits à partir du **même contenu** : `docs/generer-dossier-technique.py`
> écrit le PDF, `docs/generer-dossier-word.py` relit ce contenu et écrit le `.docx`. Une
> correction profite donc aux deux, sans risque de divergence.

---

## Sommaire

1. [Fonctionnalités](#fonctionnalités)
2. [Technologies](#technologies)
3. [Installation rapide](#installation-rapide)
4. [Configuration de votre propre Supabase](#configuration-de-votre-propre-supabase)
5. [Scripts disponibles](#scripts-disponibles)
6. [Structure du projet](#structure-du-projet)
7. [Comment ça marche](#comment-ça-marche)
8. [Dépannage](#dépannage)

---

## Fonctionnalités

| Fonctionnalité | État | Où |
|---|:--:|---|
| Téléchargement d'images depuis l'ordinateur (clic ou glisser-déposer) | ✅ | `/editeur` |
| Ajout de texte personnalisé (haut et bas) | ✅ | `/editeur` |
| Aperçu en temps réel | ✅ | `/editeur` |
| Personnalisation : police, couleur, taille | ✅ | `/editeur` |
| Téléchargement du mème en PNG | ✅ | `/succes/:id`, `/galerie` |
| Partage sur les réseaux sociaux (Facebook, X, WhatsApp, lien) | ✅ | `/succes/:id` |
| Galerie personnelle avec suppression | ✅ | `/galerie` |
| Huit images de départ prêtes à l'emploi | ✅ | `/editeur` |
| Bouton « Inspire-moi » : légendes tirées au hasard | ✅ | `/editeur` |
| Comptes utilisateurs (inscription / connexion) | ✅ | `/connexion` |

---

## Technologies

| Rôle | Choix |
|---|---|
| Interface | React 18 + TypeScript |
| Build | Vite 6 |
| Styles | Tailwind CSS 4 |
| Routage | React Router 6 |
| Icônes | lucide-react |
| Rendu du mème | Canvas 2D natif (aucune bibliothèque) |
| Authentification, base de données, stockage | Supabase |

**Pourquoi le Canvas natif ?** Les textes du mème sont dessinés directement dans un
`<canvas>`. Le même code produit l'aperçu à l'écran et le fichier PNG exporté : ce que
l'utilisateur voit est exactement ce qu'il télécharge. Une bibliothèque comme Fabric.js ou
Konva n'apporterait rien ici tant que le texte n'est pas déplaçable à la souris.

---

## Installation rapide

### Prérequis

| Outil | Version minimale | Vérifier |
|---|---|---|
| [Node.js](https://nodejs.org) | 18 (20+ recommandé) | `node -v` |
| npm | 9 | `npm -v` |
| [Git](https://git-scm.com) | — | `git --version` |

### 1. Cloner le dépôt

```powershell
git clone https://github.com/VOTRE-COMPTE/generateur-memes.git
```

```powershell
cd generateur-memes
```

### 2. Installer les dépendances

```powershell
npm install
```

### 3. Configurer les variables d'environnement

Copiez le fichier d'exemple :

```powershell
Copy-Item .env.example .env
```

Puis ouvrez `.env` et renseignez les deux valeurs :

```ini
VITE_SUPABASE_URL=https://votre-projet.supabase.co
VITE_SUPABASE_ANON_KEY=sb_publishable_xxxxxxxxxxxxxxxx
```

> **Où trouver ces valeurs ?** Dans le tableau de bord Supabase de votre projet :
> **Project Settings → Data API**. L'URL est sous « Project URL », la clé sous
> « Publishable key » (ou « anon public »).
>
> Cette clé est **publique par conception** : elle est destinée au navigateur. La sécurité
> des données repose sur les politiques RLS définies dans `supabase/migrations/`, pas sur le
> secret de cette clé.

Si vous n'avez pas encore de projet Supabase, suivez la section suivante.

### 4. Lancer l'application

```powershell
npm run dev
```

Ouvrez http://localhost:5173 dans votre navigateur.

---

## Configuration de votre propre Supabase

Nécessaire si vous repartez de zéro sur une nouvelle machine ou un nouveau compte.

### 1. Créer le projet

1. Créez un compte sur [supabase.com](https://supabase.com) (gratuit).
2. **New project** → choisissez un nom, un mot de passe de base de données et une région
   proche de vous (`eu-central-1` pour l'Europe).
3. Attendez 1 à 2 minutes que le projet passe au vert.

### 2. Créer les tables et les politiques de sécurité

Dans le menu de gauche, ouvrez **SQL Editor → New query**, puis exécutez les deux fichiers
du dossier `supabase/migrations/` **dans l'ordre** :

1. Collez le contenu de `supabase/migrations/001_schema_initial.sql` → **Run**
2. Collez le contenu de `supabase/migrations/002_storage_bucket.sql` → **Run**

Le premier crée les tables `profiles` et `memes` avec leurs politiques RLS, ainsi que le
trigger qui crée automatiquement un profil à chaque inscription. Le second crée le bucket de
stockage `memes` et ses politiques d'accès.

### 3. Désactiver la confirmation par e-mail (recommandé en développement)

Par défaut, Supabase envoie un e-mail de confirmation à l'inscription, ce qui ralentit les
tests. Pour le désactiver : **Authentication → Sign In / Providers → Email** →
décochez **Confirm email** → **Save**.

> En production, laissez cette option activée.

### 4. Récupérer les clés

**Project Settings → Data API** → copiez « Project URL » et « Publishable key » dans votre
fichier `.env` (étape 3 de l'installation rapide).

---

## Scripts disponibles

| Commande | Effet |
|---|---|
| `npm run dev` | Lance le serveur de développement sur http://localhost:5173 |
| `npm run build` | Vérifie les types puis compile la version de production dans `dist/` |
| `npm run preview` | Sert localement le contenu de `dist/` pour tester le build |
| `npm run lint` | Vérifie les types TypeScript sans produire de fichiers |

---

## Structure du projet

```
generateur-memes/
├── docs/                        Sujet du mini-projet et maquettes
├── public/
│   ├── logo.png                 Logo SUPINFO (favicon + en-tête)
│   └── modeles/                 Huit images de départ + CREDITS.md
├── supabase/
│   └── migrations/              Scripts SQL à rejouer sur un nouveau projet
│       ├── 001_schema_initial.sql
│       └── 002_storage_bucket.sql
├── src/
│   ├── components/
│   │   ├── BoutonsPartage.tsx   Partage natif + réseaux sociaux + copie du lien
│   │   ├── ChoixModele.tsx      Grille des images de départ
│   │   ├── Chargement.tsx
│   │   ├── Entete.tsx           Barre de navigation et menu « Mon espace »
│   │   └── RouteProtegee.tsx    Redirige vers /connexion si non authentifié
│   ├── hooks/
│   │   └── useAuth.tsx          Contexte d'authentification Supabase
│   ├── lib/
│   │   ├── inspirations.ts      Légendes toutes faites du bouton « Inspire-moi »
│   │   ├── modeles.ts           Catalogue des images de départ
│   │   ├── supabase.ts          Client Supabase et URL publiques du Storage
│   │   ├── telecharger.ts       Téléchargement de blob et noms de fichiers
│   │   └── types.ts             Types et listes d'options de l'éditeur
│   ├── memes/
│   │   └── drawMeme.ts          ⭐ Moteur de rendu Canvas
│   ├── pages/
│   │   ├── Accueil.tsx
│   │   ├── Connexion.tsx
│   │   ├── Editeur.tsx          ⭐ Éditeur et aperçu temps réel
│   │   ├── Galerie.tsx
│   │   └── Succes.tsx           Téléchargement et partage
│   ├── App.tsx                  Routes
│   ├── index.css                Thème Tailwind
│   └── main.tsx                 Point d'entrée
├── .env.example
├── index.html
├── package.json
├── tsconfig.json
└── vite.config.ts
```

---

## Comment ça marche

### Le rendu du mème

`src/memes/drawMeme.ts` contient toute la logique de dessin :

1. L'image choisie est dessinée dans le canvas, redimensionnée à 1080 px de large maximum.
2. Les textes sont passés en majuscules, découpés automatiquement en lignes qui tiennent dans
   la largeur, puis tracés avec un contour noir et une ombre portée — c'est ce qui rend le
   texte lisible aussi bien sur un fond clair que sur un fond chargé.
3. La taille de police choisie dans l'interface est exprimée pour une image de référence de
   500 px de large, puis mise à l'échelle de l'image réelle. Sans cela, « 36 px » serait
   énorme sur une vignette et illisible sur une photo d'appareil photo.
4. À l'enregistrement, `canvas.toBlob()` produit le PNG final. Comme c'est le même canvas que
   l'aperçu, le résultat est identique à ce qui était affiché.

**Les polices sont des polices web** (Anton, Bebas Neue, Montserrat, Comic Neue, chargées
depuis Google Fonts). Impact, la police classique des mèmes, n'est installée ni sur Linux ni
sur Android : s'y fier produirait un rendu différent selon la machine. Anton en est
l'équivalent libre. L'éditeur attend `document.fonts.ready` avant le premier dessin, sinon le
canvas rendrait une police de repli.

### Les images de départ et le bouton « Inspire-moi »

Deux aides permettent de produire un mème sans rien préparer.

**Les images de départ** sont livrées avec l'application, dans `public/modeles/`.
Ce choix n'est pas qu'une question de commodité : une image chargée depuis un autre
domaine « contaminerait » le canvas, et l'export PNG échouerait au moment de
l'enregistrement. En les servant depuis la même origine que la page, l'export reste
possible. Elles sont redimensionnées à 1080 px, la largeur maximale du moteur de rendu :
plus grandes, elles alourdiraient le dépôt sans rien changer au résultat.

**Le bouton « Inspire-moi »** tire au hasard un duo de légendes dans la liste de
`src/lib/inspirations.ts` et remplit les deux champs. Le tirage exclut la proposition
déjà affichée, sans quoi un clic sur deux semblerait sans effet. Les textes sont
volontairement génériques : une légende qui ne décrit pas l'image fonctionne avec
n'importe quel modèle, et l'utilisateur garde la main pour la retoucher.

L'origine et la licence de chaque image sont documentées dans
[`public/modeles/CREDITS.md`](public/modeles/CREDITS.md).

### La sécurité des données

Les politiques RLS sont le cœur du modèle de sécurité :

- **Table `memes`** : les quatre opérations (lecture, création, modification, suppression)
  sont conditionnées à `auth.uid() = user_id`. Un utilisateur ne peut donc ni lister, ni
  modifier, ni supprimer les mèmes d'un autre, même en appelant l'API directement.
- **Storage** : lecture de la table, écriture et suppression ne sont autorisées que dans le
  dossier `{user_id}/`, vérifié côté serveur par
  `storage.foldername(name)[1] = auth.uid()::text`. La politique `select` est indispensable :
  sans elle, `storage.remove()` ne retrouve pas l'objet à supprimer et le fichier reste
  orphelin dans le bucket alors que la ligne a disparu de la base.
- **Lecture des images** : le bucket est public en lecture. C'est un choix assumé — un lien
  partagé sur un réseau social doit pouvoir s'ouvrir sans compte. La confidentialité de la
  galerie reste assurée par la RLS : sans la ligne correspondante en base, personne ne peut
  deviner le chemin d'un fichier (un UUID dans un dossier UUID).

### Le partage

Deux niveaux, choisis automatiquement :

- **Sur mobile**, `navigator.share()` envoie directement le fichier image dans l'application
  choisie par l'utilisateur.
- **Sur ordinateur**, des liens d'intention ouvrent Facebook, X ou WhatsApp avec l'URL
  publique du mème pré-remplie, et un bouton copie le lien dans le presse-papiers.

---

## Dépannage

**`Variables d'environnement manquantes` au démarrage**
Le fichier `.env` est absent ou incomplet. Reprenez l'étape 3 de l'installation. Après avoir
modifié `.env`, **redémarrez `npm run dev`** : Vite ne relit pas ce fichier à chaud.

**L'inscription réussit mais rien ne se passe**
La confirmation par e-mail est activée sur votre projet Supabase. Soit vous confirmez
l'adresse depuis votre boîte mail, soit vous désactivez l'option (voir la section
« Configuration de votre propre Supabase », étape 3).

**`new row violates row-level security policy` à l'enregistrement**
Les migrations SQL n'ont pas été exécutées, ou seulement en partie. Rejouez les deux fichiers
de `supabase/migrations/` dans l'ordre.

**La galerie reste vide alors que des mèmes ont été créés**
Vous n'êtes pas connecté avec le même compte. La RLS ne retourne que vos propres lignes.

**Les textes du mème s'affichent dans une police différente de celle choisie**
Les polices Google Fonts n'ont pas pu être chargées (pas de connexion). L'application retombe
sur une police système. Rechargez la page une fois en ligne.

**`npm install` échoue ou s'éternise**
Videz le cache puis réessayez :

```powershell
npm cache clean --force
```

```powershell
npm install
```
