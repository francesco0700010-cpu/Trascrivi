# Build e CLI · Trascrivi

Per compilare (non per usare i binari) servono Apple Silicon, Python 3.12 con Tk
e un SDK macOS 26 o successivo. Installa i tre prerequisiti su un Mac di build con
`brew install ffmpeg python@3.12 python-tk@3.12`. `TRASCRIVI_PYTHON` permette di
indicare un interprete equivalente.

- Edizione con Homebrew: `./build.sh` crea `dist/Trascrivi.app`. Per completare
  il runtime, `./setup-runtime.sh` (oppure `./setup-runtime.sh --mlx`).
- Edizione autonoma: `./build-autonoma.sh` prepara un proprio ambiente di
  compilazione e crea `dist/Trascrivi-Autonoma.app`. La build non carica modelli
  e la variante autonoma non richiede Homebrew per l'uso; richiede macOS 27 per
  il runtime MLX incluso. Le build locali usano una firma ad hoc.
- L’edizione con Homebrew usa FFmpeg per leggere audio/video. L’autonoma usa
  AVFoundation e non promette i medesimi codec; MKV non collaudato con esito
  positivo. Le librerie e i modelli mantengono le rispettive licenze.

### Terminale e agenti

Nell'edizione autonoma, usa `Trascrivi.app/Contents/MacOS/Trascrivi`. In quella
con Homebrew, usa `Trascrivi.app/Contents/Resources/trascrivi`.
I comandi `diagnosi` e `lingue --motore sistema` non scaricano i pesi.

```sh
tool="/Applications/Trascrivi.app/Contents/MacOS/Trascrivi"
"$tool" trascrivi --lingua it --motore sistema --formato entrambi --output ./risultati -- ./esempio.mp3
```

Per i motori `leggero` e `qualita` imposta in GUI la cartella modelli oppure
`LEZIONI_MODELS`; gli override `LEZIONI_MODEL_LEGGERO` e
`LEZIONI_MODEL_QUALITA` puntano alla cartella di un singolo modello.
La coda usa JSON Lines; `--avanzamento` invia gli eventi di progresso a stderr.
L’app non espone servizi di rete in ingresso.

### Test rapidi dei sorgenti

```sh
python3.12 -B tests/smoke.py
python3.12 -B tests/onboarding_smoke.py
```

Il secondo comando richiede una sessione grafica macOS attiva. Usa cartelle
temporanee, non registra audio e non apre file personali.
