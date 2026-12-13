"""Portable, standard-library checks; no Qt/Tk UI, network, mic or model access."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

src=Path(__file__).resolve().parents[1]/'src'/'python'
sys.path.insert(0,str(src))
with tempfile.TemporaryDirectory() as tmp:
    os.environ['LEZIONI_PREFS']=str(Path(tmp)/'Preferenze.json')
    import preferenze
    from lingue import translate
    p=preferenze.load()
    assert p['audio_language']=='it' and p['ui_language']=='it'
    custom=Path(tmp)/'nano'
    p.update(audio_language='en',ui_language='en',models_root=tmp,model_dirs={'leggero':str(custom)})
    preferenze.save(p)
    assert preferenze.load()==p
    assert preferenze.environment(p)['LEZIONI_MODEL_LEGGERO']==str(custom)
    assert translate('en','Avvia coda')=='Start queue'
    assert translate('it','Avvia coda')=='Avvia coda'
    tool=[sys.executable,'-B',str(src/'lezioni.py'),'trascrivi']
    help_text=subprocess.check_output([*tool,'--help'],text=True)
    assert '--lingua' in help_text and 'fr' in help_text
    bad=subprocess.run([*tool,'--lingua','xx','fixture.mp3'],capture_output=True,text=True)
    assert bad.returncode==2
print('PASS: preferences, language, CLI contract')
