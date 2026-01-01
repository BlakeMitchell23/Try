#!/usr/bin/env python3
"""
Convertisseur Babelio → Margins (via format Goodreads)

Ce script convertit un export CSV de Babelio en un format compatible
avec l'import Goodreads de Margins.

Usage:
    python babelio_to_margins.py mon_export_babelio.csv

Le fichier de sortie sera créé avec le suffixe "_margins.csv"
"""

import csv
import sys
import re
from datetime import datetime
from pathlib import Path


def clean_isbn(isbn: str) -> str:
    """Nettoie l'ISBN en gardant uniquement les chiffres et X."""
    if not isbn:
        return ""
    # Enlever tout sauf chiffres et X
    cleaned = re.sub(r'[^0-9Xx]', '', str(isbn))
    return cleaned


def convert_rating(babelio_rating: str) -> str:
    """
    Convertit la note Babelio (1-5 ou 1-10 ou 1-20) vers Goodreads (1-5).
    Babelio utilise généralement une échelle de 1 à 5.
    """
    if not babelio_rating:
        return ""
    try:
        rating = float(babelio_rating.replace(',', '.'))
        # Si la note est sur 10 ou 20, la convertir sur 5
        if rating > 5:
            if rating > 10:
                rating = rating / 4  # Note sur 20
            else:
                rating = rating / 2  # Note sur 10
        # Arrondir à l'entier le plus proche (Goodreads n'accepte que des entiers)
        return str(max(1, min(5, round(rating))))
    except (ValueError, TypeError):
        return ""


def convert_date(date_str: str) -> str:
    """
    Convertit une date française vers le format Goodreads (YYYY/MM/DD).
    Essaie plusieurs formats courants.
    """
    if not date_str or date_str.strip() == "":
        return ""
    
    formats_to_try = [
        "%d/%m/%Y",      # 25/12/2023
        "%d-%m-%Y",      # 25-12-2023
        "%Y-%m-%d",      # 2023-12-25
        "%d %B %Y",      # 25 décembre 2023
        "%d %b %Y",      # 25 déc 2023
        "%Y/%m/%d",      # 2023/12/25
    ]
    
    date_str = date_str.strip()
    
    for fmt in formats_to_try:
        try:
            dt = datetime.strptime(date_str, fmt)
            return dt.strftime("%Y/%m/%d")
        except ValueError:
            continue
    
    return ""


def map_status(babelio_status: str) -> str:
    """
    Mappe le statut Babelio vers les étagères Goodreads.
    """
    if not babelio_status:
        return "read"
    
    status_lower = babelio_status.lower().strip()
    
    # Mapping des statuts Babelio courants
    status_mapping = {
        "lu": "read",
        "lus": "read",
        "terminé": "read",
        "fini": "read",
        "en cours": "currently-reading",
        "lecture en cours": "currently-reading",
        "à lire": "to-read",
        "a lire": "to-read",
        "envie": "to-read",
        "pense-bête": "to-read",
        "abandonné": "read",  # Goodreads n'a pas de statut abandonné
        "abandonne": "read",
    }
    
    for babelio_key, goodreads_value in status_mapping.items():
        if babelio_key in status_lower:
            return goodreads_value
    
    return "read"


def detect_babelio_columns(headers: list) -> dict:
    """
    Détecte automatiquement les colonnes du fichier Babelio.
    Retourne un dictionnaire de mapping.
    """
    headers_lower = [h.lower().strip() for h in headers]
    
    # Mappings possibles pour chaque champ Goodreads
    column_patterns = {
        'title': ['titre', 'title', 'nom du livre', 'nom'],
        'author': ['auteur', 'author', 'auteurs', 'authors', 'écrivain'],
        'isbn': ['isbn', 'isbn13', 'isbn-13', 'isbn10', 'isbn-10', 'ean', 'code'],
        'isbn13': ['isbn13', 'isbn-13', 'ean13'],
        'rating': ['note', 'rating', 'évaluation', 'ma note', 'note personnelle'],
        'date_read': ['date de lecture', 'date lecture', 'date lue', 'lu le', 'date_read', 'date fin'],
        'date_added': ['date ajout', 'date_added', 'ajouté le', 'date d\'ajout'],
        'status': ['statut', 'status', 'état', 'étagère', 'shelf', 'catégorie'],
        'review': ['critique', 'review', 'commentaire', 'avis', 'ma critique'],
        'publisher': ['éditeur', 'publisher', 'edition', 'édition'],
        'pages': ['pages', 'nombre de pages', 'nb pages'],
        'year': ['année', 'year', 'année de publication', 'date de parution', 'parution'],
    }
    
    mapping = {}
    
    for goodreads_field, patterns in column_patterns.items():
        for i, header in enumerate(headers_lower):
            for pattern in patterns:
                if pattern in header:
                    mapping[goodreads_field] = i
                    break
            if goodreads_field in mapping:
                break
    
    return mapping


