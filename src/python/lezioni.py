#!/usr/bin/env python3
"""Local Italian transcription; no model downloads during transcription."""
from __future__ import annotations
import argparse, contextlib, importlib.util, json, math, os, platform, re, shutil
import subprocess as sp, sys, tempfile, time
from pathlib import Path
from xml.sax.saxutils import escape

BASE = Path(__file__).resolve().parent
EXT = {'.mp4', '.mp3', '.m4a', '.mov', '.wav', '.aac', '.flac', '.mkv'}
MODELS = {'qualita': 'mlx-community/cohere-transcribe-2.0-8bit',
          'leggero': 'mlx-community/cohere-transcribe-2.0-nano-8bit'}
LABELS = {'sistema':'Sistema · Apple Speech', 'qualita':'Qualità · Cohere Transcribe 2',
          'leggero':'Leggero · Cohere Transcribe 2 Nano'}
SUPPORT = Path.home()/'Library/Application Support/Trascrivi'
HOME = Path(os.getenv('LEZIONI_MODELS') or SUPPORT/'Modelli').expanduser().resolve()
PREFS = Path(os.getenv('LEZIONI_PREFS', str(SUPPORT/'Preferenze.json'))).expanduser()
LANGUAGES = {'it':'Italiano', 'en':'English', 'fr':'Français', 'de':'Deutsch',
             'es':'Español', 'pt':'Português', 'el':'Ελληνικά', 'nl':'Nederlands',
             'pl':'Polski', 'zh':'中文 (普通话)', 'ja':'日本語', 'ko':'한국어',
             'vi':'Tiếng Việt', 'ar':'العربية'}
MODEL_ENV = {'qualita':'LEZIONI_MODEL_QUALITA','leggero':'LEZIONI_MODEL_LEGGERO'}
CALIBRATION = Path(os.getenv('LEZIONI_CALIBRATION', str(SUPPORT/'calibrazione.json'))).expanduser().resolve()
SECONDS = 32
OVERLAP = 2

class AppError(Exception): pass

def emit(**data):
    print(json.dumps(data, ensure_ascii=False), flush=True)

def executable(name):
    for p in (shutil.which(name), f'/opt/homebrew/bin/{name}', f'/usr/local/bin/{name}'):
        if p and os.path.isfile(p) and os.access(p,os.X_OK):
            return p
    raise AppError(f'Manca {name}. Vedi README.md per installarlo.')

def run(args, **kw):
    try:
        p = sp.run([str(x) for x in args], capture_output=True, text=True, **kw)
    except OSError as e:
        raise AppError(f'Impossibile avviare {args[0]}: {e}') from e
    if p.returncode:
        raise AppError((p.stderr or p.stdout or f'Codice {p.returncode}').strip()[-1500:])
    return p.stdout

def is_mac():
    return platform.system() == 'Darwin' and platform.machine() == 'arm64'

def mac_major():
    v = platform.mac_ver()[0].split('.')[0]
    return int(v) if v.isdigit() else 0

def bundled_helper(name):
    if getattr(sys, 'frozen', False):
        cli = Path(sys.executable).resolve().parent
        p = cli / name
        if p.is_file(): return p
    return BASE.parent / 'MacOS' / name

def duration(p):
    media = bundled_helper('MediaTrascrivi')
    if media.is_file():
        value = float(run([media, 'duration', p]))
        if math.isfinite(value) and value > 0: return value
        raise AppError('Non riesco a determinare la durata audio.')
    data = json.loads(run([executable('ffprobe'),'-v','error','-protocol_whitelist','file,pipe','-select_streams','a:0',
                           '-show_entries','stream=duration:format=duration','-of','json',p]))
    if not data.get('streams'): raise AppError('Il file non contiene una traccia audio.')
    for d in (data['streams'][0].get('duration'), data.get('format',{}).get('duration')):
        try:
            v = float(d)
            if 0 < v < float('inf'): return v
        except (ValueError,TypeError): pass
    raise AppError('Non riesco a determinare la durata audio.')

def estimate(audio_seconds, mode, path=None):
    """Scale a local end-to-end calibration; never guess a throughput."""
    try:
        p = Path(path or CALIBRATION)
        if p.stat().st_size>64*1024: return None
        obj = json.loads(p.read_text(encoding='utf-8'))
        if obj.get('schema')!=1: return None
        entry = obj['profili'][mode]
        a = float(entry['audio_s'])
        t = float(entry['trascrizione_s'])
        if not (math.isfinite(a) and math.isfinite(t) and a>0 and t>0): return None
        value = audio_seconds*t/a
        return round(value,2) if math.isfinite(value) and value>=0 else None
    except (OSError,ValueError,TypeError,KeyError,AttributeError,OverflowError):
        return None

