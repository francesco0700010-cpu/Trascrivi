# Trascrivi · Trascrizione locale con IA per Mac

**Italiano** · [English](README_EN.md)

**Da audio o video a testo, sul tuo Mac.** Trascrivi prende una registrazione di una lezione, una riunione o un progetto e la esporta in TXT o PDF. È gratis e open source.

**[Scarica Trascrivi per Mac](https://github.com/francesco0700010-cpu/Trascrivi/releases/latest)** · Apple Silicon · Edizioni con e senza Homebrew

![Trascrivi con due audio dimostrativi completati e la barra di avanzamento](assets/readme-queue.jpg)

*Due audio di prova trascritti sul Mac con Cohere Transcribe 2 Nano, senza caricarli online.*

## Cosa puoi fare

- **Trascrivere audio e video con Apple Speech** direttamente sul Mac, senza scaricare un modello di terze parti.
- **Scegliere un modello IA locale compatibile**: Cohere Transcribe 2 Nano per la rapidità o Cohere Transcribe 2 per privilegiare la qualità. Puoi usare i tuoi pesi compatibili. [Modelli e lingue supportati](docs/MODELLI.md).
- **Trascrivere più file in coda** nella lingua originale ed esportare automaticamente in TXT, PDF o entrambi, nella cartella che scegli.
- **Usarla con qualsiasi agente che abbia accesso al terminale del Mac**, senza aprire l’app. [Comandi per agenti e automazioni](docs/BUILD.md#terminale-e-agenti).

**Le registrazioni e le trascrizioni non vengono inviate a nessuna azienda né a server esterni:** l’elaborazione avviene sul Mac e non richiede chiavi API. Una connessione può servire per scaricare i modelli o le risorse linguistiche, non per inviare i tuoi file.

L’ho creata per le lezioni universitarie e i miei progetti personali. Una funzione di **Atria**, l’app che sto sviluppando, si basa sullo stesso codice. Mi sembrava utile condividere Trascrivi gratis come app separata. Continuerò ad aggiornarla e ho in programma anche una versione Windows, senza una data annunciata.

## Un esempio di esportazione

![Esempio sul riconoscimento di una formula e il PDF esportato da Trascrivi](assets/readme-export.jpg)

*Risultato non ritoccato di un audio dimostrativo di Analisi. Puoi esportare in TXT e PDF.*

## Scarica

Scegli lo ZIP nella pagina [Releases](https://github.com/francesco0700010-cpu/Trascrivi/releases):

- **Autonoma**: la scelta più semplice. Estrai lo ZIP e apri Trascrivi. Non serve Homebrew.
- **Con Homebrew**: uno ZIP più leggero, pensato per chi ha già Homebrew o vuole gestire le dipendenze separatamente. Apri **1 - LEGGIMI PRIMA** e segui la guida inclusa.

Entrambe sono per Mac con chip Apple. Controlla la versione minima di macOS indicata accanto al download. I modelli non sono inclusi.

**Primo avvio:** le build non sono notarizzate. Se macOS dice che non può verificare lo sviluppatore, dopo il primo tentativo vai in **Impostazioni di Sistema → Privacy e sicurezza → Apri comunque** e conferma solo se hai scaricato lo ZIP da questo repository. Se macOS segnala malware o dice che l’app è danneggiata, non aggirare l’avviso: riscarica lo ZIP da Releases e controlla che il suo SHA-256 corrisponda a quello pubblicato. [Guida Apple](https://support.apple.com/it-it/102445).

## Prima trascrizione

Aggiungi un MP3 o un MP4, scegli la lingua parlata e premi **Avvia coda**. Per iniziare senza scaricare un modello, scegli **Sistema** (Apple Speech). Per il riconoscimento locale con Cohere, prova **Leggero**: i pesi si scaricano dall’app o si aggiungono dalle Impostazioni. Durante la trascrizione non viene inviato audio a servizi esterni.

## Usa Trascrivi con un agente

Un agente con accesso al terminale del Mac, per esempio Codex, può avviare Trascrivi senza aprire l’app: gli indichi i file audio o video e la cartella in cui salvare i TXT o i PDF. [Vedi il comando per entrambe le versioni](docs/BUILD.md#terminale-e-agenti).

## Bug e idee

Se qualcosa si inceppa, apri una **Issue**: indica la versione di macOS, lo ZIP che hai usato e cosa è successo. Idee e suggerimenti sono bene accetti. Evita di condividere registrazioni o trascrizioni private.



---

Per installazione passo passo, modelli supportati e comandi CLI, parti dalla guida dentro lo ZIP. I risultati del collaudo sono nel documento tecnico.

[Modelli](docs/MODELLI.md) · [Collaudo](docs/COLLAUDO.md) · [Build e CLI](docs/BUILD.md) · [Licenza](LICENSE)
