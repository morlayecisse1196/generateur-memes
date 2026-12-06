"""
Génère le dossier technique au format Word (.docx).

    python docs/generer-dossier-word.py

Le contenu n'est PAS recopié ici : il est lu dans `generer-dossier-technique.py`,
qui reste la source unique. Ce fichier ne remplace que la couche de rendu.

Comment ça marche
-----------------
Le générateur PDF construit une liste `H` de « flowables » ReportLab, au moyen
d'une poignée de fonctions (`p`, `puce`, `tableau`, `encadre`…). On exécute donc
ce générateur en deux temps :

1. son en-tête, jusqu'au sommaire, ce qui définit les styles et les fonctions ;
2. sa partie contenu, après avoir remplacé ces fonctions par des versions qui
   déposent de simples objets-repères dans `H`.

On parcourt ensuite `H` pour écrire le document Word. Conséquence voulue : toute
correction apportée au contenu profite aux deux formats, sans risque de
divergence entre le PDF et le Word.

Dépendance : python-docx.
"""

import io
import os
import re
import sys
from dataclasses import dataclass, field
from typing import Any

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt, RGBColor

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GENERATEUR = os.path.join(RACINE, 'docs', 'generer-dossier-technique.py')
SORTIE = os.path.join(RACINE, 'docs', 'dossier-technique.docx')

BLEU = '1D4ED8'
BLEU_SOMBRE = '1E3A8A'
BLEU_CLAIR = 'EFF4FF'
GRIS = '475569'
GRIS_CLAIR = 'F8FAFC'
ENCRE = '1E293B'
AMBRE = 'B45309'
AMBRE_CLAIR = 'FFFBEB'
BLANC = 'FFFFFF'


# ==========================================================================
# Objets-repères : ce que les fonctions de contenu déposent dans H
# ==========================================================================

@dataclass
class Titre:
    numero: str
    texte: str


@dataclass
class Para:
    xml: str
    style: str = 'corps'


@dataclass
class Puce:
    xml: str


@dataclass
class Code:
    texte: str


@dataclass
class Tableau:
    entetes: list
    lignes: list
    alignements: list = field(default_factory=list)
    #: Largeurs en centimetres, reprises du generateur PDF.
    largeurs: list = field(default_factory=list)


@dataclass
class Encadre:
    titre: str
    texte: str
    couleur: str = AMBRE
    fond: str = AMBRE_CLAIR


@dataclass
class Boite:
    texte: str
    sous: Any = None
    fond: str = BLEU_CLAIR
    bord: str = BLEU
    couleur_texte: str = BLEU_SOMBRE
    couleur_sous: str = GRIS


@dataclass
class Rangee:
    boites: list


@dataclass
class Fleche:
    texte: str = ''


@dataclass
class Grille:
    """Un tableau construit directement avec `Table(...)` dans le contenu."""
    lignes: list
    #: Largeurs en centimetres, reprises du generateur PDF.
    largeurs: list = field(default_factory=list)

    def setStyle(self, *_args, **_kwargs):
        """Les styles ReportLab ne concernent pas le rendu Word."""
        return self


class SautDePage:
    pass


class Espace:
    pass


# ==========================================================================
# Exécution du générateur PDF avec des fonctions de rendu différentes
# ==========================================================================

DEBUT_CONTENU = "H += titre1('', 'Sommaire')"
FIN_CONTENU = 'doc.build(H)'