def recorder_bin():
    if not is_mac(): raise AppError('La registrazione è disponibile sul Mac Apple Silicon.')
    bundled=bundled_helper('Registratore')
    if bundled.is_file(): return bundled
    cache=SUPPORT/'Runtime'
    cache.mkdir(parents=True,exist_ok=True)
    import hashlib
    src=BASE/'Recorder.swift'
    plist=BASE/'RecorderInfo.plist'
    ident=hashlib.sha256(src.read_bytes()+plist.read_bytes()).hexdigest()[:12]
    dest=cache/f'registratore-{ident}'
    if not dest.is_file():
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            out=Path(tmp)/'Registratore'
            run([executable('xcrun'),'swiftc','-target','arm64-apple-macosx26.0','-parse-as-library','-O',src,'-o',out,
                 '-Xlinker','-sectcreate','-Xlinker','__TEXT','-Xlinker','__info_plist','-Xlinker',plist])
            os.replace(out,dest)
    return dest


def wav(src, out, start, length):
    media = bundled_helper('MediaTrascrivi')
    if media.is_file():
        run([media, 'wav', src, out, start, length])
        return
    run([executable('ffmpeg'),'-nostdin','-v','error','-protocol_whitelist','file,pipe','-ss',str(start),'-i',src,
         '-map','0:a:0','-t',str(length),'-vn','-sn','-dn','-ac','1','-ar','16000',
         '-c:a','pcm_s16le','-y',out])

def merge(before, after):
    after = ' '.join(after.split()).strip()
    if not after: return before
    if not before: return after
    a, b = before.split(), after.split()
    norm = lambda w: re.sub(r'[^\w]+','',w.casefold())
    for i in range(min(25,len(a),len(b)),1,-1):
        if [norm(w) for w in a[-i:]] == [norm(w) for w in b[:i]]:
            return before + (' ' + ' '.join(b[i:]) if b[i:] else '')
    return before + '\n\n' + after

def apple_bin():
    if not is_mac() or mac_major() < 26:
        raise AppError('La modalità Sistema richiede macOS 26 o successivo su Apple Silicon.')
    override = os.getenv('LEZIONI_APPLE_HELPER')
    if override:
        p = Path(override).expanduser().resolve()
        if not p.is_file(): raise AppError('LEZIONI_APPLE_HELPER non esiste.')
        return p
    bundled=bundled_helper('AppleSpeech')
    if bundled.is_file(): return bundled
    cache = Path(os.getenv('LEZIONI_APPLE_RUNTIME', str(SUPPORT/'Runtime'))).expanduser()
    cache.mkdir(parents=True,exist_ok=True)
    import hashlib
    src = BASE/'AppleSpeech.swift'
    built = cache/('apple-speech-'+hashlib.sha256(src.read_bytes()+b'arm64-macos26.0').hexdigest()[:12])
    if not built.is_file():
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            out = Path(tmp)/'apple-speech'
            run([executable('xcrun'),'swiftc','-target','arm64-apple-macosx26.0','-parse-as-library','-O',src,'-o',out])
            os.replace(out,built)
    return built

def model_location(mode):
    # Explicit model-specific and root overrides take precedence over UI preferences.
    value = os.getenv(MODEL_ENV[mode])
    if value: return Path(value).expanduser().resolve(), True
    root = os.getenv('LEZIONI_MODELS')
    if root: return Path(root).expanduser().resolve()/mode, False
    try:
        if PREFS.stat().st_size>64*1024: raise ValueError('Preferenze troppo grandi')
        prefs = json.loads(PREFS.read_text(encoding='utf-8'))
    except (OSError,ValueError):
        prefs = {}
    if isinstance(prefs,dict):
        dirs = prefs.get('model_dirs')
        custom = dirs.get(mode) if isinstance(dirs,dict) else None
        if isinstance(custom,str) and custom.strip():
            return Path(custom).expanduser().resolve(), True
        root = prefs.get('models_root')
        if isinstance(root,str) and root.strip():
            return Path(root).expanduser().resolve()/mode, False
    return HOME/mode, False

