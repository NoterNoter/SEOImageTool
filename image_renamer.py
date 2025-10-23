#!/usr/bin/env python3
"""
SEO Image Renamer - Usa Claude AI per analizzare immagini e generare nomi SEO-friendly
"""

import os
import sys
import base64
import shutil
from pathlib import Path
from typing import Dict, List, Tuple
import json
import re

import anthropic
from dotenv import load_dotenv
import pandas as pd
from PIL import Image

# Carica variabili d'ambiente
load_dotenv()

# Estensioni immagini supportate
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp'}

class ImageRenamer:
    def __init__(self, api_key: str = None):
        """Inizializza il renamer con l'API key di Claude"""
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY non trovata. Configura il file .env")

        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.results = []

    def encode_image(self, image_path: str) -> Tuple[str, str]:
        """Codifica un'immagine in base64"""
        with open(image_path, 'rb') as f:
            image_data = base64.standard_b64encode(f.read()).decode('utf-8')

        # Determina il media type
        ext = Path(image_path).suffix.lower()
        media_type_map = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.webp': 'image/webp'
        }
        media_type = media_type_map.get(ext, 'image/jpeg')

        return image_data, media_type

    def analyze_image(self, image_path: str) -> Dict[str, str]:
        """Analizza un'immagine usando Claude e genera nomi SEO-friendly e alt tags"""
        print(f"  Analisi: {Path(image_path).name}...")

        try:
            image_data, media_type = self.encode_image(image_path)

            message = self.client.messages.create(
                model="claude-opus-4-20250514",
                max_tokens=1024,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": media_type,
                                    "data": image_data,
                                },
                            },
                            {
                                "type": "text",
                                "text": """Analizza questa immagine e fornisci:
1. Un nome file SEO-friendly (solo lettere minuscole, numeri e trattini, max 50 caratteri, descrittivo e specifico)
2. Un alt tag in italiano (max 125 caratteri, descrittivo per accessibilità)
3. Un alt tag in inglese (max 125 caratteri, descrittivo per accessibilità)

Rispondi SOLO con un oggetto JSON in questo formato esatto:
{
  "filename": "nome-seo-friendly",
  "alt_it": "Descrizione in italiano",
  "alt_en": "Description in English"
}

Non aggiungere testo prima o dopo il JSON."""
                            }
                        ],
                    }
                ],
            )

            # Estrai il contenuto della risposta
            response_text = message.content[0].text.strip()

            # Cerca il JSON nella risposta
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = json.loads(response_text)

            # Valida il risultato
            if not all(key in result for key in ['filename', 'alt_it', 'alt_en']):
                raise ValueError("Risposta incompleta da Claude")

            # Sanitizza il filename
            result['filename'] = self.sanitize_filename(result['filename'])

            return result

        except Exception as e:
            print(f"    Errore nell'analisi: {str(e)}")
            # Fallback: usa il nome originale sanitizzato
            original_name = Path(image_path).stem
            return {
                'filename': self.sanitize_filename(original_name),
                'alt_it': f"Immagine {original_name}",
                'alt_en': f"Image {original_name}"
            }

    def sanitize_filename(self, filename: str) -> str:
        """Sanitizza un filename per essere SEO-friendly"""
        # Converti in lowercase
        filename = filename.lower()
        # Rimuovi caratteri speciali e sostituisci spazi con trattini
        filename = re.sub(r'[^a-z0-9-]', '-', filename)
        # Rimuovi trattini multipli
        filename = re.sub(r'-+', '-', filename)
        # Rimuovi trattini all'inizio e alla fine
        filename = filename.strip('-')
        # Limita la lunghezza
        if len(filename) > 50:
            filename = filename[:50].rstrip('-')

        return filename or 'image'

    def find_images(self, folder_path: str) -> List[Path]:
        """Trova tutte le immagini nella cartella (ricorsivamente)"""
        folder = Path(folder_path)
        images = []

        for item in folder.rglob('*'):
            if item.is_file() and item.suffix.lower() in IMAGE_EXTENSIONS:
                images.append(item)

        return sorted(images)

    def process_folder(self, input_folder: str, output_folder: str = None):
        """Processa tutte le immagini nella cartella"""
        input_path = Path(input_folder).resolve()

        if not input_path.exists():
            raise ValueError(f"Cartella non trovata: {input_folder}")

        # Crea il nome della cartella output
        if output_folder is None:
            output_folder = f"{input_path.name}_renamed"

        output_path = input_path.parent / output_folder

        print(f"\nCartella input: {input_path}")
        print(f"Cartella output: {output_path}")

        # Trova tutte le immagini
        images = self.find_images(input_path)

        if not images:
            print("\nNessuna immagine trovata!")
            return

        print(f"\nTrovate {len(images)} immagini da processare\n")

        # Processa ogni immagine
        for idx, image_path in enumerate(images, 1):
            print(f"[{idx}/{len(images)}] Processando: {image_path.relative_to(input_path)}")

            # Analizza l'immagine
            analysis = self.analyze_image(str(image_path))

            # Calcola il percorso relativo dalla cartella input
            rel_path = image_path.relative_to(input_path)

            # Crea il nuovo nome con l'estensione originale
            new_filename = f"{analysis['filename']}{image_path.suffix}"
            new_rel_path = rel_path.parent / new_filename

            # Crea la struttura delle cartelle nell'output
            new_full_path = output_path / new_rel_path
            new_full_path.parent.mkdir(parents=True, exist_ok=True)

            # Copia il file
            shutil.copy2(image_path, new_full_path)

            # Salva i risultati
            self.results.append({
                'percorso_relativo': str(rel_path.parent) if str(rel_path.parent) != '.' else '',
                'nome_vecchio': image_path.name,
                'nome_nuovo': new_filename,
                'alt_tag_italiano': analysis['alt_it'],
                'alt_tag_inglese': analysis['alt_en']
            })

            print(f"  ✓ Salvato come: {new_filename}\n")

        # Genera CSV
        csv_path = output_path / 'mapping.csv'
        df = pd.DataFrame(self.results)
        df.to_csv(csv_path, index=False, encoding='utf-8-sig')

        print(f"\n{'='*60}")
        print(f"✓ Completato!")
        print(f"  - Immagini processate: {len(images)}")
        print(f"  - Cartella output: {output_path}")
        print(f"  - File CSV: {csv_path}")
        print(f"{'='*60}\n")


def main():
    """Funzione principale"""
    print("="*60)
    print("  SEO Image Renamer - Powered by Claude AI")
    print("="*60)

    # Ottieni il percorso della cartella
    if len(sys.argv) > 1:
        input_folder = sys.argv[1]
    else:
        input_folder = input("Inserisci il percorso della cartella con le immagini: ").strip()

    # Nome cartella output opzionale
    output_folder = None
    if len(sys.argv) > 2:
        output_folder = sys.argv[2]

    try:
        renamer = ImageRenamer()
        renamer.process_folder(input_folder, output_folder)

    except KeyboardInterrupt:
        print("\n\nOperazione annullata dall'utente.")
        sys.exit(1)
    except Exception as e:
        print(f"\nErrore: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