def charger_contenu():
    """Exécute le générateur PDF, fonctions de rendu remplacées, et rend `H`."""
    source = io.open(GENERATEUR, encoding='utf-8').read()

    i = source.find(DEBUT_CONTENU)
    j = source.find(FIN_CONTENU)
    if i == -1 or j == -1 or j < i:
        raise SystemExit(
            "Les repères de découpe sont introuvables dans "
            f"{GENERATEUR}. Si ce fichier a été restructuré, mettez à jour "
            "DEBUT_CONTENU et FIN_CONTENU.")

    entete, contenu = source[:i], source[i:j]

    # 1. L'en-tête définit les styles et les fonctions d'origine. On l'exécute
    #    tel quel : il a besoin de ReportLab, qui sert déjà à produire le PDF.
    espace = {'__name__': '__contenu__', '__file__': GENERATEUR}
    exec(compile(entete, GENERATEUR, 'exec'), espace)

    S = espace['S']

    def nom_style(style, defaut='corps'):
        """Retrouve le style par son nom ReportLab (`S['h2']` → 'h2')."""
        nom = getattr(style, 'name', None)
        return nom if nom in ('corps', 'h1', 'h2', 'h3', 'puce', 'code',
                              'toc1', 'toc2',
                              'cellule', 'cellule_c', 'cellule_t') else defaut

    def _paragraphe(texte, style=None):
        n = nom_style(style)
        if n == 'code':
            return Code(texte)
        if n == 'puce':
            return Puce(texte)
        return Para(texte, n)

    # 2. On remplace les fonctions de rendu. Le contenu, lui, ne change pas.
    espace.update({
        'H': [],
        'p': lambda t, style='corps': Para(t, style),
        'puce': lambda t: Puce(t),
        'code': lambda t: Code(t.strip('\n')),
        'titre1': lambda numero, texte: [Titre(numero, texte)],
        'tableau': lambda entetes, lignes, largeurs=None,
                          styles_colonnes=None, taille_entete=None:
            Tableau(entetes, lignes, styles_colonnes or [],
                    [l / 28.3465 for l in (largeurs or [])]),
        'encadre': lambda titre, texte, couleur=None, fond=None: [
            Encadre(titre, texte,
                    _hex(couleur, AMBRE), _hex(fond, AMBRE_CLAIR))],
        'boite': lambda texte, sous=None, fond=None, bord=None, largeur=None,
                        couleur_texte=None, couleur_sous=None:
            Boite(texte, sous, _hex(fond, BLEU_CLAIR), _hex(bord, BLEU),
                  _hex(couleur_texte, BLEU_SOMBRE),
                  _hex(couleur_sous, GRIS)),
        'rangee': lambda boites, largeur_totale=None: Rangee(boites),
        'fleche': lambda texte='': Fleche(texte),
        'Paragraph': _paragraphe,
        'Preformatted': lambda t, style=None: Code(t),
        'Spacer': lambda *_a, **_k: Espace(),
        'PageBreak': lambda *_a, **_k: SautDePage(),
        'Table': lambda lignes, colWidths=None, **_k: Grille(
            lignes, [l / 28.3465 for l in (colWidths or [])]),
        'S': S,
    })

    exec(compile(contenu, GENERATEUR, 'exec'), espace)
    return espace['H']


def _hex(couleur, defaut):
    """Convertit une couleur ReportLab en code hexadécimal sans dièse."""
    if couleur is None:
        return defaut
    rouge = getattr(couleur, 'red', None)
    if rouge is None:
        return defaut
    return '%02X%02X%02X' % (round(couleur.red * 255),
                             round(couleur.green * 255),
                             round(couleur.blue * 255))


# ==========================================================================
# Le mini-balisage de ReportLab, converti en « runs » Word
# ==========================================================================

BALISE = re.compile(
    r'<(/?)(b|i|font)(?:\s+face="(?P<face>[^"]*)")?'
    r'(?:\s+color="#?(?P<color>[0-9A-Fa-f]{6})")?'
    r'(?:\s+size="[^"]*")?\s*/?>'
    r'|<br\s*/?>')


def morceaux(xml):
    """Découpe un fragment de balisage ReportLab en morceaux de mise en forme.

    Rend des tuples (texte, gras, italique, chasse_fixe, couleur). Les balises
    acceptées sont celles réellement employées par le contenu : <b>, <i>,
    <font face=…>, <font color=…> et <br/>, qui devient un saut de ligne.
    """
    sortie = []
    gras = italique = 0
    faces, couleurs = [], []
    position = 0

    def ajouter(texte):
        if not texte:
            return
        sortie.append((
            texte.replace('&nbsp;', ' ')
                 .replace('&amp;', '&')
                 .replace('&lt;', '<')
                 .replace('&gt;', '>'),
            gras > 0, italique > 0,
            bool(faces) and 'courier' in faces[-1].lower(),
            couleurs[-1] if couleurs else None,
        ))

    for m in BALISE.finditer(xml):
        ajouter(xml[position:m.start()])
        position = m.end()

        if m.group(0).startswith('<br'):
            sortie.append(('\n', False, False, False, None))
            continue

        fermante, nom = m.group(1), m.group(2)
        if nom == 'b':
            gras += -1 if fermante else 1
        elif nom == 'i':
            italique += -1 if fermante else 1
        else:  # font
            if fermante:
                if faces:
                    faces.pop()
                if couleurs:
                    couleurs.pop()
            else:
                faces.append(m.group('face') or '')
                couleurs.append(m.group('color'))

    ajouter(xml[position:])
    return sortie


