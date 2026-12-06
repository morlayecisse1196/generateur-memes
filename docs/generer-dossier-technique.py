# -*- coding: utf-8 -*-
"""Génère le dossier technique PDF du Générateur de mèmes."""

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.graphics.shapes import Drawing, Polygon, Rect
from reportlab.platypus import (
    BaseDocTemplate, Frame, Image, KeepTogether, NextPageTemplate, PageBreak,
    PageTemplate, Paragraph, Preformatted, Spacer, Table, TableStyle,
)
import os

# --------------------------------------------------------------------------
# Palette, reprise de l'application
# --------------------------------------------------------------------------
BLEU = colors.HexColor('#1D4ED8')
BLEU_SOMBRE = colors.HexColor('#15256B')
BLEU_CLAIR = colors.HexColor('#EFF5FF')
BLEU_MOYEN = colors.HexColor('#DBE7FE')
GRIS = colors.HexColor('#475569')
GRIS_CLAIR = colors.HexColor('#F1F5F9')
GRIS_BORD = colors.HexColor('#CBD5E1')
ENCRE = colors.HexColor('#0F172A')
VERT = colors.HexColor('#15803D')
ROUGE = colors.HexColor('#B91C1C')
AMBRE = colors.HexColor('#B45309')

RACINE = r'C:\Users\USER\Desktop\MEMES'
LOGO = os.path.join(RACINE, 'public', 'logo.png')
SORTIE = os.path.join(RACINE, 'docs', 'dossier-technique.pdf')

LARGEUR_UTILE = A4[0] - 4 * cm

# --------------------------------------------------------------------------
# Styles
# --------------------------------------------------------------------------
base = getSampleStyleSheet()

S = {}
S['corps'] = ParagraphStyle(
    'corps', parent=base['Normal'], fontName='Helvetica', fontSize=9.5,
    leading=14.5, alignment=TA_JUSTIFY, textColor=ENCRE, spaceAfter=7,
)
S['corps_g'] = ParagraphStyle('corps_g', parent=S['corps'], alignment=TA_LEFT)
S['puce'] = ParagraphStyle(
    'puce', parent=S['corps'], leftIndent=14, bulletIndent=3, spaceAfter=4,
)
S['h1'] = ParagraphStyle(
    'h1', parent=base['Heading1'], fontName='Helvetica-Bold', fontSize=19,
    leading=23, textColor=BLEU_SOMBRE, spaceBefore=0, spaceAfter=3,
)
S['h2'] = ParagraphStyle(
    'h2', parent=base['Heading2'], fontName='Helvetica-Bold', fontSize=13,
    leading=17, textColor=BLEU, spaceBefore=16, spaceAfter=6,
)
S['h3'] = ParagraphStyle(
    'h3', parent=base['Heading3'], fontName='Helvetica-Bold', fontSize=10.5,
    leading=14, textColor=ENCRE, spaceBefore=11, spaceAfter=4,
)
S['code'] = ParagraphStyle(
    'code', parent=base['Code'], fontName='Courier', fontSize=7.8, leading=10.6,
    textColor=colors.HexColor('#1E293B'), backColor=GRIS_CLAIR,
    borderPadding=7, leftIndent=0, spaceAfter=9, spaceBefore=2,
)
S['legende'] = ParagraphStyle(
    'legende', parent=S['corps'], fontSize=8, leading=11, textColor=GRIS,
    alignment=TA_CENTER, spaceBefore=3, spaceAfter=10,
)
S['cellule'] = ParagraphStyle(
    'cellule', parent=S['corps'], fontSize=8.3, leading=11.5,
    alignment=TA_LEFT, spaceAfter=0,
)
S['cellule_t'] = ParagraphStyle(
    'cellule_t', parent=S['cellule'], fontName='Helvetica-Bold',
    textColor=colors.white,
)
S['cellule_c'] = ParagraphStyle(
    'cellule_c', parent=S['cellule'], fontName='Courier', fontSize=7.4,
    leading=10.5,
)
S['boite'] = ParagraphStyle(
    'boite', parent=S['corps'], fontSize=8.6, leading=12, alignment=TA_CENTER,
    spaceAfter=0,
)
S['boite_t'] = ParagraphStyle(
    'boite_t', parent=S['boite'], fontName='Helvetica-Bold', fontSize=9,
)
S['couv_titre'] = ParagraphStyle(
    'couv_titre', parent=base['Title'], fontName='Helvetica-Bold', fontSize=34,
    leading=40, textColor=colors.white, alignment=TA_LEFT, spaceAfter=0,
)
S['couv_sous'] = ParagraphStyle(
    'couv_sous', parent=base['Normal'], fontName='Helvetica', fontSize=13,
    leading=19, textColor=colors.HexColor('#C7D9FF'), alignment=TA_LEFT,
)
S['couv_meta'] = ParagraphStyle(
    'couv_meta', parent=base['Normal'], fontName='Helvetica', fontSize=9.5,
    leading=15, textColor=colors.white, alignment=TA_LEFT,
)
S['toc1'] = ParagraphStyle(
    'toc1', parent=S['corps'], fontName='Helvetica-Bold', fontSize=10,
    leading=15, spaceAfter=1, alignment=TA_LEFT, textColor=BLEU_SOMBRE,
)
S['toc2'] = ParagraphStyle(
    'toc2', parent=S['corps'], fontSize=9, leading=13.5, leftIndent=16,
    spaceAfter=0, alignment=TA_LEFT, textColor=GRIS,
)


def e(t):
    """Échappe le texte pour le mini-XML de ReportLab."""
    return (t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))


def p(t, style='corps'):
    return Paragraph(t, S[style])


def puce(t):
    return Paragraph(t, S['puce'], bulletText='\u2022')


def code(t):
    return Preformatted(t.strip('\n'), S['code'])


def titre1(numero, texte):
    """Titre de niveau 1, avec son filet coloré."""
    t = Table(
        [[Paragraph(f'<font color="#1D4ED8">{numero}</font>&nbsp;&nbsp;{texte}', S['h1'])]],
        colWidths=[LARGEUR_UTILE],
    )
    t.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (-1, -1), 2, BLEU),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    return [t, Spacer(1, 12)]


def tableau(entetes, lignes, largeurs, styles_colonnes=None, taille_entete=8.3):
    """Construit un tableau lisible : en-tête bleu, lignes alternées."""
    styles_colonnes = styles_colonnes or ['cellule'] * len(entetes)
    donnees = [[Paragraph(h, S['cellule_t']) for h in entetes]]
    for ligne in lignes:
        donnees.append([
            Paragraph(c, S[styles_colonnes[i]]) if not isinstance(c, Paragraph) else c
            for i, c in enumerate(ligne)
        ])

    t = Table(donnees, colWidths=largeurs, repeatRows=1, hAlign='LEFT')
    style = [
        ('BACKGROUND', (0, 0), (-1, 0), BLEU),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('GRID', (0, 0), (-1, -1), 0.4, GRIS_BORD),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]
    for i in range(1, len(donnees)):
        if i % 2 == 0:
            style.append(('BACKGROUND', (0, i), (-1, i), GRIS_CLAIR))
    t.setStyle(TableStyle(style))
    return t


def encadre(titre, texte, couleur=AMBRE, fond=colors.HexColor('#FFFBEB')):
    """Encadré d'avertissement ou de note."""
    contenu = [
        Paragraph(f'<b>{titre}</b>', ParagraphStyle(
            'enc_t', parent=S['corps'], textColor=couleur, fontSize=9,
            spaceAfter=3, alignment=TA_LEFT)),
        Paragraph(texte, ParagraphStyle(
            'enc_c', parent=S['corps'], fontSize=8.8, leading=13, spaceAfter=0)),
    ]
    t = Table([[contenu]], colWidths=[LARGEUR_UTILE])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), fond),
        ('LINEBEFORE', (0, 0), (0, -1), 3, couleur),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    return [Spacer(1, 4), t, Spacer(1, 10)]


def boite(texte, sous=None, fond=BLEU_CLAIR, bord=BLEU, largeur=None,
          couleur_texte=None, couleur_sous=None):
    """Une boîte de schéma."""
    lignes = [[Paragraph(texte, ParagraphStyle(
        'bx', parent=S['boite_t'],
        textColor=couleur_texte or BLEU_SOMBRE))]]
    if sous:
        lignes.append([Paragraph(sous, ParagraphStyle(
            'bxs', parent=S['boite'],
            textColor=couleur_sous or ENCRE))])
    t = Table(lignes, colWidths=[largeur or 5 * cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), fond),
        ('BOX', (0, 0), (-1, -1), 1, bord),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    return t


def rangee(boites, largeur_totale=16.0 * cm):
    """Aligne plusieurs boites cote a cote, l'espacement venant du padding."""
    t = Table([boites], colWidths=[largeur_totale / len(boites)] * len(boites))
    t.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('LEFTPADDING', (0, 0), (-1, -1), 2),
        ('RIGHTPADDING', (0, 0), (-1, -1), 2),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    return t


def fleche(texte=''):
    """Fleche vers le bas, dessinee en vectoriel : les polices standard de
    ReportLab (WinAnsi) ne contiennent pas le glyphe U+2193."""
    d = Drawing(1.2 * cm, 0.95 * cm)
    d.add(Rect(0.5 * cm, 0.33 * cm, 0.12 * cm, 0.6 * cm,
               fillColor=BLEU, strokeColor=None))
    d.add(Polygon([0.33 * cm, 0.36 * cm,
                   0.79 * cm, 0.36 * cm,
                   0.56 * cm, 0.02 * cm],
                  fillColor=BLEU, strokeColor=None))
    t = Table([[d], [Paragraph(
        f'<font size="7.5" color="#475569">{texte}</font>',
        ParagraphStyle('fl', parent=S['boite'], spaceBefore=0, spaceAfter=0))]]
        if texte else [[d]], colWidths=[16.0 * cm])
    t.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    return t


# --------------------------------------------------------------------------
# Gabarits de page
# --------------------------------------------------------------------------
TITRE_DOC = 'Générateur de mèmes — Dossier technique'