def local_model(mode):
    p,custom = model_location(mode)
    try:
        config = p/'config.json'
        if config.stat().st_size>1024*1024 or not any(f.is_file() for f in p.glob('*.safetensors')):
            raise ValueError('File modello mancanti')
        metadata = json.loads(config.read_text(encoding='utf-8'))
        if not isinstance(metadata,dict) or metadata.get('model_type')!='cohere_asr_v2':
            raise ValueError('Formato non compatibile')
    except (OSError,ValueError) as e:
        hint = 'Scegli una cartella modello Cohere Transcribe 2 MLX già pronta.' if custom else f'Esegui: python3 lezioni.py prepara {mode}'
        raise AppError(f'Modello {LABELS[mode]} non pronto: {p}. {hint}') from e
    return p

def model_is_ready(mode):
    try:
        local_model(mode)
        return True
    except AppError:
        return False

def apple_args(language):
    if language not in LANGUAGES: raise AppError('Lingua non supportata da Trascrivi.')
    return ['--lingua',language] if language!='it' else []

def model_languages(mode):
    folder, _ = model_location(mode)
    cfg=folder/'config.json'
    try:
        if cfg.stat().st_size>1024*1024: raise ValueError()
        data=json.loads(cfg.read_text(encoding='utf-8'))
    except (OSError,ValueError):
        return list(LANGUAGES)
    if not isinstance(data,dict): return list(LANGUAGES)
    supported = data.get('supported_languages')
    if not isinstance(supported,list) or not supported: return list(LANGUAGES)
    return [code for code in LANGUAGES if code in supported]

def available_languages(mode):
    if mode!='sistema': return model_languages(mode)
    raw=json.loads(run([apple_bin(),'languages'],timeout=8))
    return [code for code in LANGUAGES if code in raw]

def prepare(mode, language='it'):
    if mode == 'sistema':
        run([apple_bin(),'prepare',*apple_args(language)])
        return
    if not is_mac(): raise AppError('MLX richiede un Mac con Apple Silicon.')
    dest,custom=model_location(mode)
    if custom:
        local_model(mode)
        return
    try: from huggingface_hub import snapshot_download
    except ImportError as e: raise AppError('Installa prima le dipendenze MLX indicate nel README.') from e
    # Public model assets only, not executable scripts or pickle files.
    os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
    snapshot_download(MODELS[mode],local_dir=dest,token=False,
                      allow_patterns=['*.json','*.safetensors','*.txt','*.model','*.tiktoken','*.jinja'])
    local_model(mode)

def inference(mode, language='it'):
    args = apple_args(language)
    if mode == 'sistema':
        helper = apple_bin()
        run([helper,'check',*args])
        return lambda p: run([helper,'transcribe',p,*args]).strip()
    if not is_mac(): raise AppError('Questa modalità MLX richiede un Mac con Apple Silicon.')
    path = local_model(mode)
    if language not in model_languages(mode):
        raise AppError('La cartella del modello selezionata non supporta questa lingua.')
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
    try: from mlx_audio.stt import load
    except ImportError as e: raise AppError('Installa prima le dipendenze MLX indicate nel README.') from e
    model = load(str(path))
    kwargs = {'language':language,'transcript_mode':'verbatim'}
    def recognize(p):
        output = model.generate(str(p), **kwargs)
        return output.text
    return recognize

