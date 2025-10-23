# SEO Image Renamer

Applicazione Python che utilizza Claude AI per analizzare automaticamente le immagini, generare nomi SEO-friendly e creare alt tag in italiano e inglese.

## Caratteristiche

- Analisi automatica delle immagini usando Claude AI
- Generazione di nomi file SEO-friendly (lowercase, trattini, descrittivi)
- Creazione di alt tag ottimizzati in italiano e inglese
- Preserva la struttura delle cartelle originale
- Genera un file CSV con il mapping completo
- Supporta tutti i formati immagine comuni (JPG, PNG, GIF, WebP, BMP)

## Requisiti

- Python 3.8 o superiore
- API Key di Anthropic Claude

## Installazione

1. Clona o scarica questo progetto

2. Installa le dipendenze:
```bash
pip install -r requirements.txt
```

3. Configura la tua API key:
```bash
cp .env.example .env
```

4. Modifica il file `.env` e inserisci la tua API key di Anthropic:
```
ANTHROPIC_API_KEY=sk-ant-...
```

## Utilizzo

### Metodo 1: Da riga di comando

```bash
python image_renamer.py /percorso/alla/cartella/immagini
```

Oppure specifica un nome personalizzato per la cartella output:

```bash
python image_renamer.py /percorso/alla/cartella/immagini nome_cartella_output
```

### Metodo 2: Interattivo

Esegui lo script senza parametri:

```bash
python image_renamer.py
```

Ti verrà chiesto di inserire il percorso della cartella.

## Output

L'applicazione creerà:

1. **Cartella clonata** con le immagini rinominate:
   - Nome predefinito: `[cartella_originale]_renamed`
   - Stessa struttura di sottocartelle dell'originale
   - Immagini con nomi SEO-friendly

2. **File CSV** (`mapping.csv`) con le seguenti colonne:
   - `percorso_relativo`: Sottocartella relativa (se presente)
   - `nome_vecchio`: Nome file originale
   - `nome_nuovo`: Nome file SEO-friendly
   - `alt_tag_italiano`: Alt tag in italiano
   - `alt_tag_inglese`: Alt tag in inglese

## Esempio

### Input
```
foto_vacanze/
├── IMG_1234.jpg
├── DSC_5678.jpg
└── mare/
    └── PHOTO_9012.jpg
```

### Output
```
foto_vacanze_renamed/
├── spiaggia-tropicale-tramonto.jpg
├── montagne-innevate-panorama.jpg
└── mare/
    └── scogliera-oceano-onde.jpg
```

### CSV generato
```csv
percorso_relativo,nome_vecchio,nome_nuovo,alt_tag_italiano,alt_tag_inglese
,IMG_1234.jpg,spiaggia-tropicale-tramonto.jpg,Bellissima spiaggia tropicale al tramonto con palme,Beautiful tropical beach at sunset with palm trees
,DSC_5678.jpg,montagne-innevate-panorama.jpg,Panorama di montagne innevate sotto cielo azzurro,Panoramic view of snow-covered mountains under blue sky
mare,PHOTO_9012.jpg,scogliera-oceano-onde.jpg,Scogliera rocciosa con onde dell'oceano che si infrangono,Rocky cliff with ocean waves crashing
```

## Caratteristiche dei nomi SEO-friendly

I nomi generati sono ottimizzati per:
- Solo caratteri minuscoli
- Parole separate da trattini
- Massimo 50 caratteri
- Descrittivi e specifici del contenuto
- Nessun carattere speciale o spazio

## Gestione errori

In caso di errore nell'analisi di un'immagine:
- L'applicazione continua con le altre immagini
- Usa un nome fallback basato sul nome originale sanitizzato
- Genera alt tag generici

## Costi

L'applicazione utilizza l'API di Claude AI:
- Modello: Claude 3.5 Sonnet
- Costo: ~$3 per 1000 immagini (circa $0.003 per immagine)
- Ogni immagine richiede una chiamata API

## Limitazioni

- Richiede connessione internet
- Le immagini molto grandi potrebbero richiedere più tempo
- Rate limit dell'API Claude (varia in base al piano)

## Troubleshooting

### Errore "ANTHROPIC_API_KEY non trovata"
- Verifica che il file `.env` esista nella stessa cartella dello script
- Controlla che la chiave API sia corretta

### Errore "Cartella non trovata"
- Verifica che il percorso sia corretto
- Usa percorsi assoluti per evitare ambiguità

### Immagini non processate
- Verifica che le immagini abbiano estensioni supportate
- Controlla i permessi di lettura della cartella

## Licenza

Uso personale e commerciale consentito.

## Supporto

Per problemi o domande, consulta la documentazione di:
- [Anthropic Claude API](https://docs.anthropic.com)
- [Python Pillow](https://pillow.readthedocs.io)
