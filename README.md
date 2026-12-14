# Trascrivi · Local AI Transcription for Mac

**English** · [Italiano](README_IT.md)

**Turn audio and video into text, right on your Mac.** Trascrivi is a free, open-source app for transcribing lectures, meetings, interviews and voice notes.

**[Download Trascrivi for Mac](https://github.com/francesco0700010-cpu/Trascrivi/releases/latest)** · Apple silicon · With or without Homebrew

![Trascrivi with two completed demo recordings and the progress bar](assets/readme-queue.jpg)

*Two demo recordings transcribed on a Mac with Cohere Transcribe 2 Nano, without uploading the audio.*

## What you can do

- **Use Apple Speech on your Mac** without downloading a third-party model. macOS may need to download language resources first.
- **Bring a compatible local speech model.** Start with Cohere Transcribe 2 Nano, or choose Cohere Transcribe 2. See [supported models and languages](docs/MODELLI.md) (Italian).
- **Queue multiple files** and export TXT, PDF, or both to the folder you choose. Transcripts stay in the original spoken language.
- **Run it from the terminal or with an agent.** Any agent with access to your Mac’s terminal can transcribe files without opening the app. See [CLI commands for both editions](docs/BUILD.md#terminale-e-agenti).

**Trascrivi does not send recordings or transcripts to any company or external server.** Processing stays on your Mac and requires no API keys. Internet access may be needed to download model weights or macOS language resources.

I built Trascrivi for my university lectures and personal projects. The transcription feature in **Atria**, the app I’m developing, shares the same code. I thought it would be useful to release Trascrivi on its own for free. I plan to keep improving it and release a Windows version in the future, but there’s no release date yet.

## An export example

![Example of a spoken formula and its PDF export from Trascrivi](assets/readme-export.jpg)

*Unedited output from a short Italian calculus demo. You can export to TXT and PDF.*

## Download

Choose an archive from [the latest release](https://github.com/francesco0700010-cpu/Trascrivi/releases/latest). Both editions require a Mac with Apple silicon; model weights are not included.

- **Standalone (macOS 27 or later):** unzip and open Trascrivi. No Homebrew needed.
- **Homebrew edition (macOS 26 or later):** the smaller download. Unzip and open the included guide before running the installer.

**First launch:** The builds are not notarized. If macOS says it can’t verify the developer, open **System Settings → Privacy & Security → Open Anyway** after trying to open the app, and confirm only if you downloaded it from this repository. If macOS reports malware or says the app is damaged, don’t override the warning: download a fresh copy from Releases and check its SHA-256 against the listed digest. [Apple’s guide](https://support.apple.com/en-us/102445).

## First transcription

Choose English or Italian when the app first opens, then select folders for your models and results. The model folder can be empty if you start with Apple Speech. Add an MP3 or MP4, select the language spoken in the recording and start the queue. The interface language does not affect the transcript language.

## Bugs and ideas

[Open an issue](https://github.com/francesco0700010-cpu/Trascrivi/issues) to report a bug or suggest an improvement. Include your macOS version, the edition you downloaded and what happened. Please don’t attach private recordings or transcripts.

[Models](docs/MODELLI.md) · [Test results](docs/COLLAUDO.md) · [Build and CLI](docs/BUILD.md) · [MIT License](LICENSE)