def write_pdf(path, title, mode, text, language='it'):
    try:
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.enums import TA_LEFT
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    except ImportError as e:
        raise AppError('Per esportare il PDF installa ReportLab: vedi README.md.') from e
    styles = getSampleStyleSheet()
    styles['Title'].fontSize = 21
    styles['Title'].leading = 26
    styles['Title'].alignment = TA_LEFT
    styles['Title'].textColor = colors.HexColor('#172c39')
    styles['BodyText'].fontSize = 11
    styles['BodyText'].leading = 16
    styles['BodyText'].spaceAfter = 9
    # Protect Unicode for formulas and Italian punctuation when a local font exists.
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    for font in ('/System/Library/Fonts/Supplemental/Arial Unicode.ttf','/System/Library/Fonts/Supplemental/Arial.ttf',
                 '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if Path(font).exists():
            try:
                pdfmetrics.registerFont(TTFont('AppFont',font))
                for key in ('Title','BodyText','Normal'): styles[key].fontName = 'AppFont'
                break
            except Exception:
                continue
    doc = SimpleDocTemplate(str(path),pagesize=A4,title=title,author='Trascrivi',
                            leftMargin=49,rightMargin=49,topMargin=49,bottomMargin=50)
    def footer(canvas, _doc):
        canvas.setFont('Helvetica',9); canvas.setFillColor(colors.HexColor('#475966'))
        canvas.drawString(49,31, 'Trascrivi')
        canvas.drawRightString(A4[0]-49,31,str(canvas.getPageNumber()))
    story = [Paragraph(escape(title),styles['Title']), Spacer(1,8),
             Paragraph(escape(f'Trascrizione automatica · {LANGUAGES[language]} · {LABELS.get(mode,mode)}'),styles['Normal']),Spacer(1,20)]
    story.extend(Paragraph(escape(p), styles['BodyText']) for p in text.split('\n\n') if p.strip())
    doc.build(story,onFirstPage=footer,onLaterPages=footer)

def save_one(path, title, mode, text, overwrite=False, language='it'):
    if path.exists() and not overwrite: raise AppError(f'Esiste già: {path.name}. Scegli un’altra cartella o usa --sovrascrivi.')
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent,prefix='.scrittura-') as tmp:
        staged = Path(tmp)/path.name
        if path.suffix=='.txt':
            staged.write_text(text.rstrip()+'\n',encoding='utf-8')
        else:
            write_pdf(staged,title,mode,text,language)
        if overwrite:
            os.replace(staged,path)
        else:
            try: os.link(staged,path)
            except FileExistsError as e: raise AppError(f'Esiste già: {path.name}') from e

def transcribe(source, output, mode, formats, print_progress, overwrite=False,
               work=None, engine=None, export=True, language='it'):
    source = Path(source).expanduser().resolve(strict=True)
    output = Path(output).expanduser().resolve()
    if not source.is_file() or source.suffix.lower() not in EXT: raise AppError(f'Formato non supportato: {source.name}')
    paths = [output/f'{source.stem}.trascrizione.{k}' for k in formats] if export else []
    if not overwrite:
        for p in paths:
            if p.exists(): raise AppError(f'Esiste già: {p.name}. Scegli un’altra cartella o usa --sovrascrivi.')
    dur = duration(source)
    recognizer = engine or inference(mode,language)
    if work:
        work = Path(work).expanduser().resolve()
        if not work.is_dir(): raise AppError('La cartella temporanea indicata non esiste.')
    text = ''
    with tempfile.TemporaryDirectory(prefix='lezioni-',dir=work) as tmp:
        piece = Path(tmp)/'chunk.wav'
        start = 0.0
        while start < dur:
            length = min(SECONDS,dur-start)
            wav(source,piece,start,length)
            text = merge(text, recognizer(piece))
            print_progress(min(1,(start+length)/dur))
            if start+length >= dur: break
            start += SECONDS-OVERLAP
    if not text.strip(): raise AppError('Non è stato riconosciuto parlato.')
    for p in paths: save_one(p,source.stem,mode,text,overwrite,language)
    return {'file': str(source), 'motore': mode, 'secondi': round(dur,3),
            'testo': text, 'lingua': language, 'output': [str(p) for p in paths]}

def doctor():
    checks = {}
    for cmd in ('ffmpeg','ffprobe','xcrun'):
        try: checks[cmd]=executable(cmd)
        except AppError: checks[cmd]=None
    checks.update(mac_apple_silicon=is_mac(), version=platform.mac_ver()[0],
                python=platform.python_version(), reportlab=importlib.util.find_spec('reportlab') is not None,
                mlx_audio=importlib.util.find_spec('mlx_audio') is not None,
                media_autonomo=bundled_helper('MediaTrascrivi').is_file(),
                apple_speech_eleggibile=is_mac() and mac_major()>=26 and (bundled_helper('AppleSpeech').is_file() or bool(checks['xcrun'])),
                nano_locale=model_is_ready('leggero'),
                cohere_locale=model_is_ready('qualita'),
                cartella_modelli=str(HOME),
                percorsi_modelli={mode:str(model_location(mode)[0]) for mode in MODELS})
    return checks

