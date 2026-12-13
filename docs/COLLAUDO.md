# Trascrivi autonoma · collaudo privato

- MacBook Air M1, macOS 27.0.
- Il bundle include Python, Tcl/Tk, ReportLab e il runtime MLX; usa AVFoundation per decodificare audio e video senza FFmpeg. I pesi dei modelli non sono inclusi. Il download iniziale richiede Internet.
- Gli eseguibili sono firmati localmente. Nessuna notarizzazione. Il motore Apple italiano è stato provato; quello inglese non è validato.
- In un profilo temporaneo, con accesso a Homebrew e Xcode negato: Apple Speech IT da MP3; Cohere Nano IT da MP4 e EN da MP3; Cohere 2 IT da M4A e EN da MP3. I motori Cohere hanno trascritto con la rete negata. Tutte le prove hanno prodotto TXT e PDF.
- Decodifica nativa: MP3, MP4, M4A, WAV, MOV e FLAC sintetici; video senza audio rifiutato, MKV di prova non supportato. Non è un elenco di compatibilità con tutti i codec nei contenitori.
- Aprire in un ambiente macOS con normali cartelle utente. Il primo avvio in una home minimale richiede le consuete directory del profilo macOS. Una prova grafica completa da un download su un secondo Mac, il microfono e la preparazione da zero dei pesi non sono coperti.
- Audio sintetico incluso solo come materiale di collaudo privato. Non parte della futura distribuzione pubblica senza una licenza adeguata.
