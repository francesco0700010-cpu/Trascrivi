"""Interfaccia locale: non espone servizi di rete."""
import json, os, queue, signal, subprocess, sys, threading, time
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText
from lezioni import BASE, EXT, LABELS, LANGUAGES, available_languages, duration, estimate
import preferenze
from lingue import translate

_UI_LANG='it'
_UI_CHOICES={'it':'Italiano','en':'English'}
def _(text,**values):
    return translate(_UI_LANG,text,**values)
def mode_title(mode):
    return _(LABELS[mode])

def job_python(args, base=BASE, current=None):
    """The window may use system Tk/Python while MLX runs on modern Python."""
    current = current or sys.executable
    if args[0]=='registra': return current
    mode = args[1] if args[0]=='prepara' else args[args.index('--motore')+1]
    if mode=='sistema': return current
    override = os.getenv('LEZIONI_MLX_PYTHON')
    separate = Path(override).expanduser() if override else base/'.venv'/'bin'/'python'
    if separate.is_file(): return str(separate)
    if sys.version_info < (3,11):
        raise RuntimeError('Per Qualità o Leggero, esegui prima setup-runtime.sh --mlx e installa il runtime MLX.')
    return current

def child_command(args):
    if getattr(sys, 'frozen', False):
        return [sys.executable, *args]
    if args[0] == 'lingue':
        return [sys.executable, '-B', str(BASE/'lezioni.py'), *args]
    return [job_python(args), '-B', str(BASE/'lezioni.py'), *args]

def elapsed_label(seconds):
    seconds=max(0,int(seconds))
    minutes,seconds=divmod(seconds,60)
    hours,minutes=divmod(minutes,60)
    return f'{hours}:{minutes:02}:{seconds:02}' if hours else f'{minutes:02}:{seconds:02}'

BG = '#101412'
PANEL = '#181e1a'
FIELD = '#111613'
LINE = '#344139'
TEXT = '#e8eee9'
MUTED = '#a4b5a9'
ACCENT = '#95f36b'
INK = '#10250b'

def apply_theme(root):
    root.configure(background=BG)
    style = ttk.Style(root)
    style.theme_use('clam')
    style.configure('.', background=BG, foreground=TEXT, font=('Helvetica Neue',13),
                    bordercolor=LINE, lightcolor=LINE, darkcolor=LINE, focuscolor=ACCENT)
    style.configure('TFrame', background=BG)
    style.configure('Panel.TFrame', background=PANEL)
    style.configure('TLabel', background=BG, foreground=TEXT)
    style.configure('Panel.TLabel', background=PANEL, foreground=TEXT)
    style.configure('Muted.TLabel', background=BG, foreground=MUTED)
    style.configure('PanelMuted.TLabel', background=PANEL, foreground=MUTED)
    style.configure('Accent.TLabel', background=BG, foreground=ACCENT)
    style.configure('TButton', background=PANEL, foreground=TEXT, padding=(12,7), relief='flat')
    style.map('TButton', background=[('disabled', BG), ('pressed','#2c3830'),('active','#28352c')],
              foreground=[('disabled','#73837a')], bordercolor=[('focus',ACCENT)])
    style.configure('Primary.TButton', background=ACCENT, foreground=INK,
                    darkcolor=ACCENT, lightcolor=ACCENT, bordercolor=ACCENT,
                    focuscolor=INK, font=('Helvetica Neue',13,'bold'))
    style.map('Primary.TButton', background=[('disabled','#28362b'),('pressed','#77cb51'),('active','#b3ff91')],
              foreground=[('disabled','#859487')])
    style.configure('TEntry', fieldbackground=FIELD, insertcolor=ACCENT, padding=6)
    style.configure('TCombobox', fieldbackground=FIELD, arrowcolor=ACCENT, padding=6,
                    selectbackground=ACCENT, selectforeground=INK)
    style.map('TCombobox', fieldbackground=[('readonly',FIELD),('disabled',PANEL)],
              foreground=[('disabled',MUTED),('readonly',TEXT)])
    root.option_add('*TCombobox*Listbox.background', FIELD)
    root.option_add('*TCombobox*Listbox.foreground', TEXT)
    root.option_add('*TCombobox*Listbox.selectBackground', ACCENT)
    root.option_add('*TCombobox*Listbox.selectForeground', INK)
    for name in ('TRadiobutton','TCheckbutton'):
        style.configure(name, background=PANEL, foreground=TEXT, indicatorbackground=FIELD,
                        indicatorcolor=FIELD, indicatormargin=(1,3,7,3))
        style.map(name, background=[('active','#26332a')], indicatorcolor=[('selected',ACCENT)])
    style.map('TRadiobutton', foreground=[('selected',ACCENT)], indicatorbackground=[('selected',ACCENT)])
    style.configure('TCheckbutton', background=BG)
    style.configure('Vertical.TScrollbar', troughcolor=FIELD, background=LINE, arrowcolor=MUTED)
    style.configure('Horizontal.TProgressbar', troughcolor=PANEL, background=ACCENT,
                    lightcolor=ACCENT, darkcolor=ACCENT, thickness=6)

