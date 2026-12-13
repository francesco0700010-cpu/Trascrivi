"""Drive the real Tk onboarding with temporary folders; macOS GUI session required."""
import os
import sys
import tempfile
import tkinter as tk
from pathlib import Path
from tkinter import ttk

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'/'python'))
with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    os.environ['LEZIONI_PREFS']=str(folder/'Preferenze.json')
    import interfaccia as ui
    import preferenze

    root=tk.Tk()
    root.withdraw()
    ui.apply_theme(root)
    models=folder/'models'
    results=folder/'results'
    models.mkdir()
    results.mkdir()
    errors=[]
    def on_error(_type, value, _trace):
        errors.append(value)
        for w in root.winfo_children():
            if isinstance(w,tk.Toplevel): w.destroy()
    root.report_callback_exception=on_error
    def descendants(w):
        for c in w.winfo_children():
            yield c
            yield from descendants(c)
    def widgets(cls):
        return [w for w in descendants(root) if isinstance(w,cls)]
    def texts():
        return [w.cget('text') for w in widgets(ttk.Label)]
    def click(text):
        next(w for w in widgets(ttk.Button) if w.cget('text')==text).invoke()
    def enter(path):
        field=widgets(ttk.Entry)[0]
        field.delete(0,'end')
        field.insert(0,str(path))
    def complete(language, model_title, result_title, forward, finish):
        assert any('Interface language' in label for label in texts())
        click(language)
        assert model_title in texts()
        enter(models)
        click(forward)
        assert result_title in texts()
        enter(results)
        click(finish)
    for lang, values in [('en',('English','Model folder','Output folder','Next','Save')),
                         ('it',('Italiano','Cartella dei modelli','Cartella dei risultati','Avanti','Salva'))]:
        root.after(100,lambda v=values:complete(*v))
        config=ui.first_run(root,preferenze.load())
        assert not errors, errors
        assert config['onboarding_complete'] and config['ui_language']==lang
        assert config['audio_language']=='it'
        assert Path(config['models_root']).resolve()==models.resolve()
        assert Path(config['results_dir']).resolve()==results.resolve()
        assert preferenze.load()==config
    before=preferenze.PREFS.read_bytes()
    root.after(100,lambda:click('Annulla / Cancel'))
    assert ui.first_run(root,config)==config
    assert not errors, errors
    assert preferenze.PREFS.read_bytes()==before
    view=ui.UI(root,None,config)
    assert Path(view.dest.get()).resolve()==results.resolve()
    root.destroy()
    print('PASS: sequence, both UI languages, independent audio setting, folder persistence, cancel, main-window output.')