def ecrire(paragraphe, xml, taille=None, couleur_defaut=None, gras_force=False):
    """Écrit un fragment balisé dans un paragraphe Word."""
    for texte, gras, italique, fixe, couleur in morceaux(xml):
        for k, ligne in enumerate(texte.split('\n')):
            run = paragraphe.add_run()
            if k:
                # add_break() d'abord, puis add_text() : affecter run.text
                # remplacerait tout le contenu du run, saut de ligne compris.
                run.add_break()
            run.add_text(ligne)
            run.bold = gras or gras_force
            run.italic = italique
            run.font.name = 'Consolas' if fixe else 'Calibri'
            if taille:
                run.font.size = Pt(taille - (0.5 if fixe else 0))
            teinte = couleur or couleur_defaut
            if teinte:
                run.font.color.rgb = RGBColor.from_string(teinte)


# ==========================================================================
# Petits utilitaires Word absents de l'API python-docx
# ==========================================================================

def fond(cellule, couleur):
    ombrage = OxmlElement('w:shd')
    ombrage.set(qn('w:val'), 'clear')
    ombrage.set(qn('w:fill'), couleur)
    cellule._tc.get_or_add_tcPr().append(ombrage)


def filet(paragraphe, couleur, epaisseur=12, cote='bottom'):
    pPr = paragraphe._p.get_or_add_pPr()
    bordures = pPr.find(qn('w:pBdr'))
    if bordures is None:
        bordures = OxmlElement('w:pBdr')
        pPr.append(bordures)
    bord = OxmlElement(f'w:{cote}')
    bord.set(qn('w:val'), 'single')
    bord.set(qn('w:sz'), str(epaisseur))
    bord.set(qn('w:space'), '3')
    bord.set(qn('w:color'), couleur)
    bordures.append(bord)


def sans_bordures(table):
    """Retire le quadrillage : utile pour les tableaux qui servent de schéma."""
    tblPr = table._tbl.tblPr
    bordures = OxmlElement('w:tblBorders')
    for cote in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        b = OxmlElement(f'w:{cote}')
        b.set(qn('w:val'), 'none')
        bordures.append(b)
    tblPr.append(bordures)


def encadrer(cellule, couleur, epaisseur=8):
    bordures = OxmlElement('w:tcBorders')
    for cote in ('top', 'left', 'bottom', 'right'):
        b = OxmlElement(f'w:{cote}')
        b.set(qn('w:val'), 'single')
        b.set(qn('w:sz'), str(epaisseur))
        b.set(qn('w:color'), couleur)
        bordures.append(b)
    cellule._tc.get_or_add_tcPr().append(bordures)


def serrer(cellule, avant=2, apres=2):
    for par in cellule.paragraphs:
        par.paragraph_format.space_before = Pt(avant)
        par.paragraph_format.space_after = Pt(apres)


# ==========================================================================
# Construction du document
# ==========================================================================

def preparer(doc):
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin = section.right_margin = Cm(2.2)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)

    normal = doc.styles['Normal']
    normal.font.name = 'Calibri'
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor.from_string(ENCRE)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    # Pied de page : le numéro de page, via un champ Word.
    pied = section.footer.paragraphs[0]
    pied.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = pied.add_run()
    for element, attributs, texte in (
        ('w:fldChar', {'w:fldCharType': 'begin'}, None),
        ('w:instrText', {'xml:space': 'preserve'}, ' PAGE '),
        ('w:fldChar', {'w:fldCharType': 'end'}, None),
    ):
        e = OxmlElement(element)
        for cle, valeur in attributs.items():
            e.set(qn(cle), valeur)
        if texte:
            e.text = texte
        run._r.append(e)
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor.from_string(GRIS)

    return doc


