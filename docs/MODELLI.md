# Trascrivi · Guida ai modelli

1. **Al primo avvio:** scegli la lingua dei menu (Italiano o English), la cartella dei modelli e la cartella in cui salvare i risultati.
2. **Per trascrivere:** aggiungi uno o più file audio/video, scegli il motore e la **lingua dell’audio**, poi avvia la coda. L’app restituisce il testo nella lingua parlata, non traduce. Seleziona TXT, PDF, entrambi o solo anteprima.
3. **Per aggiungere i tuoi modelli:** puoi scaricare i pesi con **Prepara modalità** oppure indicare una cartella per ciascun modello in **Impostazioni**. Le modalità Leggero e Qualità accettano cartelle **Cohere Transcribe 2 MLX** compatibili con `config.json` e pesi `.safetensors`. Un file GGUF o un modello di altra architettura non è intercambiabile. I pesi non sono inclusi. Apple Speech usa le risorse lingua di macOS, non questa cartella.

| Motore | Italiano, 5,79 s di audio | Inglese, 3,97 s di audio |
| --- | --- | --- |
| Sistema · Apple Speech | TXT + PDF verificati | Risorsa en-US necessaria; non validato su questo Mac |
| Leggero · Cohere Transcribe 2 Nano, MLX 8-bit | TXT + PDF; 1,57 s | TXT + PDF; 1,95 s |
| Qualità · Cohere Transcribe 2, MLX 8-bit | TXT + PDF; 4,38 s | TXT + PDF; 4,76 s |

Prove locali su MacBook Air M1, 8 GB. Audio sintetici brevi; tempi della singola elaborazione come riportati dal CLI, esclusi download, non un confronto di accuratezza. Sul Nano sono passati anche francese, giapponese e la coda mista MP4/MP3 con un file mancante. Per iniziare sceglierei **Nano**: in queste prove ha dato testi equivalenti al modello grande in meno tempo.

Interfaccia e audio sono indipendenti. L’elenco delle lingue dipende dal motore e, per i modelli locali, dalla configurazione della cartella scelta. Consulta le schede [Cohere Nano](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano) e [Cohere Transcribe 2](https://huggingface.co/CohereLabs/cohere-transcribe-2.0).

**Terminale e agenti:** `trascrivi lingue --motore leggero` oppure `trascrivi trascrivi --lingua en --motore leggero --output ./risultati -- ./audio.mp3`. Il programma produce JSON Lines per l’automazione. Vedi il README per il percorso del comando incluso nell’app.