def create_goodreads_row(babelio_row: list, column_mapping: dict, row_id: int) -> dict:
    """
    Crée une ligne au format Goodreads à partir d'une ligne Babelio.
    """
    def get_value(field: str) -> str:
        if field in column_mapping and column_mapping[field] < len(babelio_row):
            return str(babelio_row[column_mapping[field]]).strip()
        return ""
    
    # Construire la ligne Goodreads
    title = get_value('title')
    author = get_value('author')
    isbn = clean_isbn(get_value('isbn'))
    isbn13 = clean_isbn(get_value('isbn13')) or (isbn if len(isbn) == 13 else "")
    rating = convert_rating(get_value('rating'))
    date_read = convert_date(get_value('date_read'))
    date_added = convert_date(get_value('date_added')) or datetime.now().strftime("%Y/%m/%d")
    status = map_status(get_value('status'))
    review = get_value('review')
    publisher = get_value('publisher')
    pages = get_value('pages')
    year = get_value('year')
    
    return {
        'Book Id': str(row_id),
        'Title': title,
        'Author': author,
        'Author l-f': f"{author.split()[-1]}, {' '.join(author.split()[:-1])}" if author and ' ' in author else author,
        'Additional Authors': '',
        'ISBN': f'="{isbn}"' if isbn else '',
        'ISBN13': f'="{isbn13}"' if isbn13 else '',
        'My Rating': rating,
        'Average Rating': '',
        'Publisher': publisher,
        'Binding': '',
        'Number of Pages': pages,
        'Year Published': year,
        'Original Publication Year': year,
        'Date Read': date_read,
        'Date Added': date_added,
        'Bookshelves': status,
        'Bookshelves with positions': f'{status} (#1)',
        'Exclusive Shelf': status,
        'My Review': review,
        'Spoiler': '',
        'Private Notes': '',
        'Read Count': '1' if status == 'read' else '0',
        'Owned Copies': '0',
    }


def convert_babelio_to_goodreads(input_file: str, output_file: str = None) -> str:
    """
    Convertit un fichier CSV Babelio vers le format Goodreads.
    """
    input_path = Path(input_file)
    
    if output_file is None:
        output_file = str(input_path.parent / f"{input_path.stem}_margins.csv")
    
    # Détecter l'encodage et le délimiteur
    encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
    delimiters = [',', ';', '\t']
    
    content = None
    detected_encoding = None
    
    for encoding in encodings:
        try:
            with open(input_file, 'r', encoding=encoding) as f:
                content = f.read()
                detected_encoding = encoding
                break
        except UnicodeDecodeError:
            continue
    
    if content is None:
        raise ValueError("Impossible de lire le fichier avec les encodages connus.")
    
    # Détecter le délimiteur
    first_line = content.split('\n')[0]
    detected_delimiter = ','
    max_count = 0
    for delimiter in delimiters:
        count = first_line.count(delimiter)
        if count > max_count:
            max_count = count
            detected_delimiter = delimiter
    
    print(f"📖 Encodage détecté: {detected_encoding}")
    print(f"📊 Délimiteur détecté: '{detected_delimiter}'")
    
    # Lire le fichier
    rows = list(csv.reader(content.splitlines(), delimiter=detected_delimiter))
    
    if len(rows) < 2:
        raise ValueError("Le fichier ne contient pas assez de données.")
    
    headers = rows[0]
    data_rows = rows[1:]
    
    print(f"📚 Colonnes trouvées: {headers}")
    print(f"📚 Nombre de livres: {len(data_rows)}")
    
    # Détecter les colonnes
    column_mapping = detect_babelio_columns(headers)
    print(f"🔍 Mapping détecté: {column_mapping}")
    
    if 'title' not in column_mapping:
        print("⚠️  Colonne 'titre' non trouvée. Tentative avec la première colonne...")
        column_mapping['title'] = 0
    
    # Entêtes Goodreads
    goodreads_headers = [
        'Book Id', 'Title', 'Author', 'Author l-f', 'Additional Authors',
        'ISBN', 'ISBN13', 'My Rating', 'Average Rating', 'Publisher',
        'Binding', 'Number of Pages', 'Year Published', 'Original Publication Year',
        'Date Read', 'Date Added', 'Bookshelves', 'Bookshelves with positions',
        'Exclusive Shelf', 'My Review', 'Spoiler', 'Private Notes',
        'Read Count', 'Owned Copies'
    ]
    
    # Convertir les lignes
    converted_rows = []
    for i, row in enumerate(data_rows, start=1):
        if any(cell.strip() for cell in row):  # Ignorer les lignes vides
            converted_row = create_goodreads_row(row, column_mapping, i)
            converted_rows.append(converted_row)
    
    # Écrire le fichier de sortie
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=goodreads_headers)
        writer.writeheader()
        writer.writerows(converted_rows)
    
    print(f"\n✅ Conversion terminée!")
    print(f"📁 Fichier créé: {output_file}")
    print(f"📊 {len(converted_rows)} livres convertis")
    
    return output_file


def main():
    print("=" * 60)
    print("🔄 Convertisseur Babelio → Margins")
    print("=" * 60)
    
    if len(sys.argv) < 2:
        print("\n📋 Usage: python babelio_to_margins.py <fichier_babelio.csv>")
        print("\n💡 Instructions:")
        print("   1. Exporte ta bibliothèque depuis Babelio:")
        print("      Profil > Paramétrer le compte > Paramètres > Exporter ma bibliothèque")
        print("   2. Lance ce script avec le fichier exporté")
        print("   3. Importe le fichier généré dans Margins via:")
        print("      Settings > Import > Goodreads")
        sys.exit(1)
    
    input_file = sys.argv[1]
    
    if not Path(input_file).exists():
        print(f"\n❌ Erreur: Le fichier '{input_file}' n'existe pas.")
        sys.exit(1)
    
    try:
        output_file = convert_babelio_to_goodreads(input_file)
        print("\n" + "=" * 60)
        print("🎉 Prochaine étape:")
        print(f"   Importe '{Path(output_file).name}' dans Margins")
        print("   via: Settings > Import > Goodreads")
        print("=" * 60)
    except Exception as e:
        print(f"\n❌ Erreur lors de la conversion: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