def first_run(root, prefs):
    """Choose UI language before the two folders; save only the complete setup."""
    w=tk.Toplevel(root)
    w.title('Trascrivi')
    w.configure(background=BG)
    w.minsize(580,250)
    w.resizable(True,False)
    state={'step':0, 'language':prefs['ui_language'], 'models':''}
    outcome=[]
    def dismiss():
        w.destroy()
    w.protocol('WM_DELETE_WINDOW',dismiss)
    def draw():
        for child in w.winfo_children(): child.destroy()
        step=state['step']
        language=state['language']
        def tr(message): return translate(language,message)
        panel=ttk.Frame(w,padding=24)
        panel.pack(fill='both',expand=True)
        ttk.Label(panel,text=('1 / 3' if step==0 else f'{step+1} / 3'),style='Accent.TLabel').pack(anchor='w')
        if step==0:
            ttk.Label(panel,text='Lingua dell’interfaccia / Interface language',font=('Helvetica Neue',19,'bold')).pack(anchor='w',pady=(9,8))
            ttk.Label(panel,text='Scegli una lingua per i menu. / Choose the language for the menus.',style='Muted.TLabel',wraplength=550).pack(anchor='w')
            buttons=ttk.Frame(panel); buttons.pack(anchor='w',pady=(18,0))
            def set_language(code):
                state.update(step=1,language=code)
                draw()
            ttk.Button(buttons,text='Italiano',command=lambda:set_language('it'),style='Primary.TButton').pack(side='left',padx=(0,8))
            ttk.Button(buttons,text='English',command=lambda:set_language('en')).pack(side='left')
            ttk.Button(buttons,text='Annulla / Cancel',command=dismiss).pack(side='left',padx=(8,0))
            return
        model_step=step==1
        title=tr('Cartella dei modelli' if model_step else 'Cartella dei risultati')
        ttk.Label(panel,text=title,font=('Helvetica Neue',19,'bold')).pack(anchor='w',pady=(9,5))
        desc='Scegli dove tenere i modelli locali. Non verrà scaricato nulla.' if model_step else 'Scegli dove vuoi salvare i file TXT e PDF.'
        ttk.Label(panel,text=tr(desc),style='Muted.TLabel',wraplength=550).pack(anchor='w',pady=(0,12))
        default=preferenze.DEFAULT_ROOT if model_step else Path.home()/'Documents'/'Trascrizioni'
        current=state.get('models') if model_step else prefs.get('results_dir','')
        runtime_default=os.getenv('LEZIONI_MODELS') if model_step else ''
        hint=Path(prefs.get('models_root') or runtime_default or default).expanduser() if model_step else default
        path=tk.StringVar(value=(current or str(hint)) if (current or hint.is_dir()) else '')
        row=ttk.Frame(panel);row.pack(fill='x')
        ttk.Entry(row,textvariable=path).pack(side='left',fill='x',expand=True)
        def pick():
            p=Path(path.get()).expanduser() if path.get() else hint
            chosen=filedialog.askdirectory(parent=w,title=title,initialdir=str(p if p.is_dir() else Path.home()),mustexist=True)
            if chosen: path.set(chosen)
        ttk.Button(row,text=tr('Scegli…'),command=pick).pack(side='left',padx=(8,0))
        footer=ttk.Frame(panel);footer.pack(fill='x',pady=(14,0))
        def use_default():
            try:
                default.mkdir(parents=True,exist_ok=True)
                path.set(str(default))
            except OSError as exc: messagebox.showerror(tr('Cartella non disponibile'),str(exc),parent=w)
        def advance():
            value=path.get().strip()
            folder=Path(value).expanduser()
            if not value or not folder.is_dir():
                messagebox.showerror(tr('Cartella non disponibile'),tr('Scegli una cartella esistente oppure crea la cartella predefinita.'),parent=w)
                return
            if model_step:
                state.update(step=2,models=str(folder.resolve()))
                draw()
                return
            new={**prefs,'ui_language':language,'models_root':state['models'],
                 'results_dir':str(folder.resolve()),'onboarding_complete':True}
            try: preferenze.save(new)
            except OSError as exc:
                messagebox.showerror(tr('Impostazioni non salvate'),str(exc),parent=w)
                return
            outcome.append(new)
            dismiss()
        def back():
            state['step']=step-1
            if model_step: state['models']=path.get().strip()
            draw()
        ttk.Button(footer,text=tr('Indietro'),command=back).pack(side='left')
        ttk.Button(footer,text=tr('Usa cartella predefinita…'),command=use_default).pack(side='left',padx=(8,0))
        ttk.Button(footer,text=tr('Avanti' if model_step else 'Salva'),command=advance,style='Primary.TButton').pack(side='right')
        ttk.Button(footer,text=tr('Annulla'),command=dismiss).pack(side='right',padx=(0,8))
    draw()
    w.grab_set()
    root.wait_window(w)
    return outcome[0] if outcome else prefs