def fond_couverture(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(BLEU_SOMBRE)
    canvas.rect(0, 0, A4[0], A4[1], stroke=0, fill=1)
    canvas.setFillColor(BLEU)
    canvas.circle(A4[0] + 1 * cm, A4[1] - 2 * cm, 6.5 * cm, stroke=0, fill=1)
    canvas.setFillColor(colors.HexColor('#2563EB'))
    canvas.circle(-1.5 * cm, 4 * cm, 5 * cm, stroke=0, fill=1)
    canvas.setFillColor(colors.white)
    canvas.rect(0, 0, A4[0], 1.2 * cm, stroke=0, fill=1)
    canvas.restoreState()


def deco_page(canvas, doc):
    canvas.saveState()
    # Bandeau de titre
    canvas.setFillColor(BLEU_SOMBRE)
    canvas.rect(0, A4[1] - 1.25 * cm, A4[0], 1.25 * cm, stroke=0, fill=1)
    canvas.setFont('Helvetica', 7.5)
    canvas.setFillColor(colors.HexColor('#C7D9FF'))
    canvas.drawString(2 * cm, A4[1] - 0.82 * cm, TITRE_DOC)
    canvas.drawRightString(A4[0] - 2 * cm, A4[1] - 0.82 * cm, 'SUPINFO B.Eng.3 / M.Eng.1')
    # Pied de page
    canvas.setStrokeColor(GRIS_BORD)
    canvas.setLineWidth(0.4)
    canvas.line(2 * cm, 1.45 * cm, A4[0] - 2 * cm, 1.45 * cm)
    canvas.setFont('Helvetica', 7.5)
    canvas.setFillColor(GRIS)
    canvas.drawString(2 * cm, 1.05 * cm, 'github.com/morlayecisse1196/generateur-memes')
    canvas.setFont('Helvetica-Bold', 8.5)
    canvas.setFillColor(BLEU)
    canvas.drawRightString(A4[0] - 2 * cm, 1.02 * cm, str(canvas.getPageNumber() - 1))
    canvas.restoreState()


doc = BaseDocTemplate(
    SORTIE, pagesize=A4,
    leftMargin=2 * cm, rightMargin=2 * cm,
    topMargin=2 * cm, bottomMargin=2 * cm,
    title=TITRE_DOC, author='Morlaye Cissé',
    subject='Mini-projet d\u2019admission SUPINFO — Générateur de mèmes',
)
cadre_couv = Frame(2 * cm, 2 * cm, LARGEUR_UTILE, A4[1] - 4 * cm, id='couv',
                   leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
cadre_std = Frame(2 * cm, 1.8 * cm, LARGEUR_UTILE, A4[1] - 4.1 * cm, id='std',
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([
    PageTemplate(id='couverture', frames=[cadre_couv], onPage=fond_couverture),
    PageTemplate(id='standard', frames=[cadre_std], onPage=deco_page),
])

H = []  # l'histoire

# ==========================================================================
# COUVERTURE
# ==========================================================================
H.append(Spacer(1, 1.2 * cm))
if os.path.exists(LOGO):
    # Le logo SUPINFO est violet sur fond transparent : pose tel quel sur le
    # bleu nuit de la couverture, il serait illisible. On le pose donc sur
    # une pastille blanche.
    img = Image(LOGO, width=2.1 * cm, height=2.1 * cm)
    pastille = Table([[img]], colWidths=[2.9 * cm], rowHeights=[2.9 * cm],
                     hAlign='LEFT')
    pastille.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    H.append(pastille)
H.append(Spacer(1, 2.6 * cm))
H.append(p('Générateur<br/>de mèmes', 'couv_titre'))
H.append(Spacer(1, 0.5 * cm))
H.append(p('Dossier technique complet', 'couv_sous'))
H.append(p('Technologies, architecture, installation et migrations', 'couv_sous'))
H.append(Spacer(1, 3.2 * cm))

meta = Table([
    [Paragraph('<b>Projet</b>', S['couv_meta']),
     Paragraph('Mini-projet d\u2019admission B.Eng.3 / M.Eng.1', S['couv_meta'])],
    [Paragraph('<b>Auteur</b>', S['couv_meta']),
     Paragraph('Morlaye Cissé', S['couv_meta'])],
    [Paragraph('<b>Dépôt</b>', S['couv_meta']),
     Paragraph('github.com/morlayecisse1196/generateur-memes', S['couv_meta'])],
    [Paragraph('<b>Date</b>', S['couv_meta']),
     Paragraph('5 décembre 2026', S['couv_meta'])],
    [Paragraph('<b>Version</b>', S['couv_meta']),
     Paragraph('1.0', S['couv_meta'])],
], colWidths=[3 * cm, LARGEUR_UTILE - 3 * cm])
meta.setStyle(TableStyle([
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('LEFTPADDING', (0, 0), (-1, -1), 0),
    ('TOPPADDING', (0, 0), (-1, -1), 2),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ('LINEBEFORE', (0, 0), (0, -1), 2, BLEU),
    ('LEFTPADDING', (0, 0), (0, -1), 10),
]))
H.append(meta)

H.append(NextPageTemplate('standard'))
H.append(PageBreak())

# ==========================================================================
# SOMMAIRE
# ==========================================================================
H += titre1('', 'Sommaire')

SOMMAIRE = [
    ('1', 'Présentation du projet', [
        '1.1  Le cahier des charges',
        '1.2  Les fonctionnalités livrées',
        '1.3  Ce que le projet ne fait pas, et pourquoi',
    ]),
    ('2', 'Technologies utilisées', [
        '2.1  Vue d\u2019ensemble',
        '2.2  Le front-end',
        '2.3  Pourquoi le Canvas natif plutôt qu\u2019une bibliothèque',
        '2.4  Supabase : les quatre services utilisés',
        '2.5  Le piège des polices',
    ]),
    ('3', 'Architecture du système', [
        '3.1  Vue d\u2019ensemble',
        '3.2  Arborescence du projet',
        '3.3  Le parcours « créer un mème », étape par étape',
        '3.4  Le modèle de données',
        '3.5  Le modèle de sécurité : la RLS',
        '3.6  Le moteur de rendu en détail',
        '3.7  Routage et authentification',
        '3.8  Les images de départ et le bouton « Inspire-moi »',
    ]),
    ('4', 'Installer le projet sur une autre machine', [
        '4.1  Prérequis',
        '4.2  Récupérer le code',
        '4.3  Installer les dépendances',
        '4.4  Configurer les variables d\u2019environnement',
        '4.5  Lancer l\u2019application',
        '4.6  Construire la version de production',
    ]),
    ('5', 'Créer un projet Supabase depuis zéro', [
        '5.1  Créer le compte et le projet',
        '5.2  Migration 1 : tables, index, RLS et trigger',
        '5.3  Migration 2 : bucket de stockage et ses politiques',
        '5.4  Désactiver la confirmation par e-mail',
        '5.5  Récupérer l\u2019URL et la clé publique',
        '5.6  Vérifier que tout est en place',
    ]),
    ('6', 'Tests et validation', [
        '6.1  Ce qui a été vérifié',
        '6.2  Un bug trouvé en testant',
    ]),
    ('7', 'Dépannage', []),
    ('8', 'Déploiement en ligne', []),
    ('9', 'Pistes d\u2019évolution', []),
    ('A', 'Annexe : scripts SQL complets', []),
]

for num, titre, sous in SOMMAIRE:
    H.append(Paragraph(f'{num}.&nbsp;&nbsp;{titre}' if num else titre, S['toc1']))
    for s in sous:
        H.append(Paragraph(s, S['toc2']))
    H.append(Spacer(1, 5))

H.append(PageBreak())

# ==========================================================================
# 1. PRÉSENTATION
# ==========================================================================
H += titre1('1', 'Présentation du projet')

H.append(p(
    "Le Générateur de mèmes est une application web qui permet à un utilisateur de "
    "téléverser une image depuis son ordinateur, d\u2019y superposer du texte personnalisé, "
    "de voir le résultat se mettre à jour en temps réel, puis de télécharger le mème "
    "obtenu, de le partager sur les réseaux sociaux et de le retrouver dans une galerie "
    "personnelle."))

H.append(p(
    "L\u2019application est entièrement côté client pour la partie créative : le mème est "
    "fabriqué dans le navigateur, sans aucun traitement d\u2019image sur un serveur. "
    "Supabase n\u2019intervient que pour trois choses : savoir qui est l\u2019utilisateur, "
    "stocker les images produites, et mémoriser la liste des créations de chacun."))

H.append(Paragraph('1.1  Le cahier des charges', S['h2']))
H.append(p(
    "Le sujet impose cinq fonctionnalités. Elles sont reprises ici telles quelles, "
    "avec l\u2019endroit où chacune est implémentée."))

H.append(tableau(
    ['Fonctionnalité imposée', 'Implémentation', 'Fichier principal'],
    [
        ['Téléchargement d\u2019images depuis l\u2019ordinateur',
         'Clic ou glisser-déposer, validation du type MIME et de la taille (10 Mo)',
         'src/pages/Editeur.tsx'],
        ['Ajout de texte personnalisé',
         'Deux champs, haut et bas, avec choix de police, couleur et taille',
         'src/pages/Editeur.tsx'],
        ['Aperçu en temps réel',
         'Le canvas est redessiné à chaque frappe, sans bouton à actionner',
         'src/memes/drawMeme.ts'],
        ['Téléchargement et partage',
         'Export PNG, partage natif sur mobile, Facebook / X / WhatsApp sur ordinateur',
         'src/components/BoutonsPartage.tsx'],
        ['Galerie des mèmes créés',
         'Grille personnelle, téléchargement et suppression unitaire ou globale',
         'src/pages/Galerie.tsx'],
    ],
    [5.1 * cm, 6.6 * cm, 5.3 * cm],
    ['cellule', 'cellule', 'cellule_c'],
))

H.append(Spacer(1, 10))
H.append(Paragraph('1.2  Les fonctionnalités livrées', S['h2']))
H.append(p(
    "Au-delà du minimum demandé, la maquette fournie faisait apparaître un espace "
    "utilisateur et une galerie personnelle. Ces éléments impliquent des comptes, "
    "donc une authentification et une isolation stricte des données. Ils ont été "
    "implémentés."))

H.append(tableau(
    ['Ajout', 'Pourquoi'],
    [
        ['Comptes utilisateurs (inscription, connexion, déconnexion)',
         'La maquette montre un bouton « Mon espace » et une galerie intitulée « Ma Galerie » : '
         'sans compte, la notion de « mes » mèmes n\u2019a pas de sens.'],
        ['Isolation des données par Row Level Security',
         'Une galerie personnelle qui laisserait voir les mèmes des autres serait une faille, '
         'pas une fonctionnalité. La vérification est faite par la base, pas par l\u2019interface.'],
        ['Titre de mème',
         'Sans titre, une galerie de vingt images devient inexploitable.'],
        ['Nettoyage du stockage à la suppression',
         'Supprimer une ligne sans supprimer le fichier laisse grossir le bucket indéfiniment.'],
        ['Huit images de départ',
         'Sans image sous la main, l\u2019application ne se teste pas. Huit images livrées '
         'avec le projet permettent de produire un mème immédiatement, démonstration comprise.'],
        ['Bouton « Inspire-moi »',
         'La vraie difficulté pour l\u2019utilisateur est le texte, pas l\u2019outil. Un '
         'tirage au sort dans une liste de légendes écrites à la main lève la page blanche.'],
    ],
    [6.0 * cm, 11.0 * cm],
))

H.append(Spacer(1, 10))
H.append(Paragraph('1.3  Ce que le projet ne fait pas, et pourquoi', S['h2']))
H.append(puce(
    "<b>Pas de texte déplaçable à la souris.</b> La maquette décrit un texte en haut et un "
    "texte en bas, position fixe. Permettre de déplacer, tourner ou empiler des blocs "
    "imposerait une bibliothèque de scène graphique (Konva, Fabric.js), soit environ "
    "300 Ko de dépendances et une gestion d\u2019état nettement plus lourde, pour une "
    "fonctionnalité que le sujet ne demande pas."))
H.append(puce(
    "<b>Pas de galerie publique.</b> Chaque utilisateur ne voit que ses créations. Une "
    "galerie publique exigerait une modération des contenus, ce qui sort du périmètre."))
H.append(puce(
    "<b>Pas d\u2019intelligence artificielle.</b> Le sujet n\u2019en demande pas, et "
    "l\u2019aide à la rédaction est assurée autrement : le bouton « Inspire-moi » puise dans "
    "une liste de légendes écrites à la main (section 3.8). Le résultat est immédiat, ne "
    "dépend d\u2019aucun service extérieur et ne peut produire aucun contenu inapproprié, "
    "puisque les textes viennent d\u2019une liste fermée. Un modèle de vision embarqué a été "
    "évalué puis écarté : plusieurs centaines de méga-octets à télécharger chez "
    "l\u2019utilisateur, pour une légende de moins bonne qualité."))

H.append(PageBreak())

# ==========================================================================
# 2. TECHNOLOGIES
# ==========================================================================
H += titre1('2', 'Technologies utilisées')

H.append(Paragraph('2.1  Vue d\u2019ensemble', S['h2']))
H.append(tableau(
    ['Rôle', 'Technologie', 'Version', 'Justification du choix'],
    [
        ['Interface', 'React', '18.3',
         'Standard du marché, modèle de composants adapté à une interface qui se '
         'redessine à chaque frappe.'],
        ['Typage', 'TypeScript', '5.6',
         'Les erreurs de structure sont détectées à la compilation, pas chez '
         'l\u2019utilisateur. Le build échoue si un type ne colle pas.'],
        ['Outil de build', 'Vite', '6.4',
         'Démarrage quasi instantané, rechargement à chaud, build de production '
         'optimisé. Plus léger que Next.js, inutile ici faute de rendu serveur.'],
        ['Styles', 'Tailwind CSS', '4.1',
         'Permet de reproduire fidèlement la maquette sans écrire de feuille de style '
         'séparée. Le CSS final ne contient que les classes réellement employées (25 Ko).'],
        ['Navigation', 'React Router', '6.28',
         'Routage côté client, avec protection des pages réservées aux connectés.'],
        ['Icônes', 'lucide-react', '0.511',
         'Jeu d\u2019icônes cohérent, importé à la demande.'],
        ['Rendu du mème', 'Canvas 2D natif', '\u2014',
         'API native du navigateur. Aucune dépendance. Voir section 2.3.'],
        ['Authentification', 'Supabase Auth', '\u2014',
         'Gestion complète des comptes, des sessions et du rafraîchissement des jetons.'],
        ['Base de données', 'PostgreSQL 17', '\u2014',
         'Fourni par Supabase. La sécurité est exprimée en SQL, dans la base.'],
        ['Stockage de fichiers', 'Supabase Storage', '\u2014',
         'Compatible S3, avec politiques d\u2019accès par dossier utilisateur.'],
    ],
    [2.3 * cm, 2.9 * cm, 1.5 * cm, 10.3 * cm],
))

H.append(Spacer(1, 12))
H.append(Paragraph('2.2  Le front-end', S['h2']))
H.append(p(
    "L\u2019application est une <i>single page application</i> : un seul fichier HTML est "
    "servi, et React remplace le contenu de la page selon l\u2019URL. Le build de production "
    "produit trois fichiers seulement."))
H.append(code("""
dist/index.html                  1,19 Ko   (gzip :   0,66 Ko)
dist/assets/index-[hash].css    25,26 Ko   (gzip :   5,46 Ko)
dist/assets/index-[hash].js    438,09 Ko   (gzip : 125,36 Ko)
"""))
H.append(p(
    "125 Ko compressés pour l\u2019ensemble de l\u2019application, bibliothèques comprises. "
    "C\u2019est l\u2019ordre de grandeur d\u2019une seule photographie de téléphone.", 'corps_g'))

H.append(Paragraph('2.3  Pourquoi le Canvas natif plutôt qu\u2019une bibliothèque', S['h2']))
H.append(p(
    "C\u2019est le choix structurant du projet. Le mème est dessiné dans un élément "
    "<font face=\"Courier\">&lt;canvas&gt;</font> par un code écrit à la main, long d\u2019environ "
    "cent cinquante lignes, et non par une bibliothèque de manipulation graphique."))
H.append(p("Trois raisons :"))
H.append(puce(
    "<b>Le WYSIWYG est garanti par construction.</b> Le canvas affiché à l\u2019écran est "
    "exactement celui qui est exporté en PNG. Il n\u2019existe pas deux chemins de rendu "
    "susceptibles de diverger : l\u2019utilisateur télécharge littéralement ce qu\u2019il voit."))
H.append(puce(
    "<b>Le poids.</b> Konva pèse environ 300 Ko, Fabric.js davantage. Pour deux blocs de "
    "texte à position fixe, ce coût n\u2019achète rien."))
H.append(puce(
    "<b>La maîtrise.</b> Le contour du texte, l\u2019ombre portée, le découpage automatique "
    "des lignes et la mise à l\u2019échelle de la police sont des comportements précis, "
    "plus simples à écrire directement qu\u2019à obtenir par configuration."))
H += encadre(
    'Quand ce choix deviendrait mauvais',
    'Si le projet évoluait vers des blocs de texte déplaçables à la souris, redimensionnables '
    'ou superposables, écrire soi-même la gestion des sélections, des poignées et des '
    'collisions reviendrait à réécrire Konva, en moins bien. Le bon moment pour changer de '
    'technologie est celui où la fonctionnalité l\u2019exige, pas avant.')

H.append(Spacer(1, 6))
H.append(Paragraph('2.4  Supabase : les quatre services utilisés', S['h2']))
H.append(tableau(
    ['Service', 'Usage dans le projet'],
    [
        ['Auth',
         'Inscription et connexion par e-mail et mot de passe. Fournit un jeton JWT qui '
         'contient l\u2019identifiant de l\u2019utilisateur. Ce jeton est envoyé automatiquement '
         'à chaque requête par la bibliothèque cliente.'],
        ['PostgreSQL',
         'Deux tables : <font face="Courier">profiles</font> et <font face="Courier">memes</font>. '
         'C\u2019est aussi là que vit la sécurité, sous forme de politiques Row Level Security.'],
        ['Storage',
         'Un bucket <font face="Courier">memes</font>. Chaque fichier est rangé dans un dossier '
         'portant l\u2019identifiant de son propriétaire : <font face="Courier">{user_id}/{uuid}.png</font>.'],
        ['API REST auto-générée',
         'Supabase expose automatiquement les tables en REST. Aucun serveur applicatif '
         'n\u2019a été écrit : le navigateur parle directement à la base, et c\u2019est la RLS '
         'qui garantit qu\u2019il ne voit que ce qui le concerne.'],
    ],
    [3.2 * cm, 13.8 * cm],
))

H.append(Spacer(1, 10))
H.append(Paragraph('2.5  Le piège des polices', S['h2']))
H.append(p(
    "Impact est la police historique du mème. Elle est installée d\u2019office sur Windows "
    "et sur macOS, mais <b>absente de Linux et d\u2019Android</b>. Écrire simplement "
    "<font face=\"Courier\">font-family: Impact</font> dans le code du canvas produirait donc "
    "un mème parfait sur la machine de développement et un mème au rendu différent chez "
    "le correcteur, sans le moindre message d\u2019erreur."))
H.append(p(
    "La solution retenue est d\u2019utiliser exclusivement des <b>polices web</b>, chargées "
    "depuis Google Fonts et donc identiques partout : Anton, qui est l\u2019équivalent libre "
    "d\u2019Impact et porte ce nom dans l\u2019interface, ainsi que Bebas Neue, Montserrat et "
    "Comic Neue."))
H += encadre(
    'Un détail qui compte : attendre le chargement',
    'Une police web n\u2019est pas disponible immédiatement. Si le canvas est dessiné avant '
    'qu\u2019elle n\u2019arrive, le navigateur utilise silencieusement une police de repli et '
    'l\u2019aperçu ne correspond plus au résultat. L\u2019éditeur attend donc '
    '<font face="Courier">document.fonts.ready</font> avant le premier tracé.',
    couleur=BLEU, fond=BLEU_CLAIR)

H.append(PageBreak())

# ==========================================================================
# 3. ARCHITECTURE
# ==========================================================================
H += titre1('3', 'Architecture du système')

H.append(Paragraph('3.1  Vue d\u2019ensemble', S['h2']))
H.append(p(
    "L\u2019architecture ne comporte aucun serveur applicatif écrit pour ce projet. Le "
    "navigateur héberge toute la logique, et dialogue directement avec les services "
    "gérés de Supabase."))

L = 16.0 * cm
schema = Table([
    [boite('NAVIGATEUR DE L\u2019UTILISATEUR',
           'React 18 + TypeScript \u2014 toute la logique applicative',
           fond=BLEU_SOMBRE, bord=BLEU_SOMBRE, largeur=L,
           couleur_texte=colors.white,
           couleur_sous=colors.HexColor('#C7D9FF'))],
    [rangee([
        boite('Interface', 'Pages, formulaires,<br/>navigation', largeur=4.9 * cm),
        boite('Moteur Canvas', 'drawMeme.ts<br/>aperçu + export PNG',
              fond=colors.HexColor('#FEF3C7'), bord=AMBRE, largeur=4.9 * cm),
        boite('Client Supabase', 'Jeton JWT ajouté<br/>à chaque requête',
              largeur=4.9 * cm),
    ])],
    [fleche('HTTPS \u2014 le jeton de session accompagne chaque appel')],
    [boite('SUPABASE (services gérés, région eu-central-1)', None,
           fond=colors.HexColor('#DCFCE7'), bord=VERT, largeur=L,
           couleur_texte=colors.HexColor('#14532D'))],
    [rangee([
        boite('Auth', 'Comptes, sessions,<br/>jetons JWT',
              fond=colors.white, bord=VERT, largeur=4.9 * cm),
        boite('PostgreSQL 17', 'profiles, memes<br/>+ politiques RLS',
              fond=colors.white, bord=VERT, largeur=4.9 * cm),
        boite('Storage', 'Bucket « memes »<br/>un dossier par utilisateur',
              fond=colors.white, bord=VERT, largeur=4.9 * cm),
    ])],
], colWidths=[L], hAlign='CENTER')
schema.setStyle(TableStyle([
    ('TOPPADDING', (0, 0), (-1, -1), 3),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ('LEFTPADDING', (0, 0), (-1, -1), 0),
    ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
]))
H.append(schema)
H.append(p('Figure 1 \u2014 Architecture générale. Aucun serveur intermédiaire n\u2019est '
           'écrit : le navigateur s\u2019adresse directement aux services Supabase.',
           'legende'))

H += encadre(
    'Pourquoi c\u2019est sûr sans serveur intermédiaire',
    'Habituellement, un serveur applicatif sert de garde-barrière : il vérifie qui demande '
    'quoi. Ici ce rôle est tenu par la base elle-même, au moyen des politiques Row Level '
    'Security décrites en 3.5. Elles sont évaluées par PostgreSQL à chaque requête. Un '
    'utilisateur qui contournerait entièrement l\u2019interface et appellerait l\u2019API à la '
    'main obtiendrait exactement les mêmes restrictions.',
    couleur=BLEU, fond=BLEU_CLAIR)

H.append(PageBreak())
H.append(Paragraph('3.2  Arborescence du projet', S['h2']))
H.append(code("""
generateur-memes/
|
+-- docs/                          Sujet, maquettes, ce dossier technique
+-- public/
|   +-- logo.png                   Logo SUPINFO (favicon et en-tete)
|   +-- doge.png                   Illustration de la banniere d'accueil
|   +-- modeles/                   Huit images de depart + CREDITS.md
|
+-- supabase/
|   +-- migrations/                A rejouer pour recreer la base
|       +-- 001_schema_initial.sql
|       +-- 002_storage_bucket.sql
|
+-- src/
|   +-- components/
|   |   +-- BoutonsPartage.tsx     Partage natif, reseaux sociaux, copie du lien
|   |   +-- ChoixModele.tsx        Grille des images de depart
|   |   +-- Chargement.tsx         Indicateur d'attente reutilisable
|   |   +-- Entete.tsx             Navigation et menu « Mon espace »
|   |   +-- RouteProtegee.tsx      Redirige vers /connexion si non authentifie
|   |
|   +-- hooks/
|   |   +-- useAuth.tsx            Contexte d'authentification (session React)
|   |
|   +-- lib/
|   |   +-- supabase.ts            Client Supabase et URL publiques du Storage
|   |   +-- inspirations.ts        Legendes du bouton « Inspire-moi »
|   |   +-- modeles.ts             Catalogue des images de depart
|   |   +-- telecharger.ts         Telechargement de blob, noms de fichiers surs
|   |   +-- types.ts               Types TypeScript et listes d'options
|   |
|   +-- memes/
|   |   +-- drawMeme.ts            *** Moteur de rendu Canvas ***
|   |
|   +-- pages/
|   |   +-- Accueil.tsx            Page d'accueil
|   |   +-- Connexion.tsx          Inscription et connexion
|   |   +-- Editeur.tsx            *** Editeur et apercu temps reel ***
|   |   +-- Galerie.tsx            Galerie personnelle
|   |   +-- Succes.tsx             Telechargement et partage
|   |
|   +-- App.tsx                    Definition des routes
|   +-- index.css                  Theme Tailwind
|   +-- main.tsx                   Point d'entree
|   +-- vite-env.d.ts              Typage des variables d'environnement
|
+-- .env                           Secrets locaux (JAMAIS versionne)
+-- .env.example                   Modele a copier
+-- index.html                     Page hote, chargement des polices
+-- package.json                   Dependances et scripts
+-- tsconfig.json                  Configuration TypeScript
+-- vite.config.ts                 Configuration Vite
"""))
H.append(p(
    "Les noms de fichiers et de variables sont en français, les mots-clés du langage en "
    "anglais. Ce choix est assumé : le projet est présenté et soutenu en français.",
    'corps_g'))

H.append(PageBreak())
H.append(Paragraph('3.3  Le parcours « créer un mème », étape par étape', S['h2']))
H.append(p(
    "Voici ce qui se passe réellement, de l\u2019image choisie jusqu\u2019à la ligne enregistrée "
    "en base. Chaque étape correspond à du code identifiable."))

etapes = [
    ('1', 'L\u2019utilisateur dépose une image',
     'Le fichier est validé (type image, moins de 10 Mo) puis chargé en mémoire via '
     '<font face="Courier">URL.createObjectURL</font>. L\u2019objet URL est immédiatement '
     'libéré après chargement, pour ne pas fuiter de mémoire.'),
    ('2', 'Le canvas est dessiné',
     'L\u2019image est redimensionnée à 1080 px de large au maximum, puis les deux textes '
     'sont tracés : passage en majuscules, découpage automatique en lignes, contour noir, '
     'ombre portée.'),
    ('3', 'Chaque modification relance le rendu',
     'Un <font face="Courier">useEffect</font> observe les options. Taper une lettre, '
     'changer la couleur ou la taille déclenche un nouveau tracé complet. C\u2019est cela, '
     'l\u2019aperçu en temps réel : il n\u2019y a pas de bouton à actionner.'),
    ('4', 'L\u2019utilisateur enregistre',
     '<font face="Courier">canvas.toBlob()</font> produit le PNG final. C\u2019est le même '
     'canvas que celui affiché : le fichier obtenu est pixel pour pixel ce qui était à '
     'l\u2019écran.'),
    ('5', 'Le fichier part vers le Storage',
     'Il est écrit sous <font face="Courier">{user_id}/{uuid}.png</font>. La politique de '
     'stockage vérifie côté serveur que le premier segment du chemin correspond bien à '
     'l\u2019utilisateur connecté.'),
    ('6', 'La ligne est insérée en base',
     'Titre, chemin de l\u2019image et options de rendu sont enregistrés. Si cette insertion '
     'échoue, le fichier qui vient d\u2019être téléversé est supprimé : on ne laisse pas de '
     'fichier orphelin derrière soi.'),
    ('7', 'Redirection vers la page de succès',
     'Elle relit le mème en base, affiche l\u2019image depuis son URL publique et propose le '
     'téléchargement et le partage.'),
]

lignes_etapes = []
for num, titre, detail in etapes:
    lignes_etapes.append([
        Paragraph(f'<b>{num}</b>', ParagraphStyle(
            'num', parent=S['cellule'], alignment=TA_CENTER, fontSize=12,
            textColor=BLEU, fontName='Helvetica-Bold')),
        Paragraph(f'<b>{titre}</b><br/>{detail}', S['cellule']),
    ])

t_etapes = Table(lignes_etapes, colWidths=[1.1 * cm, LARGEUR_UTILE - 1.1 * cm])
t_etapes.setStyle(TableStyle([
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('LINEBELOW', (0, 0), (-1, -2), 0.4, GRIS_BORD),
    ('BACKGROUND', (0, 0), (0, -1), BLEU_CLAIR),
    ('TOPPADDING', (0, 0), (-1, -1), 7),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
    ('LEFTPADDING', (0, 0), (-1, -1), 6),
]))
H.append(t_etapes)

H += encadre(
    'Le détail qui évite les fichiers fantômes',
    'À l\u2019étape 6, si l\u2019insertion en base échoue après un téléversement réussi, le code '
    'supprime explicitement le fichier déjà envoyé. Sans cela, chaque échec laisserait une '
    'image inaccessible occupant de l\u2019espace, invisible depuis l\u2019application puisque '
    'aucune ligne ne la référence.',
    couleur=VERT, fond=colors.HexColor('#F0FDF4'))

H.append(PageBreak())
H.append(Paragraph('3.4  Le modèle de données', S['h2']))
H.append(p("Deux tables seulement, dans le schéma <font face=\"Courier\">public</font>."))

H.append(Paragraph('Table <font face="Courier">profiles</font>', S['h3']))
H.append(tableau(
    ['Colonne', 'Type', 'Contrainte', 'Rôle'],
    [
        ['id', 'uuid', 'Clé primaire, référence auth.users(id), ON DELETE CASCADE',
         'Lie le profil au compte. La suppression du compte supprime le profil.'],
        ['pseudo', 'text', 'NOT NULL, défaut « Créateur »',
         'Nom affiché. Déduit de l\u2019adresse e-mail à l\u2019inscription.'],
        ['created_at', 'timestamptz', 'NOT NULL, défaut now()', 'Date de création.'],
    ],
    [2.4 * cm, 2.1 * cm, 5.5 * cm, 7.0 * cm],
    ['cellule_c', 'cellule_c', 'cellule', 'cellule'],
))

H.append(Spacer(1, 10))
H.append(Paragraph('Table <font face="Courier">memes</font>', S['h3']))
H.append(tableau(
    ['Colonne', 'Type', 'Contrainte', 'Rôle'],
    [
        ['id', 'uuid', 'Clé primaire, défaut gen_random_uuid()',
         'Identifiant du mème, utilisé dans l\u2019URL.'],
        ['user_id', 'uuid', 'NOT NULL, référence auth.users(id), CASCADE',
         'Propriétaire. C\u2019est la colonne sur laquelle repose toute la RLS.'],
        ['titre', 'text', 'NOT NULL, défaut « Mème sans titre »',
         'Sert à retrouver le mème et à nommer le fichier téléchargé.'],
        ['image_path', 'text', 'NOT NULL',
         'Chemin dans le bucket, jamais une URL complète. Voir la note ci-dessous.'],
        ['texte_haut', 'text', 'NOT NULL, défaut vide',
         'Texte du haut, conservé pour pouvoir rééditer plus tard.'],
        ['texte_bas', 'text', 'NOT NULL, défaut vide', 'Texte du bas.'],
        ['police', 'text', 'NOT NULL, défaut « Impact »', 'Police choisie.'],
        ['couleur', 'text', 'NOT NULL, défaut #FFFFFF', 'Couleur du texte.'],
        ['taille', 'integer', 'NOT NULL, défaut 36, CHECK entre 10 et 200',
         'Taille de police. La contrainte empêche une valeur absurde même si '
         'l\u2019interface est contournée.'],
        ['created_at', 'timestamptz', 'NOT NULL, défaut now()',
         'Date de création, affichée dans la galerie.'],
    ],
    [2.4 * cm, 2.1 * cm, 5.5 * cm, 7.0 * cm],
    ['cellule_c', 'cellule_c', 'cellule', 'cellule'],
))

H += encadre(
    'Pourquoi stocker un chemin et non une URL',
    'La colonne <font face="Courier">image_path</font> contient '
    '<font face="Courier">{user_id}/{uuid}.png</font>, pas '
    '<font face="Courier">https://xxx.supabase.co/storage/...</font>. L\u2019URL est '
    'reconstruite côté client au moment de l\u2019affichage. Conséquence : changer de projet '
    'Supabase, de région ou de domaine de stockage ne demande aucune migration de données. '
    'Si l\u2019URL complète était stockée, chaque ligne deviendrait fausse.',
    couleur=BLEU, fond=BLEU_CLAIR)

H.append(Paragraph('Index et automatisme', S['h3']))
H.append(puce(
    "Un index composite <font face=\"Courier\">(user_id, created_at DESC)</font> accompagne "
    "la requête de la galerie, qui filtre par utilisateur et trie du plus récent au plus "
    "ancien. Sans lui, la base parcourrait toute la table à chaque affichage."))
H.append(puce(
    "Un trigger <font face=\"Courier\">on_auth_user_created</font> crée automatiquement la "
    "ligne <font face=\"Courier\">profiles</font> à chaque inscription. L\u2019application n\u2019a "
    "donc jamais à s\u2019en préoccuper, et aucun compte ne peut exister sans profil."))

H.append(PageBreak())
H.append(Paragraph('3.5  Le modèle de sécurité : la RLS', S['h2']))
H.append(p(
    "La <i>Row Level Security</i> est une fonctionnalité de PostgreSQL qui attache des "
    "conditions aux tables elles-mêmes. Une politique est une règle du type « cette ligne "
    "n\u2019est visible que si <font face=\"Courier\">auth.uid() = user_id</font> ». Elle est "
    "évaluée par la base à chaque requête, quelle que soit son origine."))
H.append(p(
    "C\u2019est le point essentiel : la sécurité n\u2019est <b>pas</b> dans l\u2019interface. Un "
    "utilisateur qui ouvrirait la console du navigateur, récupérerait la clé publique et "
    "appellerait l\u2019API directement se heurterait exactement aux mêmes restrictions."))

H.append(Paragraph('Politiques sur la table <font face="Courier">memes</font>', S['h3']))
H.append(tableau(
    ['Politique', 'Opération', 'Condition', 'Effet concret'],
    [
        ['memes_select_own', 'SELECT', 'auth.uid() = user_id',
         'Impossible de lister les mèmes d\u2019autrui.'],
        ['memes_insert_own', 'INSERT', 'auth.uid() = user_id',
         'Impossible de créer un mème au nom de quelqu\u2019un d\u2019autre.'],
        ['memes_update_own', 'UPDATE', 'auth.uid() = user_id',
         'Impossible de modifier le mème d\u2019autrui.'],
        ['memes_delete_own', 'DELETE', 'auth.uid() = user_id',
         'Impossible de supprimer le mème d\u2019autrui.'],
    ],
    [4.1 * cm, 2.2 * cm, 4.2 * cm, 6.5 * cm],
    ['cellule_c', 'cellule_c', 'cellule_c', 'cellule'],
))

H.append(Spacer(1, 10))
H.append(Paragraph('Politiques sur <font face="Courier">storage.objects</font>', S['h3']))
H.append(p(
    "Le même principe s\u2019applique aux fichiers, en vérifiant que le premier segment du "
    "chemin correspond à l\u2019utilisateur : "
    "<font face=\"Courier\">(storage.foldername(name))[1] = auth.uid()::text</font>."))
H.append(tableau(
    ['Politique', 'Opération', 'Pourquoi elle est nécessaire'],
    [
        ['memes_storage_select_own_folder', 'SELECT',
         '<b>Indispensable pour supprimer.</b> L\u2019API de suppression doit d\u2019abord '
         'retrouver l\u2019objet. Son absence a causé un vrai bug, décrit en section 6.2.'],
        ['memes_storage_insert_own_folder', 'INSERT',
         'Écrire uniquement dans son propre dossier.'],
        ['memes_storage_update_own_folder', 'UPDATE',
         'Remplacer uniquement ses propres fichiers.'],
        ['memes_storage_delete_own_folder', 'DELETE',
         'Supprimer uniquement ses propres fichiers.'],
    ],
    [6.0 * cm, 2.2 * cm, 8.8 * cm],
    ['cellule_c', 'cellule_c', 'cellule'],
))

H.append(Spacer(1, 10))
H.append(Paragraph('Le bucket est public en lecture : est-ce une faille ?', S['h3']))
H.append(p(
    "Non, et c\u2019est un choix délibéré. Un lien de mème partagé sur un réseau social doit "
    "pouvoir s\u2019ouvrir sans compte : si le bucket était privé, le partage ne "
    "fonctionnerait tout simplement pas."))
H.append(p(
    "La confidentialité de la galerie ne repose pas sur le secret des fichiers mais sur la "
    "RLS de la table. Pour atteindre l\u2019image d\u2019un autre utilisateur, il faudrait en "
    "deviner le chemin, c\u2019est-à-dire deviner deux identifiants UUID de 128 bits "
    "consécutifs. Et la liste de ces chemins, elle, est protégée."))

H += encadre(
    'Vérification effectuée, pas supposée',
    'Cette isolation a été testée. Un compte de test a créé un mème ; sa galerie n\u2019a '
    'affiché que celui-ci, alors que la table contenait au même moment les mèmes d\u2019un '
    'autre utilisateur. Le détail du protocole figure au chapitre 6.',
    couleur=VERT, fond=colors.HexColor('#F0FDF4'))

H.append(PageBreak())
H.append(Paragraph('3.6  Le moteur de rendu en détail', S['h2']))
H.append(p(
    "Le fichier <font face=\"Courier\">src/memes/drawMeme.ts</font> expose quatre fonctions. "
    "Il ne dépend ni de React ni de Supabase : on pourrait le réutiliser tel quel dans un "
    "autre projet."))
H.append(tableau(
    ['Fonction', 'Rôle'],
    [
        ['dessinerMeme(canvas, image, options)',
         'Dimensionne le canvas, dessine l\u2019image puis les deux blocs de texte.'],
        ['chargerImageDepuisFichier(fichier)',
         'Transforme un fichier choisi par l\u2019utilisateur en objet image exploitable, '
         'et libère l\u2019URL temporaire dès le chargement terminé.'],
        ['canvasVersBlob(canvas)',
         'Produit le PNG final à partir du canvas affiché.'],
        ['decouperEnLignes(...)',
         'Fonction interne : découpe un texte en lignes qui tiennent dans la largeur '
         'disponible, en mesurant chaque mot.'],
    ],
    [6.4 * cm, 10.6 * cm],
    ['cellule_c', 'cellule'],
))

H.append(Spacer(1, 10))
H.append(Paragraph('Les quatre décisions de rendu', S['h3']))
H.append(puce(
    "<b>Mise à l\u2019échelle de la police.</b> La taille choisie dans l\u2019interface est "
    "exprimée pour une image de référence de 500 px de large, puis multipliée par le "
    "rapport des largeurs. Sans cela, « 36 px » serait énorme sur une vignette et "
    "illisible sur une photo d\u2019appareil photo."))
H.append(puce(
    "<b>Contour avant remplissage.</b> Le trait noir est tracé d\u2019abord, le remplissage "
    "par-dessus. Dans l\u2019ordre inverse, le contour mangerait la moitié de chaque lettre."))
H.append(puce(
    "<b>Ombre portée.</b> Elle garde le texte lisible aussi bien sur un fond clair que sur "
    "un fond chargé, là où un simple contour suffit rarement."))
H.append(puce(
    "<b>Limite à 1080 px.</b> Au-delà, le fichier grossit sans gain visible. Une photo de "
    "12 mégapixels produirait un PNG de plusieurs dizaines de méga-octets."))

H.append(Spacer(1, 6))
H.append(code("""
// Extrait : la mise a l'echelle de la police
const LARGEUR_REFERENCE = 500
const echelle = canvas.width / LARGEUR_REFERENCE
const taillePx = options.taille * echelle

// Extrait : contour puis remplissage, dans cet ordre
ctx.lineWidth = Math.max(2, taillePx / 7)
ctx.strokeText(ligne, x, y)   // le contour noir d'abord
ctx.fillText(ligne, x, y)     // la couleur par-dessus
"""))

H.append(Paragraph('3.7  Routage et authentification', S['h2']))
H.append(tableau(
    ['Route', 'Page', 'Accès'],
    [
        ['/', 'Accueil', 'Public'],
        ['/connexion', 'Connexion et inscription', 'Public'],
        ['/editeur', 'Éditeur de mème', 'Connecté'],
        ['/succes/:id', 'Téléchargement et partage', 'Connecté'],
        ['/galerie', 'Galerie personnelle', 'Connecté'],
    ],
    [3.3 * cm, 7.2 * cm, 6.5 * cm],
    ['cellule_c', 'cellule', 'cellule'],
))
H.append(Spacer(1, 8))
H.append(p(
    "Les routes protégées sont enveloppées dans un composant "
    "<font face=\"Courier\">RouteProtegee</font>. Il attend que la session soit connue, puis "
    "redirige vers <font face=\"Courier\">/connexion</font> en mémorisant la page demandée, "
    "afin d\u2019y revenir automatiquement après connexion."))
H.append(p(
    "La session est portée par un contexte React "
    "(<font face=\"Courier\">src/hooks/useAuth.tsx</font>) qui lit la session en cache au "
    "démarrage, puis s\u2019abonne aux changements : connexion, déconnexion, et "
    "rafraîchissement automatique du jeton. L\u2019abonnement est résilié au démontage, pour "
    "ne pas fuiter."))

H.append(Spacer(1, 10))
H.append(Paragraph(
    '3.8  Les images de départ et le bouton « Inspire-moi »', S['h2']))
H.append(p(
    "Deux aides permettent de produire un mème sans rien préparer. Elles répondent aux "
    "deux obstacles concrets rencontrés par un nouvel utilisateur : ne pas avoir "
    "d\u2019image sous la main, et ne pas savoir quoi écrire."))

H.append(Paragraph('Les images de départ', S['h3']))
H.append(p(
    "Huit images sont livrées avec l\u2019application, dans "
    "<font face=\"Courier\">public/modeles/</font>. Un clic sur une vignette la charge "
    "dans l\u2019éditeur, exactement comme un téléversement."))
H += encadre(
    "Pourquoi les images sont-elles livrées avec le projet ?",
    "Les charger depuis un service extérieur aurait paru plus élégant, mais aurait cassé "
    "l\u2019export. Une image venue d\u2019un autre domaine « contamine » le canvas : le "
    "navigateur refuse alors <font face=\"Courier\">toBlob()</font>, et l\u2019enregistrement "
    "échouerait au dernier moment. En servant les images depuis la même origine que la "
    "page, le canvas reste exportable.",
    couleur=BLEU, fond=BLEU_CLAIR)
H.append(p(
    "Elles sont redimensionnées à 1080 px de large, la largeur maximale du moteur de "
    "rendu : au-delà, les pixels supplémentaires sont écartés au moment du tracé. "
    "L\u2019ensemble passe ainsi de 52 Mo à 1,2 Mo. Leur origine et leur licence sont "
    "consignées dans <font face=\"Courier\">public/modeles/CREDITS.md</font>."))

H.append(Paragraph('Le bouton « Inspire-moi »', S['h3']))
H.append(p(
    "Il tire au sort un duo de légendes dans "
    "<font face=\"Courier\">src/lib/inspirations.ts</font> et remplit les deux champs. "
    "Le tirage exclut la proposition déjà affichée : sans cette précaution, un clic sur "
    "deux retomberait de temps en temps sur le même texte et le bouton semblerait cassé."))
H.append(p(
    "Les légendes sont volontairement génériques — « ça marchait hier » / « je n\u2019ai rien "
    "touché » — plutôt que descriptives. Une légende qui ne décrit pas l\u2019image "
    "fonctionne avec n\u2019importe quelle image, et l\u2019utilisateur garde la main pour la "
    "retoucher : l\u2019outil propose, il ne décide pas."))

H.append(PageBreak())

# ==========================================================================
# 4. INSTALLATION
# ==========================================================================
H += titre1('4', 'Installer le projet sur une autre machine')

H.append(p(
    "Cette procédure part d\u2019une machine vierge et aboutit à l\u2019application qui tourne "
    "en local. Elle vaut pour Windows, macOS et Linux ; les commandes sont données pour "
    "PowerShell, les équivalents étant identiques sous bash à l\u2019exception de la copie de "
    "fichier, signalée en note."))

H.append(Paragraph('4.1  Prérequis', S['h2']))
H.append(tableau(
    ['Outil', 'Version minimale', 'Vérifier avec', 'Où l\u2019obtenir'],
    [
        ['Node.js', '18, 20 ou plus recommandé', 'node -v', 'nodejs.org'],
        ['npm', '9', 'npm -v', 'Fourni avec Node.js'],
        ['Git', 'indifférente', 'git --version', 'git-scm.com'],
        ['Un navigateur récent', 'Chrome, Edge, Firefox ou Safari', '\u2014',
         'Nécessaire pour l\u2019API Canvas et le partage natif'],
    ],
    [3.0 * cm, 4.6 * cm, 3.6 * cm, 5.8 * cm],
    ['cellule', 'cellule', 'cellule_c', 'cellule'],
))
H.append(Spacer(1, 6))
H.append(p(
    "Un compte Supabase est également nécessaire. Le chapitre 5 explique comment en créer "
    "un et reconstruire entièrement la base, y compris depuis un compte totalement "
    "différent de celui utilisé pour le développement."))

H.append(Paragraph('4.2  Récupérer le code', S['h2']))
H.append(code("""
git clone https://github.com/morlayecisse1196/generateur-memes.git
cd generateur-memes
"""))

H.append(Paragraph('4.3  Installer les dépendances', S['h2']))
H.append(code("""
npm install
"""))
H.append(p(
    "Environ 98 paquets sont téléchargés. Selon la connexion, comptez de une à plusieurs "
    "minutes. En cas d\u2019échec ou de blocage, voir le chapitre 7.", 'corps_g'))

H.append(Paragraph('4.4  Configurer les variables d\u2019environnement', S['h2']))
H.append(p(
    "L\u2019application a besoin de deux informations pour joindre Supabase. Elles vivent "
    "dans un fichier <font face=\"Courier\">.env</font> à la racine, qui n\u2019est "
    "volontairement pas versionné."))
H.append(code("""
Copy-Item .env.example .env
"""))
H += encadre(
    'Sous macOS ou Linux',
    'Remplacez cette commande par <font face="Courier">cp .env.example .env</font>.',
    couleur=BLEU, fond=BLEU_CLAIR)
H.append(p("Ouvrez ensuite <font face=\"Courier\">.env</font> et renseignez les deux valeurs :"))
H.append(code("""
VITE_SUPABASE_URL=https://votre-projet.supabase.co
VITE_SUPABASE_ANON_KEY=sb_publishable_xxxxxxxxxxxxxxxxxxxx
"""))
H.append(p(
    "Ces valeurs se trouvent dans le tableau de bord Supabase, sous <b>Project Settings "
    "\u2192 Data API</b>. La procédure complète est détaillée en section 5.5."))

H += encadre(
    'Cette clé est-elle un secret ?',
    'Non. La clé <i>publishable</i> (anciennement <i>anon</i>) est conçue pour être '
    'présente dans le navigateur : elle se retrouve forcément dans le JavaScript livré à '
    'l\u2019utilisateur. Elle n\u2019ouvre aucun privilège par elle-même ; tout ce qu\u2019elle '
    'permet est encadré par les politiques RLS. La clé qu\u2019il ne faut <b>jamais</b> '
    'exposer est la <i>service_role</i>, qui contourne la RLS et n\u2019est pas utilisée dans '
    'ce projet.',
    couleur=AMBRE)

H.append(Paragraph('4.5  Lancer l\u2019application', S['h2']))
H.append(code("""
npm run dev
"""))
H.append(p(
    "L\u2019application est servie sur <font face=\"Courier\">http://localhost:5173</font>. "
    "Le rechargement à chaud est actif : toute modification du code est répercutée "
    "immédiatement dans le navigateur."))
H += encadre(
    'Après toute modification du fichier .env',
    'Vite ne relit pas <font face="Courier">.env</font> à chaud. Arrêtez le serveur avec '
    '<font face="Courier">Ctrl+C</font> et relancez <font face="Courier">npm run dev</font>, '
    'sans quoi les anciennes valeurs restent en vigueur.',
    couleur=AMBRE)

H.append(Paragraph('4.6  Construire la version de production', S['h2']))
H.append(code("""
npm run build      # verifie les types puis compile dans dist/
npm run preview    # sert dist/ localement pour controler le resultat
"""))
H.append(p(
    "Le script <font face=\"Courier\">build</font> exécute d\u2019abord "
    "<font face=\"Courier\">tsc --noEmit</font> : <b>une erreur de typage interrompt la "
    "compilation</b>. C\u2019est volontaire, cela empêche de livrer du code qui ne tient pas "
    "debout."))

H.append(Spacer(1, 6))
H.append(tableau(
    ['Commande', 'Effet'],
    [
        ['npm run dev', 'Serveur de développement sur le port 5173, rechargement à chaud.'],
        ['npm run build', 'Vérifie les types puis produit la version optimisée dans dist/.'],
        ['npm run preview', 'Sert le contenu de dist/ pour tester le build.'],
        ['npm run lint', 'Vérifie les types TypeScript sans rien produire.'],
    ],
    [4.4 * cm, 12.6 * cm],
    ['cellule_c', 'cellule'],
))

H.append(PageBreak())

# ==========================================================================
# 5. SUPABASE DEPUIS ZÉRO
# ==========================================================================
H += titre1('5', 'Créer un projet Supabase depuis zéro')

H.append(p(
    "Ce chapitre est autonome. Il suppose qu\u2019aucun projet Supabase n\u2019existe et qu\u2019on "
    "part d\u2019un compte entièrement nouveau, différent de celui du développement. À la fin, "
    "la base sera identique à celle d\u2019origine et l\u2019application fonctionnera."))

H.append(Paragraph('5.1  Créer le compte et le projet', S['h2']))
H.append(tableau(
    ['Étape', 'Action'],
    [
        ['1', 'Se rendre sur <font face="Courier">supabase.com</font> et créer un compte. '
              'L\u2019offre gratuite suffit largement : elle inclut une base PostgreSQL, '
              '1 Go de stockage et un nombre illimité d\u2019utilisateurs authentifiés.'],
        ['2', 'Cliquer sur <b>New project</b> et choisir l\u2019organisation.'],
        ['3', 'Renseigner un <b>nom</b> de projet, par exemple '
              '<font face="Courier">generateur-memes</font>.'],
        ['4', 'Définir un <b>mot de passe de base de données</b>. Le conserver : il n\u2019est '
              'plus affiché ensuite. Il n\u2019est pas nécessaire au fonctionnement de '
              'l\u2019application, seulement à une connexion directe à PostgreSQL.'],
        ['5', 'Choisir une <b>région</b> proche des utilisateurs. '
              '<font face="Courier">eu-central-1</font> (Francfort) pour l\u2019Europe et '
              'l\u2019Afrique de l\u2019Ouest, <font face="Courier">us-east-1</font> pour '
              'l\u2019Amérique du Nord. La région détermine la latence et ne peut pas être '
              'modifiée ensuite.'],
        ['6', 'Valider et patienter une à deux minutes, le temps que le projet passe au vert '
              '(statut <font face="Courier">ACTIVE_HEALTHY</font>).'],
    ],
    [1.3 * cm, LARGEUR_UTILE - 1.3 * cm],
    ['cellule_c', 'cellule'],
))

H.append(Spacer(1, 10))
H.append(Paragraph('5.2  Migration 1 : tables, index, RLS et trigger', S['h2']))
H.append(p(
    "Dans le menu de gauche du tableau de bord, ouvrir <b>SQL Editor</b> puis "
    "<b>New query</b>. Coller l\u2019intégralité du fichier "
    "<font face=\"Courier\">supabase/migrations/001_schema_initial.sql</font> du dépôt, "
    "reproduit en annexe A.1, puis cliquer sur <b>Run</b>."))
H.append(p("Cette migration crée :"))
H.append(puce("la table <font face=\"Courier\">profiles</font> et ses deux politiques ;"))
H.append(puce("la table <font face=\"Courier\">memes</font>, sa contrainte de taille et son index ;"))
H.append(puce("les quatre politiques RLS de <font face=\"Courier\">memes</font> ;"))
H.append(puce("la fonction <font face=\"Courier\">handle_new_user()</font> et le trigger "
              "<font face=\"Courier\">on_auth_user_created</font> qui crée le profil "
              "automatiquement à chaque inscription."))
H.append(p(
    "Le résultat attendu est <font face=\"Courier\">Success. No rows returned</font>. "
    "C\u2019est normal : une migration crée des structures, elle ne retourne pas de données."))

H.append(Spacer(1, 6))
H.append(Paragraph('5.3  Migration 2 : bucket de stockage et ses politiques', S['h2']))
H.append(p(
    "Toujours dans <b>SQL Editor</b>, ouvrir une nouvelle requête et exécuter le fichier "
    "<font face=\"Courier\">supabase/migrations/002_storage_bucket.sql</font>, reproduit en "
    "annexe A.2."))
H.append(p("Cette migration crée :"))
H.append(puce(
    "le bucket <font face=\"Courier\">memes</font>, public en lecture, limité à 10 Mo par "
    "fichier et restreint aux types PNG, JPEG, WEBP et GIF ;"))
H.append(puce(
    "quatre politiques sur <font face=\"Courier\">storage.objects</font> : "
    "<font face=\"Courier\">select</font>, <font face=\"Courier\">insert</font>, "
    "<font face=\"Courier\">update</font> et <font face=\"Courier\">delete</font>, toutes "
    "limitées au dossier portant l\u2019identifiant de l\u2019utilisateur."))

H += encadre(
    'L\u2019ordre compte',
    'La migration 2 doit impérativement être exécutée après la migration 1. Et la politique '
    '<font face="Courier">select</font> sur <font face="Courier">storage.objects</font> ne '
    'doit surtout pas être omise : sans elle, la suppression d\u2019un mème efface la ligne en '
    'base mais laisse le fichier orphelin dans le bucket, silencieusement. Ce cas réel est '
    'documenté en section 6.2.',
    couleur=ROUGE, fond=colors.HexColor('#FEF2F2'))

H.append(Paragraph('5.4  Désactiver la confirmation par e-mail', S['h2']))
H.append(p(
    "Par défaut, Supabase envoie un courriel de confirmation à chaque inscription et "
    "n\u2019ouvre la session qu\u2019après validation. En développement comme en démonstration, "
    "c\u2019est handicapant : le service SMTP gratuit est de surcroît limité à quelques envois "
    "par heure, et au-delà l\u2019inscription échoue avec le message "
    "<font face=\"Courier\">email rate limit exceeded</font>."))
H.append(tableau(
    ['Étape', 'Action'],
    [
        ['1', 'Menu de gauche : <b>Authentication</b>.'],
        ['2', 'Onglet <b>Sign In / Providers</b>.'],
        ['3', 'Déplier le fournisseur <b>Email</b>.'],
        ['4', 'Décocher <b>Confirm email</b>.'],
        ['5', 'Cliquer sur <b>Save</b>.'],
    ],
    [1.3 * cm, LARGEUR_UTILE - 1.3 * cm],
    ['cellule_c', 'cellule'],
))
H += encadre(
    'En production, il faut la réactiver',
    'Sans confirmation, n\u2019importe qui peut s\u2019inscrire avec l\u2019adresse d\u2019un tiers. '
    'C\u2019est acceptable pour un projet d\u2019école ou une démonstration, pas pour un service '
    'ouvert au public.',
    couleur=AMBRE)

H.append(Paragraph('5.5  Récupérer l\u2019URL et la clé publique', S['h2']))
H.append(tableau(
    ['Étape', 'Action'],
    [
        ['1', 'Menu de gauche : <b>Project Settings</b>, puis <b>Data API</b>.'],
        ['2', 'Copier <b>Project URL</b> dans '
              '<font face="Courier">VITE_SUPABASE_URL</font>. Elle a la forme '
              '<font face="Courier">https://xxxxxxxx.supabase.co</font>.'],
        ['3', 'Copier la <b>Publishable key</b> (ou, sur les projets plus anciens, '
              '<b>anon public</b>) dans '
              '<font face="Courier">VITE_SUPABASE_ANON_KEY</font>.'],
        ['4', 'Enregistrer le fichier <font face="Courier">.env</font> puis relancer '
              '<font face="Courier">npm run dev</font>.'],
    ],
    [1.3 * cm, LARGEUR_UTILE - 1.3 * cm],
    ['cellule_c', 'cellule'],
))
H += encadre(
    'Ne jamais copier la clé service_role',
    'La page affiche aussi une clé <font face="Courier">service_role</font>. Elle contourne '
    'toutes les politiques RLS. La placer dans une application front-end reviendrait à '
    'publier un accès administrateur complet à la base. Ce projet ne l\u2019utilise nulle part.',
    couleur=ROUGE, fond=colors.HexColor('#FEF2F2'))

H.append(PageBreak())
H.append(Paragraph('5.6  Vérifier que tout est en place', S['h2']))
H.append(p(
    "Avant de conclure que l\u2019installation est réussie, ces trois requêtes de contrôle "
    "s\u2019exécutent dans le <b>SQL Editor</b> et répondent à trois questions distinctes."))

H.append(Paragraph('Contrôle 1 \u2014 les tables existent et la RLS est active', S['h3']))
H.append(code("""
select tablename, rowsecurity
from pg_tables
where schemaname = 'public'
order by tablename;
"""))
H.append(p("Attendu : deux lignes, <font face=\"Courier\">memes</font> et "
           "<font face=\"Courier\">profiles</font>, avec "
           "<font face=\"Courier\">rowsecurity = true</font> pour les deux. "
           "Si <font face=\"Courier\">rowsecurity</font> vaut "
           "<font face=\"Courier\">false</font>, la table est ouverte à tous : la "
           "migration 1 n\u2019a pas été exécutée entièrement.", 'corps_g'))

H.append(Paragraph('Contrôle 2 \u2014 les politiques sont bien créées', S['h3']))
H.append(code("""
select tablename, policyname, cmd
from pg_policies
where schemaname in ('public', 'storage')
order by tablename, cmd;
"""))
H.append(p("Attendu : <b>dix lignes au minimum</b> \u2014 deux pour "
           "<font face=\"Courier\">profiles</font>, quatre pour "
           "<font face=\"Courier\">memes</font>, quatre pour "
           "<font face=\"Courier\">storage.objects</font>. Si les politiques de stockage "
           "manquent, la migration 2 n\u2019a pas été jouée.", 'corps_g'))

H.append(Paragraph('Contrôle 3 \u2014 le bucket est correctement configuré', S['h3']))
H.append(code("""
select id, public, file_size_limit, allowed_mime_types
from storage.buckets
where id = 'memes';
"""))
H.append(p("Attendu : une ligne, <font face=\"Courier\">public = true</font>, "
           "<font face=\"Courier\">file_size_limit = 10485760</font>.", 'corps_g'))

H.append(Spacer(1, 8))
H.append(Paragraph('Contrôle final, par l\u2019usage', S['h3']))
H.append(p(
    "Le meilleur contrôle reste le parcours réel. Lancer l\u2019application, créer un compte, "
    "produire un mème, puis exécuter :"))
H.append(code("""
select m.titre, m.image_path, p.pseudo, o.metadata->>'size' as octets
from public.memes m
join public.profiles p on p.id = m.user_id
left join storage.objects o
       on o.name = m.image_path and o.bucket_id = 'memes';
"""))
H.append(p(
    "Une ligne doit apparaître, avec un <font face=\"Courier\">pseudo</font> renseigné "
    "(le trigger fonctionne) et une taille en octets non vide (le fichier est bien arrivé "
    "dans le Storage). Si <font face=\"Courier\">octets</font> est vide, la ligne existe "
    "sans son image : le téléversement a échoué.", 'corps_g'))

H.append(PageBreak())

# ==========================================================================
# 6. TESTS
# ==========================================================================
H += titre1('6', 'Tests et validation')

H.append(Paragraph('6.1  Ce qui a été vérifié', S['h2']))
H.append(p(
    "L\u2019application a été exercée dans un navigateur réel, de l\u2019inscription jusqu\u2019à "
    "la suppression, en contrôlant à chaque étape l\u2019état de la base et du stockage. Le "
    "tableau ci-dessous rapporte ce qui a été <i>observé</i>, et non ce qui est supposé "
    "fonctionner."))
H.append(tableau(
    ['Étape testée', 'Résultat observé'],
    [
        ['Inscription',
         'Session ouverte immédiatement, redirection vers l\u2019éditeur, profil créé par le '
         'trigger avec le pseudo déduit de l\u2019adresse.'],
        ['Téléversement d\u2019une image',
         'Fichier accepté, nom affiché, titre pré-rempli à partir du nom de fichier.'],
        ['Aperçu en temps réel',
         'Mise à jour à chaque frappe ; changement de police, de couleur et de taille '
         'répercuté instantanément ; découpage automatique du texte long sur deux lignes.'],
        ['Enregistrement',
         'Ligne en base et objet dans le Storage cohérents : 300 033 octets des deux côtés.'],
        ['Page de succès',
         'Image servie par l\u2019URL publique Supabase, boutons de partage présents.'],
        ['Téléchargement',
         'HTTP 200, type <font face="Courier">image/png</font>, taille conforme. Noms de '
         'fichiers assainis : « Mèmé ÉTÉ 2026 !! » devient '
         '<font face="Courier">meme-ete-2026.png</font>.'],
        ['<b>Isolation RLS</b>',
         '<b>Le compte de test n\u2019a vu que son propre mème</b>, alors que la table '
         'contenait au même moment deux mèmes appartenant à un autre utilisateur.'],
        ['Suppression',
         'Ligne supprimée et fichier retiré du bucket \u2014 après correction du défaut '
         'décrit ci-dessous.'],
    ],
    [4.6 * cm, LARGEUR_UTILE - 4.6 * cm],
))

H.append(Spacer(1, 12))
H.append(Paragraph('6.2  Un bug trouvé en testant', S['h2']))
H.append(p(
    "Ce défaut mérite d\u2019être documenté, parce qu\u2019il illustre exactement pourquoi "
    "l\u2019absence de message d\u2019erreur ne vaut pas preuve de bon fonctionnement."))

H.append(Paragraph('Le symptôme', S['h3']))
H.append(p(
    "La suppression d\u2019un mème semblait parfaitement réussir : la vignette disparaissait "
    "de la galerie, aucune erreur n\u2019était affichée. Mais en comparant "
    "<font face=\"Courier\">public.memes</font> et "
    "<font face=\"Courier\">storage.objects</font>, la ligne était bien supprimée alors que "
    "<b>le fichier était toujours dans le bucket</b>."))

H.append(Paragraph('Les deux causes', S['h3']))
H.append(puce(
    "<b>Une politique manquante.</b> Il n\u2019existait pas de politique "
    "<font face=\"Courier\">select</font> sur "
    "<font face=\"Courier\">storage.objects</font>. Or l\u2019API de suppression doit "
    "d\u2019abord <i>retrouver</i> l\u2019objet avant de l\u2019effacer. Le fait que le bucket "
    "soit public prête à confusion : cela rend lisible l\u2019URL directe du fichier, pas la "
    "table qui le décrit."))
H.append(puce(
    "<b>Une erreur avalée.</b> Le code ignorait la valeur de retour de "
    "<font face=\"Courier\">remove()</font>. L\u2019échec était donc totalement invisible, "
    "aussi bien pour l\u2019utilisateur que pour le développeur."))

H.append(Paragraph('La correction', S['h3']))
H.append(p(
    "Les deux causes ont été traitées. La politique "
    "<font face=\"Courier\">memes_storage_select_own_folder</font> a été ajoutée, en base "
    "et dans le fichier de migration versionné, pour que quiconque clone le projet "
    "l\u2019obtienne. Et l\u2019erreur de stockage est désormais remontée à l\u2019utilisateur "
    "plutôt que silencieusement ignorée."))
H.append(code("""
const { error: erreurStorage } = await supabase.storage
  .from(BUCKET)
  .remove([meme.image_path])

if (erreurStorage) {
  setErreur(
    `Le meme a ete supprime, mais son image est restee dans le stockage : ` +
    erreurStorage.message,
  )
}
"""))
H.append(p(
    "La correction a été revalidée par un cycle complet création puis suppression : "
    "<font face=\"Courier\">remove()</font> rapporte maintenant un fichier effectivement "
    "supprimé, et le dossier de l\u2019utilisateur revient bien à zéro fichier.", 'corps_g'))

H += encadre(
    'La leçon',
    'Une interface qui affiche un succès ne prouve rien. Tant que l\u2019état réel n\u2019a pas '
    'été inspecté des deux côtés \u2014 la base <i>et</i> le stockage \u2014 le bon '
    'fonctionnement reste une hypothèse.',
    couleur=BLEU, fond=BLEU_CLAIR)

H.append(PageBreak())

# ==========================================================================
# 7. DÉPANNAGE
# ==========================================================================
H += titre1('7', 'Dépannage')

H.append(tableau(
    ['Symptôme', 'Cause', 'Solution'],
    [
        ['<font face="Courier">Variables d\u2019environnement manquantes</font> au démarrage',
         'Le fichier .env est absent ou incomplet.',
         'Reprendre la section 4.4. Après modification, <b>relancer</b> '
         'npm run dev : Vite ne relit pas .env à chaud.'],
        ['<font face="Courier">email rate limit exceeded</font> à l\u2019inscription',
         'La confirmation par e-mail est active et le quota SMTP gratuit est épuisé.',
         'Désactiver <b>Confirm email</b> (section 5.4), ou patienter une heure.'],
        ['<font face="Courier">Email address is invalid</font>',
         'Supabase refuse certains domaines inexistants.',
         'Utiliser une adresse réelle, ou un domaine réservé comme example.com.'],
        ['L\u2019inscription réussit mais rien ne se passe',
         'La confirmation par e-mail est active : aucune session n\u2019est ouverte tant que '
         'le lien n\u2019est pas cliqué.',
         'Confirmer depuis la boîte mail, ou désactiver l\u2019option.'],
        ['<font face="Courier">new row violates row-level security policy</font>',
         'Les migrations n\u2019ont pas été exécutées, ou seulement en partie.',
         'Rejouer les deux fichiers de supabase/migrations dans l\u2019ordre, puis les '
         'contrôles de la section 5.6.'],
        ['La galerie reste vide malgré des mèmes créés',
         'Le compte connecté n\u2019est pas celui qui a créé les mèmes.',
         'C\u2019est le comportement attendu : la RLS ne retourne que vos propres lignes.'],
        ['Le mème s\u2019affiche dans une autre police que celle choisie',
         'Les polices Google Fonts n\u2019ont pas pu être chargées, faute de connexion.',
         'Recharger la page une fois en ligne.'],
        ['La suppression laisse le fichier dans le bucket',
         'La politique select sur storage.objects est absente.',
         'Rejouer la migration 2 complète (section 5.3 et annexe A.2).'],
        ['<font face="Courier">npm install</font> échoue ou s\u2019éternise',
         'Cache npm corrompu, ou deux installations lancées simultanément.',
         'npm cache clean --force, supprimer node_modules et package-lock.json, '
         'puis relancer npm install.'],
        ['Erreur TypeScript au build',
         'Un type ne correspond pas.',
         'C\u2019est voulu : le build refuse de produire du code incohérent. Corriger '
         'l\u2019erreur signalée, elle indique le fichier et la ligne.'],
    ],
    [4.4 * cm, 5.3 * cm, 7.3 * cm],
))

H.append(PageBreak())

# ==========================================================================
# 8. DÉPLOIEMENT
# ==========================================================================
H += titre1('8', 'Déploiement en ligne')

H.append(p(
    "L\u2019application se compile en fichiers statiques : n\u2019importe quel hébergeur de "
    "site statique convient, sans serveur Node.js. Vercel et Netlify proposent tous deux "
    "une offre gratuite suffisante."))
H.append(tableau(
    ['Réglage', 'Valeur'],
    [
        ['Commande de build', '<font face="Courier">npm run build</font>'],
        ['Dossier publié', '<font face="Courier">dist</font>'],
        ['Version de Node', '20 ou supérieure'],
        ['Variables d\u2019environnement',
         '<font face="Courier">VITE_SUPABASE_URL</font> et '
         '<font face="Courier">VITE_SUPABASE_ANON_KEY</font>, à déclarer dans '
         'l\u2019interface de l\u2019hébergeur \u2014 le fichier .env n\u2019est pas versionné, '
         'donc il n\u2019arrive pas tout seul.'],
        ['Réécriture des routes',
         'Rediriger toutes les requêtes vers <font face="Courier">/index.html</font>. Sans '
         'cette règle, ouvrir directement <font face="Courier">/galerie</font> renvoie une '
         'erreur 404 : le serveur cherche un fichier qui n\u2019existe pas, alors que c\u2019est '
         'React Router qui gère cette adresse.'],
    ],
    [4.4 * cm, LARGEUR_UTILE - 4.4 * cm],
))
H += encadre(
    'Une fois en ligne, réactiver la confirmation par e-mail',
    'La désactivation décrite en section 5.4 est une commodité de développement. Sur un '
    'site accessible publiquement, elle permettrait à n\u2019importe qui de créer un compte '
    'avec l\u2019adresse d\u2019un tiers.',
    couleur=AMBRE)

H.append(Paragraph('Penser aussi à', S['h3']))
H.append(puce(
    "Ajouter l\u2019URL de production dans <b>Authentication \u2192 URL Configuration</b> du "
    "tableau de bord Supabase, sans quoi les redirections d\u2019authentification échoueront."))
H.append(puce(
    "Vérifier que la région du projet Supabase reste cohérente avec le public visé : "
    "c\u2019est elle qui détermine la latence des téléversements."))

# ==========================================================================
# 9. ÉVOLUTIONS
# ==========================================================================
H.append(Spacer(1, 14))
H += titre1('9', 'Pistes d\u2019évolution')

H.append(tableau(
    ['Évolution', 'Intérêt', 'Coût estimé'],
    [
        ['Gabarits à plusieurs cases (Drake, « deux boutons »\u2026)',
         'Les huit images de départ livrées en 3.8 résolvent le cas simple. Les mèmes '
         'les plus reconnaissables empilent en revanche deux ou trois cases, chacune '
         'avec son texte : le moteur de rendu devrait accepter une grille, pas '
         'seulement un haut et un bas.', 'Moyen'],
        ['Page publique de partage avec balises <font face="Courier">og:image</font>',
         'Fait apparaître l\u2019aperçu réel du mème dans les publications Facebook ou X. '
         'Demande une fonction serveur, une application monopage ne sachant pas produire '
         'ces balises.', 'Moyen'],
        ['Texte déplaçable à la souris',
         'Liberté de composition complète. Impose une bibliothèque de scène graphique '
         'de type Konva.', 'Élevé'],
        ['Légendes tenant compte de l\u2019image',
         'Le bouton « Inspire-moi » tire aujourd\u2019hui au hasard, sans regarder '
         'l\u2019image. Un modèle de vision pourrait restreindre le tirage aux légendes '
         'adaptées au sujet reconnu. À faire en fonction Edge, pour que la clé d\u2019API '
         'reste côté serveur et que rien de lourd ne soit téléchargé chez le visiteur.',
         'Moyen'],
        ['Modération automatique des images',
         'Nécessaire seulement si une galerie publique est ouverte.', 'Moyen'],
        ['Réédition d\u2019un mème existant',
         'Toutes les options de rendu sont déjà stockées en base : il suffit de recharger '
         'l\u2019éditeur avec ces valeurs.', 'Faible'],
    ],
    [5.4 * cm, 9.1 * cm, 2.5 * cm],
))

H.append(PageBreak())

# ==========================================================================
# ANNEXE : SQL
# ==========================================================================
H += titre1('A', 'Annexe : scripts SQL complets')

H.append(p(
    "Ces deux scripts sont la copie exacte des fichiers versionnés dans le dépôt, sous "
    "<font face=\"Courier\">supabase/migrations/</font>. Les exécuter dans l\u2019ordre sur un "
    "projet Supabase vierge reconstruit intégralement la base."))


def sans_accents(t):
    """Les scripts sont reproduits sans accents : Courier gere mal certains glyphes
    accentues dans les blocs preformates."""
    table = str.maketrans(
        'àâäáãçéèêëíìîïñóòôöõúùûüýÿÀÂÄÁÃÇÉÈÊËÍÌÎÏÑÓÒÔÖÕÚÙÛÜ',
        'aaaaaceeeeiiiinooooouuuuyyAAAAACEEEEIIIINOOOOOUUUU')
    return (t.translate(table)
             .replace('\u2019', "'").replace('\u00ab', '"').replace('\u00bb', '"')
             .replace('\u2014', '-').replace('\u2026', '...')
             .replace('\u00e6', 'ae').replace('\u0153', 'oe'))


def replier(lignes, largeur=96):
    """Replie les lignes trop longues : Preformatted ne passe pas a la ligne
    tout seul et deborderait de la page."""
    sortie = []
    for ligne in lignes:
        if len(ligne) <= largeur:
            sortie.append(ligne)
            continue
        indent = ' ' * (len(ligne) - len(ligne.lstrip()) + 2)
        courante = ''
        for mot in ligne.split(' '):
            candidate = (courante + ' ' + mot) if courante else mot
            if len(candidate) > largeur and courante:
                sortie.append(courante)
                courante = indent + mot
            else:
                courante = candidate
        sortie.append(courante)
    return sortie


def bloc_sql(chemin, titre):
    H.append(Paragraph(titre, S['h2']))
    with open(chemin, encoding='utf-8') as f:
        contenu = sans_accents(f.read())
    # Decoupe en morceaux pour que ReportLab puisse paginer proprement.
    lignes = replier(contenu.strip('\n').split('\n'))
    taille_bloc = 46
    for i in range(0, len(lignes), taille_bloc):
        H.append(code('\n'.join(lignes[i:i + taille_bloc])))


bloc_sql(os.path.join(RACINE, 'supabase', 'migrations', '001_schema_initial.sql'),
         'A.1  Migration 1 \u2014 001_schema_initial.sql')
H.append(PageBreak())
bloc_sql(os.path.join(RACINE, 'supabase', 'migrations', '002_storage_bucket.sql'),
         'A.2  Migration 2 \u2014 002_storage_bucket.sql')

# --------------------------------------------------------------------------
# Dernier mot
# --------------------------------------------------------------------------
H.append(Spacer(1, 16))
fin = Table([[[
    Paragraph('Pour aller plus loin', ParagraphStyle(
        'fin_t', parent=S['corps'], fontName='Helvetica-Bold', fontSize=10,
        textColor=BLEU_SOMBRE, spaceAfter=5)),
    Paragraph(
        'Le dépôt contient également un <font face="Courier">README.md</font> qui reprend '
        'la procédure d\u2019installation sous une forme plus courte, adaptée à une lecture '
        'à l\u2019écran, ainsi que le sujet d\u2019origine et les maquettes dans le dossier '
        '<font face="Courier">docs/</font>.<br/><br/>'
        '<font color="#1D4ED8"><b>github.com/morlayecisse1196/generateur-memes</b></font>',
        S['corps']),
]]], colWidths=[LARGEUR_UTILE])
fin.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, -1), BLEU_CLAIR),
    ('BOX', (0, 0), (-1, -1), 1, BLEU_MOYEN),
    ('LEFTPADDING', (0, 0), (-1, -1), 14),
    ('RIGHTPADDING', (0, 0), (-1, -1), 14),
    ('TOPPADDING', (0, 0), (-1, -1), 12),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
]))
H.append(fin)

doc.build(H)
print('PDF genere :', SORTIE)
print('Taille :', os.path.getsize(SORTIE), 'octets')