def main(argv=None):
    p=argparse.ArgumentParser(description='Trascrivi · Local audio transcription (Italian / English)')
    su=p.add_subparsers(dest='comando',required=True)
    su.add_parser('interfaccia',help='apri l’interfaccia grafica')
    su.add_parser('diagnosi',help='risultato JSON con prerequisiti; non scarica nulla')
    details=su.add_parser('lingue',help='lingue supportate dal motore, senza download')
    details.add_argument('--motore',choices=LABELS,default='sistema')
    est=su.add_parser('stima',help='stima locale da misure precedenti; null se non calibrata')
    est.add_argument('--motore',choices=LABELS,default='sistema')
    est.add_argument('file',type=Path)
    recp=su.add_parser('registra',help='registra dal microfono Mac; premi Invio per fermare e salvare')
    recp.add_argument('output',type=Path,help='nuovo file .m4a')
    prep=su.add_parser('prepara',help='azione esplicita: scarica il motore selezionato')
    prep.add_argument('motore',choices=LABELS)
    prep.add_argument('--lingua',choices=LANGUAGES,default='it',help='lingua da preparare; predefinita it')
    t=su.add_parser('trascrivi',help='uno o più file locali in coda; esito JSON Lines su stdout')
    t.add_argument('file',nargs='+',type=Path,help='file da trascrivere, nell’ordine dei parametri')
    t.add_argument('--motore',choices=LABELS,default='sistema')
    t.add_argument('--lingua',choices=LANGUAGES,default='it',help='lingua dell’audio; predefinita it')
    t.add_argument('--output',type=Path,default=Path.cwd())
    t.add_argument('--temporanei',type=Path)
    t.add_argument('--formato',choices=('txt','pdf','entrambi','nessuno'),default='entrambi')
    t.add_argument('--sovrascrivi',action='store_true')
    t.add_argument('--avanzamento',action='store_true',help='eventi JSON su stderr')
    args=p.parse_args(argv)
    if args.comando=='interfaccia':
        from interfaccia import start
        start(); return 0
    if args.comando=='diagnosi':
        emit(**doctor());return 0
    if args.comando=='lingue':
        try:
            emit(stato='ok',motore=args.motore,lingue={code:LANGUAGES[code] for code in available_languages(args.motore)})
            return 0
        except Exception as e:
            emit(stato='errore',motore=args.motore,errore=str(e)); return 1
    if args.comando=='stima':
        try:
            src=args.file.expanduser().resolve(strict=True)
            seconds=duration(src)
            emit(stato='ok',file=str(src),motore=args.motore,audio_s=seconds,
                 stima_s=estimate(seconds,args.motore))
            return 0
        except Exception as e:
            emit(stato='errore',file=str(args.file),errore=str(e));return 1
    if args.comando=='registra':
        try:
            out=args.output.expanduser().resolve()
            if out.suffix.lower()!='.m4a' or out.exists():
                raise AppError('Scegli un nuovo file di uscita con estensione .m4a.')
            out.parent.mkdir(parents=True,exist_ok=True)
            # Replace this CLI process so an agent can control recording directly via stdin.
            helper=recorder_bin()
            print('Concedi il microfono se richiesto. Premi Invio per salvare, Ctrl+C per interrompere.',file=sys.stderr,flush=True)
            os.execv(helper,[str(helper),str(out)])
        except Exception as e:
            emit(stato='errore',errore=str(e));return 1
    if args.comando=='prepara':
        try:
            with contextlib.redirect_stdout(sys.stderr):prepare(args.motore,args.lingua)
            emit(stato='pronto',motore=args.motore,lingua=args.lingua);return 0
        except Exception as e: emit(stato='errore',motore=args.motore,errore=str(e));return 1
    f={'txt':['txt'],'pdf':['pdf'],'entrambi':['txt','pdf'],'nessuno':[]}[args.formato]
    status = 0
    # Model reused across consecutive files; preserve machine-readable stdout.
    rec = None
    total=len(args.file)
    for index,source in enumerate(args.file,1):
        try:
            began=time.monotonic()
            def progress(x):
                if args.avanzamento:
                    print(json.dumps({'evento':'avanzamento','file':str(source),
                                      'indice':index,'totale':total,'frazione':round(x,3),
                                      'frazione_coda':round((index-1+x)/total,3)}),
                          file=sys.stderr,flush=True)
            progress(0)
            with contextlib.redirect_stdout(sys.stderr):
                rec = rec or (inference(args.motore) if args.lingua=='it' else inference(args.motore,args.lingua))
                result = transcribe(source,args.output,args.motore,f,progress,args.sovrascrivi,work=args.temporanei,engine=rec,language=args.lingua)
            emit(stato='ok',indice=index,totale=total,
                 tempo_trascrizione_s=round(time.monotonic()-began,3),**result)
        except (Exception, KeyboardInterrupt) as e:
            emit(stato='errore',file=str(source),indice=index,totale=total,errore=str(e) or 'Interrotto')
            status=1
            if isinstance(e,KeyboardInterrupt): break
    return status

if __name__=='__main__':
    sys.exit(main())