def couverture(doc):
    for _ in range(4):
        doc.add_paragraph()

    titre = doc.add_paragraph()
    run = titre.add_run('Générateur de mèmes')
    run.bold = True
    run.font.size = Pt(34)
    run.font.color.rgb = RGBColor.from_string(BLEU_SOMBRE)
    titre.paragraph_format.space_after = Pt(2)

    sous = doc.add_paragraph()
    run = sous.add_run('Dossier technique complet')
    run.font.size = Pt(16)
    run.font.color.rgb = RGBColor.from_string(BLEU)
    sous.paragraph_format.space_after = Pt(2)

    ligne = doc.add_paragraph()
    run = ligne.add_run(
        'Technologies, architecture, installation et migrations')
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor.from_string(GRIS)
    filet(ligne, BLEU, 18)

    doc.add_paragraph()

    infos = [
        ('Projet', 'Mini-projet d’admission B.Eng.3 / M.Eng.1'),
        ('Auteur', 'Morlaye Cissé'),
        ('Dépôt', 'github.com/morlayecisse1196/generateur-memes'),
        ('Date', '6 décembre 2026'),
        ('Version', '1.1'),
    ]
    table = doc.add_table(rows=len(infos), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    sans_bordures(table)
    for i, (cle, valeur) in enumerate(infos):
        gauche, droite = table.rows[i].cells
        gauche.width, droite.width = Cm(3.2), Cm(12.6)
        run = gauche.paragraphs[0].add_run(cle)
        run.bold = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor.from_string(BLEU)
        run = droite.paragraphs[0].add_run(valeur)
        run.font.size = Pt(10)
        serrer(gauche)
        serrer(droite)

    doc.add_page_break()


def titre_chapitre(doc, marqueur):
    par = doc.add_paragraph()
    par.paragraph_format.space_before = Pt(10)
    par.paragraph_format.space_after = Pt(10)
    par.paragraph_format.keep_with_next = True
    if marqueur.numero:
        run = par.add_run(marqueur.numero + ' ')
        run.bold = True
        run.font.size = Pt(19)
        run.font.color.rgb = RGBColor.from_string(BLEU)
    run = par.add_run(marqueur.texte)
    run.bold = True
    run.font.size = Pt(19)
    run.font.color.rgb = RGBColor.from_string(BLEU_SOMBRE)
    filet(par, BLEU, 16)
    # Pour que le document ait un vrai plan navigable dans Word.
    par.style = doc.styles['Heading 1']
    for run in par.runs:
        run.font.size = Pt(19)


def sous_titre(doc, xml, niveau):
    par = doc.add_paragraph(style=doc.styles[f'Heading {niveau + 1}'])
    par.paragraph_format.space_before = Pt(10 if niveau == 2 else 8)
    par.paragraph_format.space_after = Pt(4)
    par.paragraph_format.keep_with_next = True
    ecrire(par, xml,
           taille=12.5 if niveau == 2 else 11,
           couleur_defaut=BLEU_SOMBRE if niveau == 2 else ENCRE,
           gras_force=True)


def bloc_code(doc, texte):
    table = doc.add_table(rows=1, cols=1)
    cellule = table.rows[0].cells[0]
    cellule.width = Cm(16.6)
    fond(cellule, GRIS_CLAIR)
    encadrer(cellule, 'E2E8F0', 4)
    par = cellule.paragraphs[0]
    par.paragraph_format.space_before = Pt(3)
    par.paragraph_format.space_after = Pt(3)
    par.paragraph_format.line_spacing = 1.0
    for i, ligne in enumerate(texte.split('\n')):
        run = par.add_run()
        if i:
            # Meme precaution que dans ecrire() : add_text() n'ecrase pas le
            # saut de ligne, contrairement a une affectation de run.text.
            run.add_break()
        run.add_text(ligne)
        run.font.name = 'Consolas'
        run.font.size = Pt(7.6)
        run.font.color.rgb = RGBColor.from_string('0F172A')
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def bloc_tableau(doc, marqueur):
    colonnes = len(marqueur.entetes)
    table = doc.add_table(rows=1, cols=colonnes)
    table.style = doc.styles['Table Grid']
    table.alignment = WD_TABLE_ALIGNMENT.LEFT

    # Les largeurs doivent etre posees sur chaque cellule, et l'ajustement
    # automatique desactive : sinon Word recalcule tout a parts egales.
    largeurs = marqueur.largeurs
    if largeurs and len(largeurs) == colonnes:
        table.autofit = False

    def poser_largeurs(cellules):
        if not largeurs or len(largeurs) != colonnes:
            return
        for i, cellule in enumerate(cellules):
            cellule.width = Cm(largeurs[i])

    poser_largeurs(table.rows[0].cells)
    for i, entete in enumerate(marqueur.entetes):
        cellule = table.rows[0].cells[i]
        fond(cellule, BLEU)
        ecrire(cellule.paragraphs[0], entete, taille=9,
               couleur_defaut=BLANC, gras_force=True)
        serrer(cellule, 3, 3)

    for n, ligne in enumerate(marqueur.lignes, start=1):
        cellules = table.add_row().cells
        poser_largeurs(cellules)
        if n % 2 == 0:
            for cellule in cellules:
                fond(cellule, GRIS_CLAIR)
        for i, contenu in enumerate(ligne):
            par = cellules[i].paragraphs[0]
            style = (marqueur.alignements[i]
                     if i < len(marqueur.alignements) else 'cellule')
            if style == 'cellule_c':
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            ecrire(par, str(contenu), taille=9)
            serrer(cellules[i], 3, 3)

    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def bloc_encadre(doc, marqueur):
    table = doc.add_table(rows=1, cols=1)
    cellule = table.rows[0].cells[0]
    cellule.width = Cm(16.6)
    fond(cellule, marqueur.fond)
    encadrer(cellule, marqueur.couleur, 6)

    par = cellule.paragraphs[0]
    par.paragraph_format.space_after = Pt(3)
    ecrire(par, marqueur.titre, taille=10,
           couleur_defaut=marqueur.couleur, gras_force=True)

    corps = cellule.add_paragraph()
    corps.paragraph_format.space_after = Pt(0)
    ecrire(corps, marqueur.texte, taille=9.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def remplir_boite(cellule, boite):
    fond(cellule, boite.fond)
    encadrer(cellule, boite.bord, 6)
    par = cellule.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(0)
    ecrire(par, boite.texte, taille=9.5,
           couleur_defaut=boite.couleur_texte, gras_force=True)
    if boite.sous:
        sous = cellule.add_paragraph()
        sous.alignment = WD_ALIGN_PARAGRAPH.CENTER
        sous.paragraph_format.space_after = Pt(0)
        ecrire(sous, str(boite.sous), taille=8.5,
               couleur_defaut=boite.couleur_sous)
    serrer(cellule, 4, 4)


def bloc_schema(doc, lignes):
    """Rend le schéma d'architecture : des boîtes empilées, parfois par rangée."""
    for ligne in lignes:
        element = ligne[0] if isinstance(ligne, list) else ligne

        if isinstance(element, Boite):
            table = doc.add_table(rows=1, cols=1)
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            table.rows[0].cells[0].width = Cm(16.0)
            remplir_boite(table.rows[0].cells[0], element)

        elif isinstance(element, Rangee):
            boites = element.boites
            table = doc.add_table(rows=1, cols=len(boites))
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            for i, boite in enumerate(boites):
                cellule = table.rows[0].cells[i]
                cellule.width = Cm(16.0 / len(boites))
                remplir_boite(cellule, boite)

        elif isinstance(element, Fleche):
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.space_before = Pt(2)
            par.paragraph_format.space_after = Pt(2)
            run = par.add_run('▼')
            run.font.size = Pt(11)
            run.font.color.rgb = RGBColor.from_string(BLEU)
            if element.texte:
                run = par.add_run('  ' + element.texte)
                run.font.size = Pt(8.5)
                run.font.color.rgb = RGBColor.from_string(GRIS)

        par = doc.add_paragraph()
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.space_before = Pt(0)


def bloc_grille(doc, marqueur):
    """Un `Table(...)` écrit directement dans le contenu."""
    lignes = marqueur.lignes

    aplati = [c for ligne in lignes for c in (ligne if isinstance(ligne, list)
                                              else [ligne])]
    if any(isinstance(c, (Boite, Rangee, Fleche)) for c in aplati):
        bloc_schema(doc, lignes)
        return

    # Sinon : une grille de paragraphes. Les cellules peuvent contenir une
    # liste de paragraphes (cas de l'encadré final).
    colonnes = max(len(ligne) for ligne in lignes)
    table = doc.add_table(rows=0, cols=colonnes)
    sans_bordures(table)
    largeurs = marqueur.largeurs
    if largeurs and len(largeurs) == colonnes:
        table.autofit = False
    for ligne in lignes:
        cellules = table.add_row().cells
        if largeurs and len(largeurs) == colonnes:
            for i, cellule in enumerate(cellules):
                cellule.width = Cm(largeurs[i])
        for i, contenu in enumerate(ligne):
            elements = contenu if isinstance(contenu, list) else [contenu]
            cellule = cellules[i]
            if colonnes == 1:
                fond(cellule, BLEU_CLAIR)
                encadrer(cellule, '93B4FF', 6)
            elif i == 0:
                fond(cellule, BLEU_CLAIR)
            premier = True
            for element in elements:
                if not isinstance(element, (Para, Puce, Code)):
                    continue
                par = cellule.paragraphs[0] if premier else cellule.add_paragraph()
                premier = False
                par.paragraph_format.space_after = Pt(2)
                if isinstance(element, Code):
                    run = par.add_run(element.texte)
                    run.font.name = 'Consolas'
                    run.font.size = Pt(8)
                else:
                    if colonnes > 1 and i == 0:
                        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    ecrire(par, element.xml, taille=9.5)
            serrer(cellule, 4, 4)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def elaguer(doc):
    """Retire les paragraphes vides en fin de document.

    Les blocs (tableaux, code, encadrés) se terminent par un paragraphe de
    respiration. Juste avant un saut de page, ce paragraphe bascule seul sur la
    page suivante et produit une page blanche.
    """
    corps = doc.element.body
    for element in reversed(list(corps)):
        # Le corps se termine par <w:sectPr>, qui decrit la mise en page.
        if element.tag == qn('w:sectPr'):
            continue
        if element.tag != qn('w:p') or ''.join(element.itertext()).strip():
            break
        corps.remove(element)


def rendre(doc, H):
    saut_en_attente = False

    for marqueur in H:
        if isinstance(marqueur, SautDePage):
            saut_en_attente = True
            continue
        if isinstance(marqueur, Espace):
            continue

        if saut_en_attente:
            elaguer(doc)
            # Le saut de page vit dans un paragraphe. S'il ne tient pas au bas
            # de la page courante, il bascule sur la suivante et la laisse
            # blanche : on lui donne donc une hauteur negligeable.
            par = doc.add_page_break()
            par.paragraph_format.space_before = Pt(0)
            par.paragraph_format.space_after = Pt(0)
            par.paragraph_format.line_spacing = Pt(1)
            for run in par.runs:
                run.font.size = Pt(1)
            saut_en_attente = False

        if isinstance(marqueur, Titre):
            titre_chapitre(doc, marqueur)

        elif isinstance(marqueur, Para):
            if marqueur.style in ('toc1', 'toc2'):
                par = doc.add_paragraph()
                par.paragraph_format.space_before = Pt(5 if marqueur.style == 'toc1' else 0)
                par.paragraph_format.space_after = Pt(0)
                par.paragraph_format.line_spacing = 1.0
                if marqueur.style == 'toc2':
                    par.paragraph_format.left_indent = Cm(0.8)
                ecrire(par, marqueur.xml,
                       taille=10 if marqueur.style == 'toc1' else 9.5,
                       couleur_defaut=(BLEU_SOMBRE if marqueur.style == 'toc1'
                                       else GRIS),
                       gras_force=marqueur.style == 'toc1')
            elif marqueur.style in ('h2', 'h3'):
                sous_titre(doc, marqueur.xml, 2 if marqueur.style == 'h2' else 3)
            else:
                par = doc.add_paragraph()
                par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                ecrire(par, marqueur.xml, taille=10.5)

        elif isinstance(marqueur, Puce):
            par = doc.add_paragraph(style='List Bullet')
            par.paragraph_format.space_after = Pt(4)
            ecrire(par, marqueur.xml, taille=10.5)

        elif isinstance(marqueur, Code):
            bloc_code(doc, marqueur.texte)

        elif isinstance(marqueur, Tableau):
            bloc_tableau(doc, marqueur)

        elif isinstance(marqueur, Encadre):
            bloc_encadre(doc, marqueur)

        elif isinstance(marqueur, Grille):
            bloc_grille(doc, marqueur)

        elif isinstance(marqueur, (Boite, Rangee, Fleche)):
            bloc_schema(doc, [[marqueur]])


def main():
    H = charger_contenu()
    doc = preparer(Document())
    couverture(doc)
    rendre(doc, H)
    doc.save(SORTIE)
    print('Word genere :', SORTIE)
    print('Taille :', os.path.getsize(SORTIE), 'octets')
    print('Elements rendus :', len(H))


if __name__ == '__main__':
    sys.exit(main())
