"""Small local preferences file, shared with the transcription CLI."""
import json
import os
import tempfile
from pathlib import Path

DEFAULT_ROOT = Path.home() / 'Library/Application Support/Trascrivi/Modelli'
PREFS = Path(os.environ.get('LEZIONI_PREFS', str(DEFAULT_ROOT.parent / 'Preferenze.json'))).expanduser()
MODES = ('qualita', 'leggero')

def load():
    data = {}
    try:
        candidate=json.loads(PREFS.read_text(encoding='utf-8'))
        if isinstance(candidate,dict): data=candidate
    except (OSError,ValueError):
        pass
    values=data.get('model_dirs')
    data['model_dirs']={k:v for k,v in values.items() if k in MODES and isinstance(v,str) and v} if isinstance(values,dict) else {}
    if data.get('ui_language') not in ('it','en'): data['ui_language']='it'
    audio=data.get('audio_language')
    if not isinstance(audio,str) or len(audio)!=2 or not audio.isascii() or not audio.isalpha(): data['audio_language']='it'
    for key in ('models_root','results_dir'):
        if not isinstance(data.get(key),str): data[key]=''
    data['onboarding_complete']=(data.get('onboarding_complete') is True
                                 and bool(data['models_root'] and data['results_dir']))
    return data

def save(data):
    PREFS.parent.mkdir(parents=True,exist_ok=True)
    name=None
    try:
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=PREFS.parent,prefix='.preferenze-',delete=False) as f:
            name=f.name
            json.dump(data,f,ensure_ascii=False,indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(name,PREFS)
    finally:
        if name and os.path.exists(name): os.unlink(name)

def environment(data):
    env=os.environ.copy()
    if data.get('models_root'): env['LEZIONI_MODELS']=data['models_root']
    for mode in MODES:
        key='LEZIONI_MODEL_'+mode.upper()
        if path:=data.get('model_dirs',{}).get(mode): env[key]=path
        else: env.pop(key,None)
    return env