def start():
    global _UI_LANG
    snapshot=None
    while True:
        prefs=preferenze.load()
        _UI_LANG=prefs['ui_language']
        try:
            from tkinterdnd2 import DND_FILES, TkinterDnD
            root=TkinterDnD.Tk()
        except Exception:
            DND_FILES=None
            root=tk.Tk()
        root.title('Trascrivi')
        root.geometry('850x775')
        root.minsize(700,675)
        apply_theme(root)
        if snapshot is None and not prefs.get('onboarding_complete'):
            root.withdraw()
            prefs=first_run(root,prefs)
            _UI_LANG=prefs['ui_language']
            root.deiconify()
        ui=UI(root,DND_FILES,prefs,snapshot)
        root.mainloop()
        snapshot=ui.restart_snapshot
        if snapshot is None: return

class UI:
    def __init__(self, root, dnd, prefs, snapshot=None):
        self.root=root
        self.prefs=prefs
        self.restart_snapshot=None
        self.settings_window=None
        self.files=[]
        self.log=queue.Queue()
        self.process=None
        self.worker_active=False
        self.job_kind=None
        self.record_ready=False
        self.record_after=False
        self.started=None
        self.estimate_generation=0
        self.current_index=0
        self.finished_indices=set()
        self.job_files=()
        self.result_count=0
        self.failed_count=0
        self.cancel=threading.Event()
        self.mode=tk.StringVar(value=mode_title('sistema'))
        self.dest=tk.StringVar(value=prefs.get('results_dir') or str(Path.home()/'Documents'/'Trascrizioni'))
        self.format=tk.StringVar(value='entrambi')
        self.status=tk.StringVar(value=_('Aggiungi le lezioni, scegli la cartella e avvia la coda.'))
        self.queue_title=tk.StringVar(value=_('Coda lezioni · 0 file'))
        self.queue_position=tk.StringVar()
        self.percent=tk.DoubleVar(value=0)
        self.clock=tk.StringVar()
        self.estimate=tk.StringVar(value=_('Stima: aggiungi un file.'))
        self.auto_transcribe=tk.BooleanVar(value=False)
        self.buttons=[]

        f=ttk.Frame(root,padding=24)
        f.pack(fill='both',expand=True)
        f.columnconfigure(0,weight=1)
        f.rowconfigure(11,weight=2)
        header=ttk.Frame(f)
        header.grid(row=0,column=0,sticky='ew')
        ttk.Label(header,text='Trascrivi',font=('Helvetica Neue',27,'bold')).pack(side='left')
        self.button(header,_('Impostazioni…'),self.settings).pack(side='right')
        ttk.Label(header,text=_('●  LOCALE'),style='Accent.TLabel',font=('Helvetica Neue',10,'bold')).pack(side='right',padx=(4,14))
        ttk.Label(f,text=_('Audio e video locali. Le lingue disponibili dipendono dal motore.'),style='Muted.TLabel').grid(row=1,column=0,sticky='w',pady=(4,16))

        sources=ttk.Frame(f,style="Panel.TFrame",padding=(12,9))
        sources.grid(row=2,column=0,sticky='ew',pady=(0,12))
        sources.columnconfigure(0,weight=1)
        self.listbox=tk.Listbox(sources,height=4,selectmode=tk.EXTENDED,exportselection=False,
                                background=FIELD,foreground=TEXT,selectbackground=ACCENT,selectforeground=INK,
                                relief='flat',borderwidth=0,highlightthickness=1,
                                highlightbackground=LINE,highlightcolor=ACCENT,
                                font=('Helvetica Neue',12))
        scroll=ttk.Scrollbar(sources,orient='vertical',command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scroll.set)
        self.listbox.grid(row=1,column=0,columnspan=3,sticky='nsew',pady=(6,0))
        scroll.grid(row=1,column=3,sticky='ns',pady=(6,0))
        ttk.Label(sources,textvariable=self.queue_title,style='Panel.TLabel',font=('Helvetica Neue',12,'bold')).grid(row=0,column=0,sticky='w')
        self.button(sources,_('Aggiungi lezioni…'),self.add).grid(row=0,column=1,padx=(0,6))
        self.button(sources,_('Rimuovi selezionati'),self.remove).grid(row=0,column=2)
        hint=_('Trascina i file nell’elenco oppure selezionali insieme.') if dnd else _('Puoi selezionare più file nella stessa finestra.')
        ttk.Label(sources,text=hint,style='PanelMuted.TLabel').grid(row=2,column=0,columnspan=4,sticky='w',pady=(4,0))
        if dnd:
            self.listbox.drop_target_register(dnd)
            self.listbox.dnd_bind('<<Drop>>',lambda ev:self.add_paths(self.root.tk.splitlist(ev.data)))

        conf=ttk.Frame(f,style="Panel.TFrame",padding=(12,9))
        conf.grid(row=3,column=0,sticky='ew')
        conf.columnconfigure(1,weight=1)
        ttk.Label(conf,text=_('Modalità'),style='Panel.TLabel').grid(row=0,column=0,sticky='w',padx=(0,15))
        self.combo=ttk.Combobox(conf,textvariable=self.mode,values=[mode_title(k) for k in LABELS],state='readonly')
        self.combo.grid(row=0,column=1,sticky='ew')
        self.button(conf,_('Prepara modalità…'),self.prepare).grid(row=0,column=2,padx=(8,0))
        ttk.Label(conf,text=_('Cartella risultati'),style='Panel.TLabel').grid(row=1,column=0,sticky='w',pady=8,padx=(0,15))
        ttk.Entry(conf,textvariable=self.dest).grid(row=1,column=1,sticky='ew',pady=8)
        self.button(conf,_('Scegli cartella…'),self.choose_dest).grid(row=1,column=2,padx=(8,0))
        ttk.Label(conf,text=_('Lingua audio'),style='Panel.TLabel').grid(row=2,column=0,sticky='w')
        self.audio_language=tk.StringVar(value=LANGUAGES.get(prefs['audio_language'],LANGUAGES['it']))
        audio=ttk.Combobox(conf,textvariable=self.audio_language,values=list(LANGUAGES.values()),state='readonly',width=18)
        audio.grid(row=2,column=1,sticky='w',pady=(0,7))
        audio.bind('<<ComboboxSelected>>',self.save_audio_language)
        self.audio_combo=audio
        ttk.Label(conf,text=_('Esporta'),style='Panel.TLabel').grid(row=3,column=0,sticky='w')
        for n,(name,value) in enumerate(((_('TXT e PDF'),'entrambi'),(_('Solo TXT'),'txt'),(_('Solo PDF'),'pdf'),(_('Solo anteprima'),'nessuno'))):
            if n==0:
                exp=ttk.Frame(conf,style="Panel.TFrame")
                exp.grid(row=3,column=1,columnspan=2,sticky='w')
            ttk.Radiobutton(exp,text=name,value=value,variable=self.format).grid(row=0,column=n,padx=(0,8))

        self.combo.bind('<<ComboboxSelected>>',self.engine_changed)
        mic=ttk.Frame(f)
        mic.grid(row=4,column=0,sticky='ew',pady=(12,0))
        self.button(mic,_('Registra microfono…'),self.record).pack(side='left')
        ttk.Checkbutton(mic,text=_('Trascrivi dopo il salvataggio'),variable=self.auto_transcribe).pack(side='left',padx=(8,0))
        self.record_stop=ttk.Button(mic,text=_('Ferma e salva'),state='disabled',command=self.finish_record)
        self.record_stop.pack(side='right')

        actions=ttk.Frame(f)
        actions.grid(row=5,column=0,sticky='ew',pady=(15,5))
        self.button(actions,_('Avvia coda'),self.go).configure(style='Primary.TButton')
        self.buttons[-1].pack(side='left')
        self.stop=ttk.Button(actions,text=_('Interrompi'),command=self.stop_now,state='disabled')
        self.stop.pack(side='left',padx=(6,0))
        ttk.Button(actions,text=_('Apri cartella risultati'),command=self.open_out).pack(side='right')
        ttk.Progressbar(f,variable=self.percent,maximum=100).grid(row=6,column=0,sticky='ew',pady=(4,4))
        indicators=ttk.Frame(f)
        indicators.grid(row=7,column=0,sticky='ew',pady=(1,3))
        ttk.Label(indicators,textvariable=self.clock,font=('TkDefaultFont',11,'bold')).pack(side='left')
        ttk.Label(indicators,textvariable=self.estimate,style='Muted.TLabel').pack(side='right')
        ttk.Label(f,textvariable=self.queue_position).grid(row=8,column=0,sticky='w',pady=(0,4))
        ttk.Label(f,textvariable=self.status,wraplength=680,style='Muted.TLabel').grid(row=9,column=0,sticky='w',pady=(0,10))
        ttk.Label(f,text=_('Trascrizione'),font=('TkDefaultFont',12,'bold')).grid(row=10,column=0,sticky='w',pady=(0,5))
        self.result=ScrolledText(f,wrap='word',height=10,padx=12,pady=10,state='disabled',
                                 background=FIELD,foreground=TEXT,insertbackground=ACCENT,
                                 selectbackground=ACCENT,selectforeground=INK,
                                 relief='flat',borderwidth=0,highlightthickness=1,
                                 highlightbackground=LINE,highlightcolor=ACCENT,
                                 font=('Helvetica Neue',13))
        self.result.vbar.configure(background=LINE,troughcolor=FIELD,activebackground=MUTED)
        self.result.grid(row=11,column=0,sticky='nsew')
        root.after(100,self.consume)
        root.protocol('WM_DELETE_WINDOW',self.close)
        if snapshot:
            self.mode.set(mode_title(snapshot['mode']))
            self.dest.set(snapshot['dest'])
            self.format.set(snapshot['format'])
            self.auto_transcribe.set(snapshot['auto'])
            if snapshot['files']: self.add_paths(snapshot['files'])
        self.engine_changed()

    def engine_changed(self, _event=None):
        self.schedule_estimate()
        mode=self.selected()
        env=preferenze.environment(self.prefs)
        def resolve():
            try:
                # The child uses the paths selected in this window; no model is loaded.
                call=child_command(['lingue','--motore',mode])
                response=subprocess.run(call,env=env,capture_output=True,text=True,timeout=10)
                data=json.loads(response.stdout)
                if data.get('stato')=='ok': self.log.put({'evento':'lingue','motore':mode,'codes':list(data['lingue'])})
            except (OSError,ValueError,TypeError,subprocess.TimeoutExpired):
                pass
        threading.Thread(target=resolve,daemon=True).start()

    def audio_code(self):
        return next((code for code,label in LANGUAGES.items() if label==self.audio_language.get()),'it')

    def save_audio_language(self, _event=None):
        new={**self.prefs,'audio_language':self.audio_code()}
        try:
            preferenze.save(new)
        except OSError as exc:
            self.audio_language.set(LANGUAGES.get(self.prefs['audio_language'],LANGUAGES['it']))
            messagebox.showerror(_('Impostazioni non salvate'),str(exc),parent=self.root)
            return
        self.prefs=new

    def settings(self, first=False):
        if self.worker_active: return
        if self.settings_window is not None and self.settings_window.winfo_exists():
            self.settings_window.lift()
            return
        w=tk.Toplevel(self.root)
        self.settings_window=w
        w.title(_('Configura Trascrivi') if first else _('Impostazioni'))
        w.resizable(True,False)
        w.minsize(680,325)
        w.transient(self.root)
        w.configure(background=BG)
        w.grab_set()
        f=ttk.Frame(w,padding=18)
        f.pack(fill='both',expand=True)
        f.columnconfigure(1,weight=1)
        ttk.Label(f,text=_('Per i modelli locali scegli dove conservarli o indica i singoli modelli. Apple Speech non usa questa cartella.'),style='Muted.TLabel',wraplength=630).grid(row=0,column=0,columnspan=4,sticky='w',pady=(0,14))
        root=tk.StringVar(value=self.prefs.get('models_root') or os.getenv('LEZIONI_MODELS') or str(preferenze.DEFAULT_ROOT))
        quality=tk.StringVar(value=self.prefs.get('model_dirs',{}).get('qualita',''))
        nano=tk.StringVar(value=self.prefs.get('model_dirs',{}).get('leggero',''))
        lang=tk.StringVar(value=_UI_CHOICES[self.prefs['ui_language']])
        def pick(value, individual):
            p=Path(value.get()).expanduser()
            selected=filedialog.askdirectory(parent=w,title=_('Cartella locale dei modelli'),initialdir=str(p if p.is_dir() else Path.home()),mustexist=True)
            if selected:
                if individual and not (Path(selected)/'config.json').is_file():
                    messagebox.showerror(_('Modello non riconosciuto'),_('Seleziona la cartella del modello che contiene config.json.'),parent=w)
                else: value.set(selected)
        for row,title,value,individual in ((1,'Cartella principale dei modelli',root,False),(2,'Qualità · Cartella modello',quality,True),(3,'Leggero · Cartella modello',nano,True)):
            ttk.Label(f,text=_(title)).grid(row=row,column=0,sticky='w',padx=(0,10),pady=4)
            ttk.Entry(f,textvariable=value).grid(row=row,column=1,sticky='ew',pady=4)
            ttk.Button(f,text=_('Scegli…'),command=lambda v=value,i=individual:pick(v,i)).grid(row=row,column=2,padx=6)
            if individual: ttk.Button(f,text=_('Usa cartella principale'),command=lambda v=value:v.set('')).grid(row=row,column=3)
        ttk.Label(f,text=_('Lingua dell’interfaccia')).grid(row=4,column=0,sticky='w',pady=8)
        ttk.Combobox(f,textvariable=lang,values=list(_UI_CHOICES.values()),state='readonly').grid(row=4,column=1,sticky='w')
        controls=ttk.Frame(f)
        controls.grid(row=5,column=0,columnspan=4,sticky='ew',pady=(8,0))
        def default():
            if not messagebox.askyesno(_('Usa cartella predefinita…'),_('Crea la cartella locale predefinita? Non verrà scaricato alcun modello.'),parent=w): return
            try:
                preferenze.DEFAULT_ROOT.mkdir(parents=True,exist_ok=True)
                root.set(str(preferenze.DEFAULT_ROOT))
            except OSError as exc: messagebox.showerror(_('Cartella non disponibile'),str(exc),parent=w)
        def apply():
            picked=Path(root.get().strip()).expanduser()
            if not root.get().strip() or not picked.is_dir():
                messagebox.showerror(_('Cartella non disponibile'),_('Scegli una cartella esistente oppure crea la cartella predefinita.'),parent=w)
                return
            models={}
            for key,field in (('qualita',quality),('leggero',nano)):
                if field.get().strip():
                    folder=Path(field.get().strip()).expanduser()
                    if not (folder/'config.json').is_file():
                        messagebox.showerror(_('Modello non riconosciuto'),_('Seleziona la cartella del modello che contiene config.json.'),parent=w)
                        return
                    models[key]=str(folder.resolve())
            language=next(k for k,v in _UI_CHOICES.items() if v==lang.get())
            new={**self.prefs,'models_root':str(picked.resolve()),'model_dirs':models,'ui_language':language}
            try: preferenze.save(new)
            except OSError as exc:
                messagebox.showerror(_('Impostazioni non salvate'),str(exc),parent=w)
                return
            restart=language!=self.prefs['ui_language']
            self.prefs=new
            w.destroy()
            if restart:
                self.restart_snapshot={'mode':self.selected(),'dest':self.dest.get(),'format':self.format.get(),'auto':self.auto_transcribe.get(),'files':list(self.files)}
                self.root.destroy()
            else:
                self.engine_changed()
                self.status.set(_('Scelta salvata. Puoi cambiarla in Impostazioni.'))
        ttk.Button(controls,text=_('Usa cartella predefinita…'),command=default).pack(side='left')
        ttk.Button(controls,text=_('Salva'),command=apply,style='Primary.TButton').pack(side='right')
        ttk.Button(controls,text=_('Annulla'),command=w.destroy).pack(side='right',padx=(0,8))
        w.update_idletasks()
        w.geometry(f'+{max(0,self.root.winfo_rootx()+18)}+{max(40,self.root.winfo_rooty()+35)}')

    def local_ready(self,mode):
        if mode!='sistema' and not self.prefs.get('models_root'):
            self.status.set(_('Seleziona prima la cartella dei modelli in Impostazioni.'))
            self.settings(first=True)
            return False
        return True

    def button(self,where,text,command):
        b=ttk.Button(where,text=text,command=command)
        self.buttons.append(b)
        return b

    def add(self):
        names=filedialog.askopenfilenames(title=_('Seleziona le lezioni locali'),
                                           filetypes=[(_('Video e audio'),tuple('*'+x for x in sorted(EXT))),(_('Tutti i file'),'*')])
        self.add_paths(names)

    def add_paths(self,names):
        if self.worker_active: return
        rejected=[]
        for n in names:
            p=Path(n).expanduser().resolve()
            if p.suffix.lower() not in EXT or not p.is_file():
                rejected.append(p.name)
            elif p not in self.files:
                self.files.append(p);self.listbox.insert('end',p.name)
        if rejected: self.status.set(_('File non supportati: {items}',items=', '.join(rejected)))
        elif self.files: self.status.set(_('Lezioni in coda: {n}',n=len(self.files)))
        self.queue_title.set(_('Coda lezioni · {n} file',n=len(self.files)))
        self.schedule_estimate()

    def remove(self):
        for i in reversed(self.listbox.curselection()):
            self.listbox.delete(i);del self.files[i]
        self.status.set(_('Lezioni in coda: {n}',n=len(self.files)))
        self.queue_title.set(_('Coda lezioni · {n} file',n=len(self.files)))
        self.schedule_estimate()

    def choose_dest(self):
        p=filedialog.askdirectory(title=_('Cartella dei risultati'))
        if p:
            self.dest.set(p)
            new={**self.prefs,'results_dir':p}
            try:
                preferenze.save(new)
                self.prefs=new
            except OSError as exc:
                messagebox.showerror(_('Impostazioni non salvate'),str(exc),parent=self.root)

    def open_out(self):
        p=Path(self.dest.get()).expanduser().resolve()
        if not p.is_dir():
            messagebox.showinfo(_('Nessuna cartella'),_('La cartella sarà creata con il primo salvataggio.'))
            return
        subprocess.Popen(['open' if sys.platform=='darwin' else 'xdg-open',str(p)])

    def selected(self):
        return next(key for key,val in LABELS.items() if mode_title(key)==self.mode.get())

    def prepare(self):
        m=self.selected()
        if not self.local_ready(m): return
        text=(_('Apple può scaricare la risorsa per la lingua selezionata, gestita da macOS.')
              if m=='sistema' else _('Scarica i pesi del modello selezionato. Nessuna registrazione verrà inviata.'))
        if messagebox.askokcancel(_('Preparare la modalità?'),text):
            self.launch(['prepara',m,'--lingua',self.audio_code()])

    def go(self):
        if not self.files:
            self.status.set(_('Aggiungi almeno un file MP4, MP3 o audio.'))
            return
        if not self.dest.get().strip():
            self.status.set(_('Scegli la cartella di destinazione.'))
            return
        self.result.configure(state='normal');self.result.delete('1.0','end');self.result.configure(state='disabled')
        self.start_queue(self.files,self.dest.get())

    def start_queue(self, files, dest):
        mode=self.selected()
        if not self.local_ready(mode): return
        self.launch(['trascrivi','--avanzamento','--motore',mode,'--lingua',self.audio_code(),'--output',dest,
                     '--formato',self.format.get(),'--',*[str(p) for p in files]])


    def schedule_estimate(self):
        self.estimate_generation+=1
        gen=self.estimate_generation
        paths=tuple(self.files)
        mode=self.selected()
        if not paths:
            self.estimate.set(_('Stima: aggiungi un file.'))
            return
        if estimate(1,mode) is None:
            self.estimate.set(_('Stima non disponibile: modalità non misurata.'))
            return
        self.estimate.set(_('Calcolo la stima locale…'))
        def work():
            try:
                seconds=sum(duration(p) for p in paths)
                prediction=estimate(seconds,mode)
                if prediction is None: raise ValueError()
                scope=f' ({len(paths)} file)' if len(paths)>1 else ''
                msg=_('Stima indicativa{scope}: ≈ {time}',scope=scope,time=elapsed_label(prediction))
            except Exception:
                msg=_('Stima non disponibile per questi file.')
            self.log.put({'evento':'stima','generazione':gen,'messaggio':msg})
        threading.Thread(target=work,daemon=True).start()

    def record(self):
        if self.worker_active: return
        default=Path(self.dest.get() or Path.home()/'Documents').expanduser()
        where=filedialog.asksaveasfilename(title=_('Dove salvare la registrazione?'),
            initialdir=str(default) if default.is_dir() else str(Path.home()/'Documents'),
            initialfile=datetime.now().strftime(_('Registrazione %Y-%m-%d %H-%M-%S.m4a')),
            defaultextension='.m4a',filetypes=[('Audio M4A','*.m4a')])
        if not where: return
        if Path(where).exists():
            self.status.set(_('Scegli un nome nuovo per non sovrascrivere una registrazione.'))
            return
        self.record_after=self.auto_transcribe.get()
        self.launch(['registra',where])

    def finish_record(self):
        proc=self.process
        if not self.record_ready or proc is None or proc.stdin is None: return
        self.record_stop.configure(state='disabled')
        try:
            proc.stdin.write('\n')
            proc.stdin.flush()
        except (BrokenPipeError,ValueError):
            self.status.set(_('La registrazione è già terminata.'))

    def launch(self,args):
        if self.worker_active: return
        self.worker_active=True
        self.job_kind=args[0]
        self.record_ready=False
        self.result_count=0
        self.failed_count=0
        self.current_index=0
        self.finished_indices=set()
        self.job_files=tuple(Path(p) for p in args[args.index('--')+1:]) if self.job_kind=='trascrivi' else ()
        self.queue_position.set(_('0/{n} elaborati',n=len(self.job_files)) if self.job_files else '')
        self.cancel.clear()
        self.percent.set(0)
        self.started=time.monotonic() if self.job_kind=='trascrivi' else None
        self.clock.set('')
        self.status.set(_('Attendo il microfono…') if self.job_kind=='registra' else _('Avvio…'))
        self.combo.configure(state='disabled')
        self.audio_combo.configure(state='disabled')
        for b in self.buttons: b.configure(state='disabled')
        self.stop.configure(state='normal')

        env=preferenze.environment(self.prefs)
        def work():
            try:
                # One subprocess and process group, no relaunch or login item.
                with subprocess.Popen(child_command(args),
                                      stdout=subprocess.PIPE,stderr=subprocess.PIPE, text=True,
                                      stdin=subprocess.PIPE if args[0]=='registra' else subprocess.DEVNULL,
                                      start_new_session=True,bufsize=1,env=env) as pipe:
                    self.process=pipe
                    if self.cancel.is_set(): self.signal_group()
                    def read(handle,normal=False):
                        for line in handle:
                            try: data=json.loads(line)
                            except json.JSONDecodeError: continue
                            if isinstance(data,dict) and (normal or data.get('evento')=='avanzamento'):
                                self.log.put(data)
                    er=threading.Thread(target=read,args=(pipe.stderr,),daemon=True)
                    er.start();read(pipe.stdout,True);er.join()
                    code=pipe.wait()
            except Exception as e:
                self.log.put({'stato':'errore','errore':str(e)})
                code=1
            self.process=None
            self.log.put({'evento':'chiuso','codice':code})
        threading.Thread(target=work,daemon=True).start()

    def signal_group(self):
        pipe=self.process
        if pipe is not None and pipe.poll() is None:
            if self.job_kind=='registra' and self.record_ready and pipe.stdin is not None:
                # EOF means cancel, never save a recording the user did not confirm.
                try: pipe.stdin.close()
                except OSError: pass
                return
            try: os.killpg(pipe.pid,signal.SIGINT)
            except ProcessLookupError: pass

    def stop_now(self):
        self.cancel.set()
        self.signal_group()
        self.status.set(_('Interruzione in corso… I risultati già salvati restano disponibili.'))

    def close(self):
        if self.worker_active and not messagebox.askyesno(_('Trascrizione in corso'),_('Interrompere ed uscire?')): return
        self.cancel.set();self.signal_group();self.root.destroy()

    def update_queue_progress(self,data,completed=False):
        if not self.job_files or not data.get('indice'): return
        i,n=data['indice'],data['totale']
        if completed: self.finished_indices.add(i)
        elif i in self.finished_indices: return
        fraction=i/n if completed else data['frazione_coda']
        self.percent.set(max(self.percent.get(),min(100,100*fraction)))
        # stdout results and stderr progress are consumed by two readers; do
        # not move the label backwards if a result arrives out of order.
        if i>=self.current_index:
            self.current_index=i
            suffix=_('elaborato') if completed else _('in lavorazione')
            self.queue_position.set(_('File {i}/{n} · {suffix} · {file}',i=i,n=n,suffix=suffix,file=Path(data['file']).name))
            if not completed: self.status.set(_('Trascrizione in corso. I risultati si salvano file per file.'))

    def consume(self):
        saved=None
        try:
            while True:
                data=self.log.get_nowait(); what=data.get('evento')
                if what=='lingue':
                    if data['motore']==self.selected() and data['codes']:
                        options=[LANGUAGES[k] for k in data['codes'] if k in LANGUAGES]
                        if options: self.audio_combo.configure(values=options)
                        if options and self.audio_language.get() not in options:
                            self.audio_language.set(options[0])
                elif what=='stima':
                    if data['generazione']==self.estimate_generation: self.estimate.set(data['messaggio'])
                elif what=='registrazione_avviata':
                    self.record_ready=True
                    self.started=time.monotonic()
                    self.status.set(_('Registrazione in corso. Premi “Ferma e salva” al termine.'))
                    self.record_stop.configure(state='normal')
                elif what=='avanzamento':
                    self.update_queue_progress(data)
                elif what=='chiuso':
                    span=time.monotonic()-self.started if self.started is not None else 0
                    self.worker_active=False
                    self.record_ready=False
                    self.started=None
                    self.stop.configure(state='disabled')
                    self.record_stop.configure(state='disabled')
                    self.combo.configure(state='readonly')
                    self.audio_combo.configure(state='readonly')
                    for b in self.buttons: b.configure(state='normal')
                    if self.cancel.is_set():
                        self.status.set(_('Operazione interrotta.'))
                        if self.job_files:
                            self.queue_position.set(_('Fermata: {ok}/{total} riusciti. I file già salvati restano disponibili.',ok=self.result_count,total=len(self.job_files)))
                        self.clock.set('')
                    elif self.job_kind=='trascrivi':
                        count=self.result_count+self.failed_count
                        total=len(self.job_files)
                        self.queue_position.set(_('Coda conclusa: {ok} riusciti, {bad} con errore',ok=self.result_count,bad=self.failed_count) if count==total else _('Coda interrotta: {count}/{total} elaborati',count=count,total=total))
                        if data['codice']==0 and self.result_count:
                            label=_('Trascritta in') if self.result_count==1 else _('{n} lezioni trascritte in',n=self.result_count)
                            self.clock.set(f'{label}: {elapsed_label(span)}')
                        elif self.result_count:
                            self.clock.set(_('Coda conclusa: {ok} riuscite, {bad} con errore.',ok=self.result_count,bad=self.failed_count))
                        else:
                            self.clock.set('')
                    elif self.job_kind=='registra' and not saved:
                        self.clock.set('')
                    if data['codice']!=0 and not self.cancel.is_set() and self.failed_count==0:
                        self.status.set(_('Processo terminato con codice {code}.',code=data['codice']))
                elif data.get('stato')=='ok' and 'audio' in data:
                    saved=data
                    self.status.set(_('Audio salvato: ')+Path(data['audio']).name)
                    self.clock.set(_('Registrata in: ')+elapsed_label(data['secondi']))
                elif data.get('stato')=='ok':
                    self.result_count+=1
                    self.update_queue_progress(data,completed=True)
                    if data.get('indice',0)>=self.current_index:
                        label=_('Salvato: ') if data.get('output') else _('Trascritto: ')
                        self.status.set(label+Path(data['file']).name)
                    self.result.configure(state='normal')
                    self.result.insert('end',Path(data['file']).name+'\n\n'+data['testo']+'\n\n')
                    self.result.configure(state='disabled')
                elif data.get('stato')=='pronto':
                    self.percent.set(100)
                    self.status.set(_('Modalità pronta: ')+mode_title(data['motore']))
                elif data.get('stato')=='errore':
                    self.failed_count+=1
                    self.update_queue_progress(data,completed=True)
                    reason=data.get('errore',_('non disponibile'))
                    failed=Path(data['file']).name+': ' if data.get('file') else ''
                    if not data.get('indice') or data['indice']>=self.current_index:
                        self.status.set((_('Errore: ')+failed+reason)[:400])
                    self.result.configure(state='normal')
                    self.result.insert('end',_('Errore: ')+failed+reason+'\n\n')
                    self.result.configure(state='disabled')
        except queue.Empty: pass
        if saved:
            # Add the audio to the normal queue and preserve the original even if transcription fails.
            if self.worker_active:
                self.saved_waiting=saved
            else:
                self.enqueue_recording(saved)
        elif not self.worker_active and getattr(self,'saved_waiting',None):
            saved=self.saved_waiting; self.saved_waiting=None
            self.enqueue_recording(saved)
        if self.worker_active and self.started is not None:
            now=time.monotonic()
            spin='◐◓◑◒'[int(now*8)%4]
            what=_('Registrazione') if self.job_kind=='registra' else _('Trascrizione')
            self.clock.set(spin+'  '+_('{kind} in corso: {time}',kind=what,time=elapsed_label(now-self.started)))
        self.root.after(100,self.consume)

    def enqueue_recording(self,saved):
        self.add_paths([saved['audio']])
        self.status.set(_('Audio salvato: ')+Path(saved['audio']).name)
        self.clock.set(_('Registrata in: ')+elapsed_label(saved['secondi']))
        if self.record_after and not self.cancel.is_set():
            dest=self.dest.get().strip() or str(Path(saved['audio']).parent)
            self.start_queue([saved['audio']],dest)
