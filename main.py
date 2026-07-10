#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BESHOY MAGDY — AI Terminal  v4.0
VS Code Style · Fully Resizable
"""
import sys, os, json, uuid, re, time, datetime, shutil, subprocess
from pathlib import Path

def _pip(pkg):
    try: __import__(pkg)
    except ImportError:
        subprocess.check_call([sys.executable,"-m","pip","install",pkg,"--quiet"])

_pip("PyQt5"); _pip("requests")

from PyQt5.QtWidgets import *
from PyQt5.QtCore    import *
from PyQt5.QtGui     import *
import requests

APP   = "BESHOY MAGDY"
VER   = "4.0"
DATA  = Path.home() / ".bm_ai_v4"
CONVS = DATA / "conversations"
FONTS = DATA / "fonts"
CFG   = DATA / "settings.json"
for d in (DATA, CONVS, FONTS): d.mkdir(parents=True, exist_ok=True)

# ── Providers ───────────────────────────────────────────────
PROVIDERS = {
    "anthropic": {"label":"Anthropic (Claude)","url":"https://api.anthropic.com/v1/messages",
                  "models":["claude-opus-4-5","claude-sonnet-4-5","claude-haiku-3-5"],"fmt":"anthropic",
                  "key_url":"https://console.anthropic.com/settings/keys","ph":"sk-ant-api03-…"},
    "openai":    {"label":"OpenAI","url":"https://api.openai.com/v1/chat/completions",
                  "models":["gpt-4o","gpt-4o-mini","gpt-4-turbo","gpt-3.5-turbo"],"fmt":"openai",
                  "key_url":"https://platform.openai.com/api-keys","ph":"sk-…"},
    "google":    {"label":"Google Gemini","url":"https://generativelanguage.googleapis.com",
                  "models":["gemini-2.0-flash","gemini-1.5-pro","gemini-1.5-flash","gemini-1.5-flash-8b"],
                  "fmt":"google","key_url":"https://aistudio.google.com/app/apikey","ph":"AIza…"},
    "groq":      {"label":"Groq","url":"https://api.groq.com/openai/v1/chat/completions",
                  "models":["llama-3.3-70b-versatile","mixtral-8x7b-32768","gemma2-9b-it"],"fmt":"openai",
                  "key_url":"https://console.groq.com/keys","ph":"gsk_…"},
    "ollama":    {"label":"Ollama (Local)","url":"http://localhost:11434/api/chat",
                  "models":["llama3.1","llama3","mistral","phi3","codellama"],"fmt":"ollama",
                  "key_url":"","ph":"(no key needed)"},
    "custom":    {"label":"Custom API","url":"","models":[],"fmt":"openai","key_url":"","ph":"api-key"},
}

# ── Default: VS Code Dark+ (Gray) ───────────────────────────
DEF_COLORS = {
    "bg":        "#1e1e1e",  # editor background
    "panel":     "#252526",  # sidebar / panels
    "actbar":    "#333333",  # activity bar
    "card":      "#2d2d2d",  # inputs, cards
    "border":    "#3c3c3c",  # borders
    "text":      "#d4d4d4",  # primary text
    "sub":       "#858585",  # secondary text
    "accent":    "#4fc3f7",  # blue accent
    "accent2":   "#c586c0",  # purple accent
    "user_bg":   "#0a2440",  # user message bg
    "user_bd":   "#4fc3f7",  # user message left border
    "ai_bg":     "transparent", # AI message bg
    "ai_bd":     "transparent",
    "code_bg":   "#1a1a1a",  # code block bg
    "code_bd":   "#3c3c3c",
    "status":    "#007acc",  # status bar (VS Code blue)
    "status_txt":"#ffffff",
    "input_bg":  "#3c3c3c",
    "green":     "#4ec9b0",
    "red":       "#f44747",
    "yellow":    "#dcdcaa",
}

DEF_LAYOUT = {"font_size":13,"radius":4,"sidebar_w":260,"chat_w":900,"padding":20,"input_h":110}
DEF_TYPO   = {"font_ui":"Segoe UI","font_mono":"Consolas"}
DEF_APP    = {"models":[],"active_model":None,"show_ts":True,"stream":True,"auto_scroll":True}

PRESETS = {
    "VS Code Dark+ (Default)": dict(DEF_COLORS),
    "GitHub Dark": {
        "bg":"#0d1117","panel":"#161b22","actbar":"#010409","card":"#21262d","border":"#30363d",
        "text":"#e6edf3","sub":"#7d8590","accent":"#58a6ff","accent2":"#bc8cff",
        "user_bg":"#0c2d6b","user_bd":"#58a6ff","ai_bg":"transparent","ai_bd":"transparent",
        "code_bg":"#161b22","code_bd":"#30363d","status":"#161b22","status_txt":"#7d8590",
        "input_bg":"#21262d","green":"#3fb950","red":"#f85149","yellow":"#d29922",
    },
    "Monokai": {
        "bg":"#272822","panel":"#1e1f1c","actbar":"#1a1b18","card":"#3e3d32","border":"#49483e",
        "text":"#f8f8f2","sub":"#75715e","accent":"#66d9e8","accent2":"#ae81ff",
        "user_bg":"#1a2a1a","user_bd":"#a6e22e","ai_bg":"transparent","ai_bd":"transparent",
        "code_bg":"#1e1f1c","code_bd":"#49483e","status":"#49483e","status_txt":"#f8f8f2",
        "input_bg":"#3e3d32","green":"#a6e22e","red":"#f92672","yellow":"#e6db74",
    },
    "Ayu Dark": {
        "bg":"#0b0e14","panel":"#0d1017","actbar":"#060810","card":"#131721","border":"#1f2430",
        "text":"#bfbdb6","sub":"#5c6773","accent":"#59c2ff","accent2":"#ffb454",
        "user_bg":"#0d2442","user_bd":"#59c2ff","ai_bg":"transparent","ai_bd":"transparent",
        "code_bg":"#080b11","code_bd":"#1f2430","status":"#060810","status_txt":"#5c6773",
        "input_bg":"#131721","green":"#aad94c","red":"#ff6a62","yellow":"#ffb454",
    },
    "One Dark Pro": {
        "bg":"#282c34","panel":"#21252b","actbar":"#1a1d23","card":"#2c313c","border":"#3b4048",
        "text":"#abb2bf","sub":"#5c6370","accent":"#61afef","accent2":"#c678dd",
        "user_bg":"#0e2040","user_bd":"#61afef","ai_bg":"transparent","ai_bd":"transparent",
        "code_bg":"#21252b","code_bd":"#3b4048","status":"#21252b","status_txt":"#5c6370",
        "input_bg":"#2c313c","green":"#98c379","red":"#e06c75","yellow":"#e5c07b",
    },
}

import copy

class S:
    _c = copy.deepcopy(DEF_COLORS)
    _l = copy.deepcopy(DEF_LAYOUT)
    _t = copy.deepcopy(DEF_TYPO)
    _a = copy.deepcopy(DEF_APP)

    @classmethod
    def load(cls):
        try:
            if CFG.exists():
                d = json.loads(CFG.read_text("utf-8"))
                cls._c.update(d.get("colors",{}))
                cls._l.update(d.get("layout",{}))
                cls._t.update(d.get("typo",{}))
                cls._a.update(d.get("app",{}))
        except: pass
        try:
            for f in FONTS.iterdir():
                if f.suffix.lower() in(".ttf",".otf"): QFontDatabase.addApplicationFont(str(f))
        except: pass

    @classmethod
    def save(cls):
        try:
            CFG.write_text(json.dumps({"colors":cls._c,"layout":cls._l,"typo":cls._t,"app":cls._a},indent=2),"utf-8")
        except: pass

    @classmethod
    def c(cls,k,d=""): return cls._c.get(k,d)
    @classmethod
    def l(cls,k,d=0): return cls._l.get(k,d)
    @classmethod
    def t(cls,k,d=""): return cls._t.get(k,d)
    @classmethod
    def a(cls,k,d=None): return cls._a.get(k,d)

    @classmethod
    def set_c(cls,k,v): cls._c[k]=v; cls.save()
    @classmethod
    def set_l(cls,k,v): cls._l[k]=v; cls.save()
    @classmethod
    def set_t(cls,k,v): cls._t[k]=v; cls.save()
    @classmethod
    def set_a(cls,k,v): cls._a[k]=v; cls.save()

    @classmethod
    def preset(cls,name):
        if name in PRESETS: cls._c.update(PRESETS[name]); cls.save()

    @classmethod
    def models(cls): return cls._a.get("models",[])
    @classmethod
    def active(cls):
        aid=cls._a.get("active_model")
        for m in cls.models():
            if m.get("id")==aid: return m
        ms=cls.models(); return ms[0] if ms else None
    @classmethod
    def add_model(cls,m):
        m["id"]=str(uuid.uuid4()); cls._a.setdefault("models",[]).append(m); cls.save(); return m["id"]
    @classmethod
    def del_model(cls,mid):
        cls._a["models"]=[x for x in cls.models() if x.get("id")!=mid]; cls.save()

# ── DB ──────────────────────────────────────────────────────
class DB:
    @staticmethod
    def new(model=None,folder=""):
        now=datetime.datetime.now()
        c={"id":str(uuid.uuid4()),"name":f"Chat {now.strftime('%d/%m %H:%M')}",
           "created":now.isoformat(),"updated":now.isoformat(),"model":model or {},"folder":folder,"messages":[]}
        DB._w(c); return c
    @staticmethod
    def all():
        out=[]
        try:
            for f in sorted(CONVS.iterdir(),key=lambda p:p.stat().st_mtime,reverse=True):
                if f.suffix==".json":
                    try: out.append(json.loads(f.read_text("utf-8")))
                    except: pass
        except: pass
        return out
    @staticmethod
    def get(cid):
        p=CONVS/f"{cid}.json"
        return json.loads(p.read_text("utf-8")) if p.exists() else None
    @staticmethod
    def save(c): c["updated"]=datetime.datetime.now().isoformat(); DB._w(c)
    @staticmethod
    def delete(cid):
        p=CONVS/f"{cid}.json"
        if p.exists(): p.unlink()
    @staticmethod
    def rename(cid,name):
        c=DB.get(cid)
        if c: c["name"]=name; DB._w(c)
    @staticmethod
    def add_msg(c,role,content):
        m={"id":str(uuid.uuid4()),"role":role,"content":content,"ts":datetime.datetime.now().isoformat()}
        c["messages"].append(m); DB.save(c); return m
    @staticmethod
    def _w(c): (CONVS/f"{c['id']}.json").write_text(json.dumps(c,indent=2,ensure_ascii=False),"utf-8")

# ── CSS ─────────────────────────────────────────────────────
def make_css():
    c=S._c; fs=S.l("font_size"); r=S.l("radius"); ui=S.t("font_ui"); mono=S.t("font_mono")
    return f"""
QMainWindow,QDialog {{ background:{c['bg']}; color:{c['text']}; font-family:"{ui}"; font-size:{fs}px; }}
QWidget {{ color:{c['text']}; font-family:"{ui}"; font-size:{fs}px; background:transparent; }}
QSplitter {{ background:{c['bg']}; }}
QSplitter::handle:horizontal {{ background:{c['border']}; width:1px; }}
QSplitter::handle:vertical   {{ background:{c['border']}; height:4px; }}
QSplitter::handle:vertical:hover {{ background:{c['accent']}; }}
QSplitter::handle:horizontal:hover {{ background:{c['accent']}; }}

QScrollBar:vertical {{ background:{c['panel']}; width:8px; margin:0; border:none; }}
QScrollBar::handle:vertical {{ background:{c['border']}; border-radius:4px; min-height:20px; margin:1px; }}
QScrollBar::handle:vertical:hover {{ background:{c['sub']}; }}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {{ height:0; }}
QScrollBar:horizontal {{ background:{c['panel']}; height:8px; margin:0; border:none; }}
QScrollBar::handle:horizontal {{ background:{c['border']}; border-radius:4px; min-width:20px; margin:1px; }}
QScrollBar::handle:horizontal:hover {{ background:{c['sub']}; }}
QScrollBar::add-line:horizontal,QScrollBar::sub-line:horizontal {{ width:0; }}

QLineEdit {{ background:{c['input_bg']}; color:{c['text']}; border:1px solid {c['border']}; border-radius:{r}px; padding:7px 11px; font-size:{fs}px; selection-background-color:{c['accent']}; selection-color:#000; }}
QLineEdit:focus {{ border-color:{c['accent']}; outline:none; }}
QTextEdit,QPlainTextEdit {{ background:{c['input_bg']}; color:{c['text']}; border:1px solid {c['border']}; border-radius:{r}px; padding:9px 11px; font-size:{fs}px; selection-background-color:{c['accent']}; selection-color:#000; }}
QTextEdit:focus,QPlainTextEdit:focus {{ border-color:{c['accent']}; }}

QComboBox {{ background:{c['card']}; color:{c['text']}; border:1px solid {c['border']}; border-radius:{r}px; padding:6px 11px; font-size:{fs}px; min-width:120px; }}
QComboBox:hover {{ border-color:{c['accent']}; }}
QComboBox::drop-down {{ border:none; width:22px; }}
QComboBox::down-arrow {{ border-left:4px solid transparent; border-right:4px solid transparent; border-top:5px solid {c['sub']}; margin-right:7px; }}
QComboBox QAbstractItemView {{ background:{c['card']}; color:{c['text']}; border:1px solid {c['border']}; selection-background-color:{c['accent']}; selection-color:#000; padding:3px; outline:none; }}
QComboBox QAbstractItemView::item {{ padding:7px 11px; margin:1px; border-radius:{max(r-2,2)}px; }}

QPushButton {{ background:{c['card']}; color:{c['text']}; border:1px solid {c['border']}; border-radius:{r}px; padding:6px 14px; font-size:{fs}px; font-family:"{ui}"; min-height:28px; }}
QPushButton:hover {{ border-color:{c['accent']}; color:{c['accent']}; }}
QPushButton:pressed {{ background:{c['panel']}; }}
QPushButton:disabled {{ color:{c['sub']}; border-color:{c['border']}; }}
QPushButton#primary {{ background:{c['accent']}; color:#000; border:none; font-weight:700; }}
QPushButton#primary:hover {{ background:{c['accent2']}; color:#fff; }}
QPushButton#flat  {{ background:transparent; border:none; color:{c['sub']}; padding:5px 8px; min-height:0; }}
QPushButton#flat:hover {{ color:{c['text']}; background:{c['card']}; border-radius:{r}px; }}
QPushButton#danger {{ background:transparent; color:{c['red']}; border:1px solid {c['red']}; }}
QPushButton#danger:hover {{ background:#2a0808; }}

QCheckBox {{ color:{c['text']}; spacing:9px; }}
QCheckBox::indicator {{ width:15px; height:15px; border-radius:3px; border:1px solid {c['border']}; background:{c['input_bg']}; }}
QCheckBox::indicator:checked {{ background:{c['accent']}; border-color:{c['accent']}; image:none; }}

QSpinBox {{ background:{c['input_bg']}; color:{c['text']}; border:1px solid {c['border']}; border-radius:{r}px; padding:6px 11px; font-size:{fs}px; min-height:28px; }}
QSpinBox:focus {{ border-color:{c['accent']}; }}
QSpinBox::up-button,QSpinBox::down-button {{ width:16px; border:none; background:transparent; }}
QSpinBox::up-arrow {{ border-left:3px solid transparent; border-right:3px solid transparent; border-bottom:4px solid {c['sub']}; }}
QSpinBox::down-arrow {{ border-left:3px solid transparent; border-right:3px solid transparent; border-top:4px solid {c['sub']}; }}

QSlider::groove:horizontal {{ height:3px; background:{c['border']}; border-radius:2px; }}
QSlider::handle:horizontal {{ background:{c['accent']}; width:13px; height:13px; margin:-5px 0; border-radius:6px; }}
QSlider::sub-page:horizontal {{ background:{c['accent']}; border-radius:2px; }}

QTabWidget::pane {{ border:none; background:{c['panel']}; }}
QTabBar::tab {{ background:transparent; color:{c['sub']}; border:none; border-bottom:2px solid transparent; padding:8px 14px; font-size:{fs-1}px; }}
QTabBar::tab:selected {{ color:{c['accent']}; border-bottom:2px solid {c['accent']}; }}
QTabBar::tab:hover {{ color:{c['text']}; }}

QListWidget {{ background:transparent; border:none; outline:none; }}
QListWidget::item {{ padding:8px 10px; border-radius:{r}px; margin:1px 3px; color:{c['sub']}; }}
QListWidget::item:hover {{ background:{c['card']}; color:{c['text']}; }}
QListWidget::item:selected {{ background:{c['card']}; color:{c['accent']}; }}

QMenu {{ background:{c['card']}; color:{c['text']}; border:1px solid {c['border']}; border-radius:{r}px; padding:4px; }}
QMenu::item {{ padding:7px 13px; border-radius:{max(r-2,2)}px; }}
QMenu::item:selected {{ background:{c['panel']}; color:{c['accent']}; }}
QMenu::separator {{ height:1px; background:{c['border']}; margin:3px 7px; }}
QToolTip {{ background:{c['card']}; color:{c['text']}; border:1px solid {c['border']}; padding:5px 8px; border-radius:{r}px; font-size:{fs-1}px; }}
QScrollArea {{ border:none; background:transparent; }}
"""

# ── API Worker ──────────────────────────────────────────────
class APIWorker(QThread):
    chunk=pyqtSignal(str); done=pyqtSignal(str); err=pyqtSignal(str)
    def __init__(self,model,messages,system=""):
        super().__init__(); self.model=model; self.messages=messages; self.system=system; self._buf=""
    def run(self):
        try:
            p   = self.model.get("provider","openai")
            fmt = PROVIDERS.get(p,{}).get("fmt","openai")
            ak  = self.model.get("api_key","").strip()
            mn  = self.model.get("model_name","").strip()
            bu  = self.model.get("base_url","").strip() or PROVIDERS.get(p,{}).get("url","")
            if not mn:
                self.err.emit("❌  No model name set.\n\nGo to Settings → Models and check your model configuration."); return
            if fmt=="anthropic": self._anthropic(ak,mn,bu)
            elif fmt=="google":  self._google(ak,mn)
            elif fmt=="ollama":  self._ollama(bu,mn)
            else:                self._openai(ak,mn,bu)
        except requests.exceptions.ConnectionError as e:
            self.err.emit(f"❌  Connection failed.\n\nCannot reach the API server.\nCheck your internet connection.\n\nDetails: {e}")
        except requests.exceptions.Timeout:
            self.err.emit("❌  Request timed out.\n\nThe server took too long to respond. Try again.")
        except Exception as e:
            self.err.emit(f"❌  Unexpected error:\n\n{type(e).__name__}: {e}")

    def _e(self,t):
        if t: self._buf+=t; self.chunk.emit(t)

    def _check(self,r,provider):
        if r.status_code==200: return True
        try: detail=r.json()
        except: detail={"raw":r.text[:400]}
        msgs={
            401:f"❌  Invalid API key for {provider}.\n\nDouble-check your key in Settings → Models → Edit.\nGet a new key at: {PROVIDERS.get(provider,{}).get('key_url','')}",
            403:f"❌  Access denied ({provider}).\n\nYour account may not have access to this model.",
            404:f"❌  Model not found: '{self.model.get('model_name','')}'\n\nCheck the exact model name. For Google Gemini use:\n  gemini-2.0-flash\n  gemini-1.5-pro\n  gemini-1.5-flash",
            429:f"❌  Rate limit exceeded ({provider}).\n\nWait a moment and try again.",
        }
        self.err.emit(msgs.get(r.status_code,f"❌  API Error {r.status_code} ({provider})\n\n{json.dumps(detail,indent=2)[:500]}"))
        return False

    def _anthropic(self,ak,mn,url):
        if not ak: self.err.emit("❌  No API key.\n\nAdd your Anthropic API key in Settings → Models."); return
        hdrs={"x-api-key":ak,"anthropic-version":"2023-06-01","content-type":"application/json"}
        msgs=[{"role":"user" if m["role"]=="user" else "assistant","content":m["content"]} for m in self.messages]
        body={"model":mn,"max_tokens":4096,"messages":msgs,"stream":True}
        if self.system: body["system"]=self.system
        r=requests.post(url,headers=hdrs,json=body,stream=True,timeout=60)
        if not self._check(r,"anthropic"): return
        for line in r.iter_lines():
            if not line: continue
            l=line.decode("utf-8","replace")
            if l.startswith("data: "):
                ds=l[6:]
                if ds=="[DONE]": break
                try:
                    d=json.loads(ds)
                    if d.get("type")=="content_block_delta": self._e(d.get("delta",{}).get("text",""))
                except: pass
        self.done.emit(self._buf)

    def _openai(self,ak,mn,url):
        if not url: url="https://api.openai.com/v1/chat/completions"
        if not ak and "openai.com" in url: self.err.emit("❌  No API key.\n\nAdd your OpenAI API key in Settings → Models."); return
        hdrs={"Authorization":f"Bearer {ak}","Content-Type":"application/json"}
        msgs=[{"role":"system","content":self.system}] if self.system else []
        msgs+=[{"role":m["role"],"content":m["content"]} for m in self.messages]
        r=requests.post(url,headers=hdrs,json={"model":mn,"messages":msgs,"stream":True,"max_tokens":4096},stream=True,timeout=60)
        if not self._check(r,"openai"): return
        for line in r.iter_lines():
            if not line: continue
            l=line.decode("utf-8","replace")
            if l.startswith("data: "):
                ds=l[6:].strip()
                if ds=="[DONE]": break
                try: self._e(json.loads(ds)["choices"][0].get("delta",{}).get("content",""))
                except: pass
        self.done.emit(self._buf)

    def _google(self,ak,mn):
        if not ak: self.err.emit("❌  No API key.\n\nAdd your Google API key in Settings → Models.\nGet one free at: https://aistudio.google.com/app/apikey"); return
        url=f"https://generativelanguage.googleapis.com/v1beta/models/{mn}:generateContent?key={ak}"
        contents=[{"role":"user" if m["role"]=="user" else "model","parts":[{"text":m["content"]}]} for m in self.messages]
        payload={"contents":contents,"generationConfig":{"maxOutputTokens":4096}}
        if self.system: payload["systemInstruction"]={"parts":[{"text":self.system}]}
        r=requests.post(url,json=payload,timeout=60)
        if not self._check(r,"google"): return
        try:
            txt=r.json()["candidates"][0]["content"]["parts"][0]["text"]
            for ch in txt: self._e(ch); time.sleep(0.003)
        except Exception as e: self.err.emit(f"❌  Unexpected Google response:\n{e}\n\nTry model: gemini-1.5-flash")
        self.done.emit(self._buf)

    def _ollama(self,url,mn):
        if not url: url="http://localhost:11434/api/chat"
        msgs=[{"role":"system","content":self.system}] if self.system else []
        msgs+=[{"role":m["role"],"content":m["content"]} for m in self.messages]
        try: r=requests.post(url,json={"model":mn,"messages":msgs,"stream":True},stream=True,timeout=120)
        except requests.exceptions.ConnectionError:
            self.err.emit("❌  Cannot connect to Ollama.\n\nMake sure Ollama is running:\n  ollama serve\n\nThen try again."); return
        if not self._check(r,"ollama"): return
        for line in r.iter_lines():
            if not line: continue
            try:
                d=json.loads(line.decode("utf-8","replace"))
                self._e(d.get("message",{}).get("content",""))
                if d.get("done"): break
            except: pass
        self.done.emit(self._buf)

# ─── Helpers ────────────────────────────────────────────────
def lbl(text,style="",parent=None):
    l=QLabel(text,parent); l.setStyleSheet(style); return l

def sep(parent=None):
    f=QFrame(parent); f.setFrameShape(QFrame.HLine); f.setFixedHeight(1)
    f.setStyleSheet(f"background:{S.c('border')};"); return f

class ColorBtn(QPushButton):
    changed=pyqtSignal(str)
    def __init__(self,color="#000",parent=None):
        super().__init__(parent); self._c=color; self._draw()
        self.setFixedSize(32,24); self.clicked.connect(self._pick); self.setCursor(Qt.PointingHandCursor)
    def _draw(self): self.setStyleSheet(f"QPushButton{{background:{self._c};border:1px solid rgba(255,255,255,.2);border-radius:3px;}} QPushButton:hover{{border-color:{S.c('accent')};}}")
    def _pick(self):
        col=QColorDialog.getColor(QColor(self._c),self)
        if col.isValid(): self._c=col.name(); self._draw(); self.changed.emit(self._c)
    def val(self): return self._c
    def set(self,c): self._c=c; self._draw()

# ─── Message Widget ──────────────────────────────────────────
class MsgW(QFrame):
    copy_sig=pyqtSignal(str)
    def __init__(self,role,content,ts=""):
        super().__init__(); self._role=role; self._content=content; self._build(ts)

    def _build(self,ts):
        is_u=self._role=="user"; c=S._c; l=S._l; t=S._t
        fs=l["font_size"]; r=l["radius"]; ui=t["font_ui"]; mono=t["font_mono"]

        # VS Code-style: user has subtle left border + bg, AI is flat
        if is_u:
            self.setStyleSheet(f"QFrame{{background:{c['user_bg']};border:none;border-left:3px solid {c['user_bd']};border-radius:0;}}")
        else:
            self.setStyleSheet("QFrame{background:transparent;border:none;}")

        outer=QVBoxLayout(self); outer.setContentsMargins(0,0,0,0); outer.setSpacing(0)

        # Content area with padding
        content_frame=QFrame()
        content_frame.setStyleSheet("background:transparent;border:none;")
        cf=QVBoxLayout(content_frame); cf.setContentsMargins(S.l("padding"),10,S.l("padding"),10); cf.setSpacing(6)

        # Header row
        hr=QHBoxLayout(); hr.setSpacing(8)
        avatar_color=c["accent"] if is_u else c["accent2"]
        av=lbl("▶ You" if is_u else f"◆ {APP} AI",
                f"color:{avatar_color};font-size:{fs-1}px;font-weight:700;font-family:'{ui}';")
        hr.addWidget(av); hr.addStretch()

        if ts and S.a("show_ts",True):
            try: ts_s=datetime.datetime.fromisoformat(ts).strftime("%H:%M")
            except: ts_s=""
            if ts_s: hr.addWidget(lbl(ts_s,f"color:{c['sub']};font-size:{fs-3}px;"))

        cp=QPushButton("⎘"); cp.setObjectName("flat"); cp.setFixedSize(22,22)
        cp.setToolTip("Copy"); cp.setCursor(Qt.PointingHandCursor)
        cp.setStyleSheet(f"QPushButton{{background:transparent;border:none;color:{c['sub']};font-size:13px;padding:0;min-height:0;}} QPushButton:hover{{color:{c['accent']};}}")
        cp.clicked.connect(lambda: self.copy_sig.emit(self._content))
        hr.addWidget(cp); cf.addLayout(hr)

        # Content
        self._cw=self._render(content_frame); cf.addWidget(self._cw)
        outer.addWidget(content_frame)

        # Separator line
        line=QFrame(); line.setFixedHeight(1)
        line.setStyleSheet(f"background:{c['border']};margin:0;")
        outer.addWidget(line)

    def _render(self,parent=None):
        c=S._c; l=S._l; t=S._t; fs=l["font_size"]; r=l["radius"]; mono=t["font_mono"]; ui=t["font_ui"]
        cont=QWidget(parent); cont.setStyleSheet("background:transparent;border:none;")
        lay=QVBoxLayout(cont); lay.setContentsMargins(0,0,0,0); lay.setSpacing(6)

        for seg in re.split(r"(```[\w]*\n?[\s\S]*?```)",self._content):
            if seg.startswith("```"):
                lang=re.match(r"```(\w*)",seg); lang=lang.group(1).upper() if lang else "CODE"
                code=re.sub(r"```\w*\n?","",seg).strip("`\n").strip()
                # Code block
                cb=QFrame(); cb.setStyleSheet(f"QFrame{{background:{c['code_bg']};border:1px solid {c['code_bd']};border-radius:{r}px;}}")
                cv=QVBoxLayout(cb); cv.setContentsMargins(0,0,0,0); cv.setSpacing(0)
                # Code header
                ch=QFrame(); ch.setFixedHeight(30)
                ch.setStyleSheet(f"QFrame{{background:{c['panel']};border-bottom:1px solid {c['code_bd']};border-radius:{r}px {r}px 0 0;}}")
                chl=QHBoxLayout(ch); chl.setContentsMargins(12,0,8,0)
                chl.addWidget(lbl(lang,f"color:{c['accent2']};font-size:{fs-3}px;font-weight:700;font-family:'{mono}';letter-spacing:1px;"))
                chl.addStretch()
                copy_cb=QPushButton("copy")
                copy_cb.setStyleSheet(f"QPushButton{{background:{c['card']};color:{c['sub']};border:1px solid {c['border']};border-radius:3px;padding:2px 8px;font-size:{fs-3}px;min-height:0;}} QPushButton:hover{{color:{c['accent']};border-color:{c['accent']};}}")
                copy_cb.clicked.connect(lambda _,code=code:QApplication.clipboard().setText(code))
                chl.addWidget(copy_cb); cv.addWidget(ch)
                te=QPlainTextEdit(code); te.setReadOnly(True); te.setFrameShape(QFrame.NoFrame)
                te.setStyleSheet(f"QPlainTextEdit{{background:transparent;color:{c['text']};font-family:'{mono}';font-size:{fs-1}px;border:none;padding:10px 14px;selection-background-color:{c['accent']};selection-color:#000;}}")
                lines=code.count("\n")+1; te.setFixedHeight(min(lines*(fs+5)+20,360))
                cv.addWidget(te); lay.addWidget(cb)
            elif seg.strip():
                txt=seg.strip()
                txt=re.sub(r"\*\*(.*?)\*\*",r"<b>\1</b>",txt)
                txt=re.sub(r"\*(.*?)\*",r"<i>\1</i>",txt)
                txt=re.sub(r"`([^`]+)`",
                    f'<code style="background:{c["code_bg"]};color:{c["accent2"]};padding:1px 5px;border-radius:3px;font-family:{mono};font-size:{fs-1}px;">\1</code>',txt)
                txt=txt.replace("\n","<br>")
                lb=QLabel(txt); lb.setWordWrap(True)
                lb.setTextInteractionFlags(Qt.TextSelectableByMouse|Qt.TextSelectableByKeyboard)
                lb.setStyleSheet(f"color:{c['text']};font-size:{fs}px;font-family:'{ui}';line-height:165%;background:transparent;border:none;padding:0;")
                lay.addWidget(lb)
        return cont

    def update(self,content):
        self._content=content
        old=self._cw; p=old.parentWidget().layout() if old.parentWidget() else None
        if p:
            idx=p.indexOf(old); p.removeWidget(old); old.deleteLater()
            self._cw=self._render(); p.insertWidget(idx,self._cw)

# ─── Chat Area ───────────────────────────────────────────────
class ChatArea(QScrollArea):
    def __init__(self):
        super().__init__(); self._msgs=[]; self._ty=None; self._sw=None; self._buf=""
        self.setWidgetResizable(True); self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setStyleSheet(f"QScrollArea{{background:{S.c('bg')};border:none;}}")
        self._cont=QWidget(); self._cont.setStyleSheet(f"background:{S.c('bg')};")
        self._lay=QVBoxLayout(self._cont); self._lay.setContentsMargins(0,0,0,0); self._lay.setSpacing(0)
        self._lay.addStretch(); self.setWidget(self._cont)

    def add(self,role,content,ts=""):
        if not ts: ts=datetime.datetime.now().isoformat()
        w=MsgW(role,content,ts); w.copy_sig.connect(QApplication.clipboard().setText)
        self._msgs.append(w); self._lay.addWidget(w); QTimer.singleShot(40,self._sb); return w

    def start_stream(self):
        self.rm_ty(); w=self.add("assistant",""); self._sw=w; self._buf=""; return w
    def stream(self,t):
        if self._sw: self._buf+=t; self._sw.update(self._buf); QTimer.singleShot(20,self._sb)
    def end_stream(self): self._sw=None; self._buf=""

    def show_typing(self):
        if self._ty: return
        c=S._c; fs=S.l("font_size")
        f=QFrame(); f.setStyleSheet(f"QFrame{{background:transparent;border:none;border-left:3px solid {c['accent2']};border-radius:0;}}")
        fl=QHBoxLayout(f); fl.setContentsMargins(S.l("padding"),10,S.l("padding"),10)
        fl.addWidget(lbl(f"◆ {APP} AI  is generating…",f"color:{c['sub']};font-size:{fs-1}px;font-style:italic;"))
        self._ty=f; self._lay.addWidget(f); self._sb()

    def rm_ty(self):
        if self._ty: self._ty.hide(); self._ty.deleteLater(); self._ty=None

    def clear(self):
        for w in self._msgs: w.deleteLater()
        self._msgs.clear(); self.rm_ty()

    def _sb(self):
        if S.a("auto_scroll",True): self.verticalScrollBar().setValue(self.verticalScrollBar().maximum())

    def welcome(self,model_name=""):
        c=S._c; fs=S.l("font_size"); ui=S.t("font_ui")
        w=QWidget(); wl=QVBoxLayout(w); wl.setAlignment(Qt.AlignCenter); wl.setSpacing(8)
        wl.addWidget(lbl(APP,f"color:{c['accent']};font-size:{fs+16}px;font-weight:700;font-family:'{ui}';text-align:center;"))
        wl.addWidget(lbl("AI Terminal",f"color:{c['sub']};font-size:{fs}px;letter-spacing:4px;text-align:center;"))
        t=f"▸  Model: {model_name}" if model_name else "→  Click 🤖 in the left bar to add an AI model"
        wl.addWidget(lbl(t,f"color:{c['sub']};font-size:{fs}px;margin-top:14px;text-align:center;"))
        wl.addWidget(lbl("Type a message below to start  ↓",f"color:{c['sub']};font-size:{fs-1}px;margin-top:4px;text-align:center;"))
        for lb in w.findChildren(QLabel): lb.setAlignment(Qt.AlignCenter)
        w.setMaximumHeight(280); self._lay.insertWidget(0,w)

# ─── Sidebar ─────────────────────────────────────────────────
class SideBar(QFrame):
    new_chat=pyqtSignal(); selected=pyqtSignal(str); deleted=pyqtSignal(str); renamed=pyqtSignal(str,str)
    def __init__(self):
        super().__init__(); self._active=None; self._build()

    def _build(self):
        c=S._c; fs=S.l("font_size"); r=S.l("radius")
        self.setStyleSheet(f"QFrame{{background:{c['panel']};border:none;border-right:1px solid {c['border']};}}")
        self.setMinimumWidth(100); self.setMaximumWidth(600)
        lay=QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.setSpacing(0)

        # Header
        hdr=QFrame(); hdr.setFixedHeight(38)
        hdr.setStyleSheet(f"background:{c['panel']};border-bottom:1px solid {c['border']};")
        hl=QHBoxLayout(hdr); hl.setContentsMargins(10,0,8,0); hl.setSpacing(6)
        hl.addWidget(lbl("CHATS",f"color:{c['sub']};font-size:{fs-3}px;font-weight:700;letter-spacing:2px;"))
        hl.addStretch()
        nb=QPushButton("＋  New"); nb.setFixedHeight(26)
        nb.setStyleSheet(f"QPushButton{{background:{c['accent']};color:#000;border:none;border-radius:{r}px;padding:0 10px;font-size:{fs-1}px;font-weight:700;min-height:0;}} QPushButton:hover{{background:{c['accent2']};color:#fff;}}")
        nb.clicked.connect(self.new_chat); hl.addWidget(nb); lay.addWidget(hdr)

        self._list=QListWidget()
        self._list.setStyleSheet(f"""QListWidget{{background:transparent;border:none;outline:none;padding:4px;}}
            QListWidget::item{{padding:9px 10px;border-radius:{r}px;margin:1px 3px;color:{c['sub']};font-size:{fs}px;font-family:"{S.t('font_ui')}";}}
            QListWidget::item:hover{{background:{c['card']};color:{c['text']};}}
            QListWidget::item:selected{{background:{c['card']};color:{c['accent']};font-weight:600;}}""")
        self._list.itemClicked.connect(lambda i: self.selected.emit(i.data(Qt.UserRole)) if i.data(Qt.UserRole)!=self._active else None)
        self._list.setContextMenuPolicy(Qt.CustomContextMenu)
        self._list.customContextMenuRequested.connect(self._ctx)
        lay.addWidget(self._list)

    def load(self,active=None):
        self._list.clear(); self._active=active
        for cv in DB.all():
            it=QListWidgetItem(f"  {cv['name']}"); it.setData(Qt.UserRole,cv["id"]); self._list.addItem(it)
            if cv["id"]==active: it.setSelected(True)

    def set_active(self,cid):
        self._active=cid
        for i in range(self._list.count()):
            it=self._list.item(i); it.setSelected(it.data(Qt.UserRole)==cid)

    def _ctx(self,pos):
        it=self._list.itemAt(pos)
        if not it: return
        cid=it.data(Qt.UserRole); menu=QMenu(self)
        ra=menu.addAction("✎  Rename"); da=menu.addAction("✕  Delete")
        act=menu.exec_(self._list.viewport().mapToGlobal(pos))
        if act==ra:
            nm,ok=QInputDialog.getText(self,"Rename","New name:",text=it.text().strip())
            if ok and nm.strip(): self.renamed.emit(cid,nm.strip())
        elif act==da:
            if QMessageBox.question(self,"Delete","Delete this conversation?",QMessageBox.Yes|QMessageBox.No)==QMessageBox.Yes:
                self.deleted.emit(cid)

# ─── Activity Bar ────────────────────────────────────────────
class ActBar(QFrame):
    sig_toggle_side=pyqtSignal(); sig_models=pyqtSignal()
    sig_customize=pyqtSignal(); sig_settings=pyqtSignal()
    sig_pin=pyqtSignal(bool); sig_mini=pyqtSignal()

    def __init__(self):
        super().__init__(); self._pin=False; self._build()

    def _build(self):
        c=S._c; self.setFixedWidth(46)
        self.setStyleSheet(f"QFrame{{background:{c['actbar']};border:none;border-right:1px solid {c['border']};border-radius:0;}}")
        lay=QVBoxLayout(self); lay.setContentsMargins(4,8,4,8); lay.setSpacing(2)

        def btn(icon,tip,fn,ck=False):
            b=QPushButton(icon); b.setFixedSize(38,38); b.setToolTip(tip)
            b.setCheckable(ck); b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet(f"""QPushButton{{background:transparent;border:none;border-radius:6px;font-size:16px;color:{c['sub']};padding:0;min-height:0;}}
                QPushButton:hover{{background:{c['card']};color:{c['text']};}}
                QPushButton:checked{{color:{c['accent']};background:{c['card']};}}""")
            if fn: b.clicked.connect(fn)
            return b

        self._side_btn=btn("💬","Toggle Sidebar  Ctrl+B",self.sig_toggle_side.emit,True)
        self._side_btn.setChecked(True); lay.addWidget(self._side_btn)
        lay.addWidget(btn("🤖","Add / Manage Models",self.sig_models.emit))
        lay.addWidget(btn("🎨","Customize Interface  Ctrl+,",self.sig_customize.emit))
        lay.addStretch()
        self._pin_btn=btn("📌","Always on Top  Ctrl+T",None,True)
        self._pin_btn.clicked.connect(self._do_pin); lay.addWidget(self._pin_btn)
        lay.addWidget(btn("⬛","Mini Widget  Ctrl+M",self.sig_mini.emit))
        lay.addWidget(btn("⚙","Settings  Ctrl+S",self.sig_settings.emit))

    def _do_pin(self):
        self._pin=not self._pin; self._pin_btn.setChecked(self._pin); self.sig_pin.emit(self._pin)

# ─── Input Area ──────────────────────────────────────────────
class InputArea(QFrame):
    send=pyqtSignal(str)
    def __init__(self):
        super().__init__(); self._build()
    def _build(self):
        c=S._c; fs=S.l("font_size"); r=S.l("radius"); pad=S.l("padding")
        self.setStyleSheet(f"QFrame{{background:{c['panel']};border-top:1px solid {c['border']};border-radius:0;}}")
        lay=QVBoxLayout(self); lay.setContentsMargins(pad,8,pad,8); lay.setSpacing(0)
        row=QHBoxLayout(); row.setSpacing(8)
        self._inp=QTextEdit()
        self._inp.setPlaceholderText(f"Message {APP} AI…    (Enter = send  ·  Shift+Enter = new line)")
        self._inp.setMinimumHeight(42); self._inp.setMaximumHeight(160)
        self._inp.setStyleSheet(f"QTextEdit{{background:{c['input_bg']};color:{c['text']};border:1px solid {c['border']};border-radius:{r}px;padding:9px 13px;font-size:{fs}px;font-family:'{S.t('font_ui')}';selection-background-color:{c['accent']};selection-color:#000;}} QTextEdit:focus{{border-color:{c['accent']};}}")
        self._inp.installEventFilter(self)
        row.addWidget(self._inp)
        self._sb=QPushButton("Send"); self._sb.setFixedWidth(70)
        self._sb.setObjectName("primary")
        self._sb.setStyleSheet(f"QPushButton{{background:{c['accent']};color:#000;border:none;border-radius:{r}px;font-size:{fs}px;font-weight:700;}} QPushButton:hover{{background:{c['accent2']};color:#fff;}} QPushButton:disabled{{background:{c['border']};color:{c['sub']};}}")
        self._sb.clicked.connect(self._do); row.addWidget(self._sb); lay.addLayout(row)
    def eventFilter(self,obj,e):
        if obj is self._inp and e.type()==e.KeyPress:
            if e.key()==Qt.Key_Return and not(e.modifiers()&Qt.ShiftModifier): self._do(); return True
        return super().eventFilter(obj,e)
    def _do(self):
        t=self._inp.toPlainText().strip()
        if t: self._inp.clear(); self.send.emit(t)
    def set_enabled(self,en): self._inp.setEnabled(en); self._sb.setEnabled(en)
    def focus(self): self._inp.setFocus()

# ─── Add Model Dialog ────────────────────────────────────────
class AddModelDlg(QDialog):
    def __init__(self,parent):
        super().__init__(parent); self.setWindowTitle("Add AI Model"); self.setMinimumWidth(540); self.setModal(True); self._build()
    def _build(self):
        c=S._c; fs=S.l("font_size"); r=S.l("radius")
        lay=QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.setSpacing(0)
        hdr=QFrame(); hdr.setFixedHeight(52); hdr.setStyleSheet(f"background:{c['panel']};border-bottom:1px solid {c['border']};")
        hl=QHBoxLayout(hdr); hl.setContentsMargins(20,0,20,0)
        hl.addWidget(lbl("🤖  Add AI Model",f"color:{c['accent']};font-size:{fs+2}px;font-weight:700;")); lay.addWidget(hdr)
        body=QWidget(); body.setStyleSheet(f"background:{c['bg']};")
        bl=QVBoxLayout(body); bl.setContentsMargins(20,14,20,14); bl.setSpacing(10)

        bl.addWidget(lbl("① Provider",f"color:{c['sub']};font-size:{fs-2}px;font-weight:700;letter-spacing:1px;"))
        self._prov=QComboBox()
        for k,v in PROVIDERS.items(): self._prov.addItem(v["label"]); self._prov.setItemData(self._prov.count()-1,k,Qt.UserRole)
        self._prov.currentIndexChanged.connect(self._on_prov); bl.addWidget(self._prov)

        bl.addWidget(lbl("② Model Name",f"color:{c['sub']};font-size:{fs-2}px;font-weight:700;letter-spacing:1px;"))
        self._model=QLineEdit(); self._model.setPlaceholderText("Type or click a quick-select below"); bl.addWidget(self._model)
        self._qrow=QHBoxLayout(); self._qrow.setSpacing(6); self._qbtns=[]; bl.addLayout(self._qrow)

        bl.addWidget(lbl("③ API Key",f"color:{c['sub']};font-size:{fs-2}px;font-weight:700;letter-spacing:1px;"))
        kr=QHBoxLayout(); kr.setSpacing(6)
        self._key=QLineEdit(); self._key.setEchoMode(QLineEdit.Password)
        sw=QPushButton("👁"); sw.setFixedSize(32,32); sw.setObjectName("flat")
        sw.setStyleSheet(f"QPushButton{{background:transparent;border:1px solid {c['border']};border-radius:{r}px;color:{c['sub']};min-height:0;}} QPushButton:hover{{color:{c['accent']};}}")
        sw.clicked.connect(lambda: self._key.setEchoMode(QLineEdit.Normal if self._key.echoMode()==QLineEdit.Password else QLineEdit.Password))
        kr.addWidget(self._key); kr.addWidget(sw); bl.addLayout(kr)
        self._link=QLabel(); self._link.setOpenExternalLinks(True); self._link.setStyleSheet(f"color:{c['accent']};font-size:{fs-2}px;"); bl.addWidget(self._link)

        self._url_w=QWidget(); ul=QVBoxLayout(self._url_w); ul.setContentsMargins(0,0,0,0); ul.setSpacing(6)
        ul.addWidget(lbl("④ Base URL  (Custom / Ollama)",f"color:{c['sub']};font-size:{fs-2}px;font-weight:700;letter-spacing:1px;"))
        self._url=QLineEdit(); self._url.setPlaceholderText("http://localhost:11434/api/chat"); ul.addWidget(self._url)
        bl.addWidget(self._url_w); self._url_w.hide()

        bl.addWidget(lbl("⑤ Display Name  (optional)",f"color:{c['sub']};font-size:{fs-2}px;font-weight:700;letter-spacing:1px;"))
        self._name=QLineEdit(); self._name.setPlaceholderText("e.g. My Claude Pro"); bl.addWidget(self._name)
        lay.addWidget(body)

        ftr=QFrame(); ftr.setFixedHeight(52); ftr.setStyleSheet(f"background:{c['panel']};border-top:1px solid {c['border']};")
        fl=QHBoxLayout(ftr); fl.setContentsMargins(20,0,20,0); fl.setSpacing(8)
        self._test=QPushButton("Test Connection")
        self._test.setStyleSheet(f"QPushButton{{background:transparent;color:{c['accent']};border:1px solid {c['accent']};border-radius:{r}px;padding:6px 14px;font-size:{fs-1}px;}} QPushButton:hover{{background:{c['card']};}}")
        self._test.clicked.connect(self._do_test)
        self._tst_lbl=QLabel(""); self._tst_lbl.setStyleSheet(f"font-size:{fs-2}px;")
        fl.addWidget(self._test); fl.addWidget(self._tst_lbl); fl.addStretch()
        can=QPushButton("Cancel"); can.setStyleSheet(f"background:transparent;color:{c['sub']};border:1px solid {c['border']};border-radius:{r}px;padding:6px 14px;"); can.clicked.connect(self.reject)
        add=QPushButton("  Add Model  "); add.setObjectName("primary"); add.setStyleSheet(f"background:{c['accent']};color:#000;border:none;border-radius:{r}px;padding:6px 16px;font-weight:700;"); add.clicked.connect(self._add)
        fl.addWidget(can); fl.addWidget(add); lay.addWidget(ftr)
        self._on_prov(0)

    def _on_prov(self,idx):
        pk=self._prov.itemData(idx,Qt.UserRole); info=PROVIDERS.get(pk,{})
        show=pk in("custom","ollama"); self._url_w.setVisible(show)
        if pk=="ollama": self._url.setText("http://localhost:11434/api/chat"); self._key.setPlaceholderText("(no key required)")
        else: self._key.setPlaceholderText(info.get("ph","API key"))
        ku=info.get("key_url","")
        self._link.setText(f'<a href="{ku}" style="color:{S.c("accent")}">Get API key →</a>' if ku else "")
        c=S._c; r=S.l("radius")
        for b in self._qbtns: b.deleteLater()
        self._qbtns.clear()
        for m in info.get("models",[])[:6]:
            b=QPushButton(m)
            b.setStyleSheet(f"QPushButton{{background:{c['card']};color:{c['accent']};border:1px solid {c['border']};border-radius:3px;padding:3px 8px;font-size:{S.l('font_size')-3}px;min-height:0;}} QPushButton:hover{{border-color:{c['accent']};}}")
            b.clicked.connect(lambda _,n=m:self._model.setText(n)); self._qrow.addWidget(b); self._qbtns.append(b)
        self._qrow.addStretch()

    def _do_test(self):
        c=S._c; mn=self._model.text().strip(); ak=self._key.text().strip()
        idx=self._prov.currentIndex(); pk=self._prov.itemData(idx,Qt.UserRole)
        bu=self._url.text().strip() or PROVIDERS.get(pk,{}).get("url","")
        if not mn: self._tst_lbl.setText("Enter a model name first"); self._tst_lbl.setStyleSheet(f"color:{c['yellow']};font-size:{S.l('font_size')-2}px;"); return
        self._tst_lbl.setText("Testing…"); self._tst_lbl.setStyleSheet(f"color:{c['sub']};font-size:{S.l('font_size')-2}px;"); QApplication.processEvents()
        cfg={"provider":pk,"model_name":mn,"api_key":ak,"base_url":bu,"display_name":mn}
        w=APIWorker(cfg,[{"role":"user","content":"Say OK"}],"Reply with just OK.")
        self._tr=""; self._te=""
        w.chunk.connect(lambda t: None); w.done.connect(lambda r: setattr(self,"_tr",r)); w.err.connect(lambda e: setattr(self,"_te",e))
        w.run()
        if self._tr: self._tst_lbl.setText("✓ Connected!"); self._tst_lbl.setStyleSheet(f"color:{c['green']};font-size:{S.l('font_size')-2}px;font-weight:700;")
        elif self._te: self._tst_lbl.setText(self._te.split("\n")[0]); self._tst_lbl.setStyleSheet(f"color:{c['red']};font-size:{S.l('font_size')-2}px;")

    def _add(self):
        mn=self._model.text().strip()
        if not mn: QMessageBox.warning(self,"Missing","Enter a model name."); return
        idx=self._prov.currentIndex(); pk=self._prov.itemData(idx,Qt.UserRole)
        dn=self._name.text().strip() or mn
        S.add_model({"provider":pk,"model_name":mn,"api_key":self._key.text().strip(),"base_url":self._url.text().strip(),"display_name":dn})
        self.accept()

# ─── Settings Dialog ─────────────────────────────────────────
class SettingsDlg(QDialog):
    saved=pyqtSignal()
    def __init__(self,parent):
        super().__init__(parent); self.setWindowTitle(f"{APP} — Settings"); self.setMinimumSize(640,500); self.setModal(True); self._build()
    def _build(self):
        c=S._c; fs=S.l("font_size"); r=S.l("radius")
        lay=QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.setSpacing(0)
        hdr=QFrame(); hdr.setFixedHeight(50); hdr.setStyleSheet(f"background:{c['panel']};border-bottom:1px solid {c['border']};")
        hl=QHBoxLayout(hdr); hl.setContentsMargins(20,0,20,0); hl.addWidget(lbl("⚙  Settings",f"color:{c['accent']};font-size:{fs+2}px;font-weight:700;")); lay.addWidget(hdr)
        tabs=QTabWidget(); lay.addWidget(tabs)
        tabs.addTab(self._models_tab(),"  🤖  Models  ")
        tabs.addTab(self._prefs_tab(),"  ⚙  Preferences  ")
        ftr=QFrame(); ftr.setFixedHeight(52); ftr.setStyleSheet(f"background:{c['panel']};border-top:1px solid {c['border']};")
        fl=QHBoxLayout(ftr); fl.setContentsMargins(20,0,20,0); fl.addStretch()
        can=QPushButton("Cancel"); can.setStyleSheet(f"background:transparent;color:{c['sub']};border:1px solid {c['border']};border-radius:{r}px;padding:7px 16px;"); can.clicked.connect(self.reject)
        sv=QPushButton("  Save  "); sv.setObjectName("primary"); sv.setStyleSheet(f"background:{c['accent']};color:#000;border:none;border-radius:{r}px;padding:7px 18px;font-weight:700;"); sv.clicked.connect(self._save)
        fl.addWidget(can); fl.addWidget(sv); lay.addWidget(ftr)

    def _models_tab(self):
        c=S._c; r=S.l("radius")
        w=QWidget(); w.setStyleSheet(f"background:{c['bg']};"); lay=QVBoxLayout(w); lay.setContentsMargins(16,14,16,14); lay.setSpacing(10)
        info=QLabel("API keys are stored locally on your machine only.")
        info.setStyleSheet(f"background:{c['card']};color:{c['sub']};border:1px solid {c['border']};border-radius:{r}px;padding:8px 12px;font-size:{S.l('font_size')-1}px;")
        lay.addWidget(info)
        self._ml=QListWidget()
        self._ml.setStyleSheet(f"QListWidget{{background:{c['panel']};border:1px solid {c['border']};border-radius:{r}px;padding:4px;}} QListWidget::item{{color:{c['text']};padding:9px 12px;border-radius:{r-2}px;margin:2px;}} QListWidget::item:hover{{background:{c['card']};}} QListWidget::item:selected{{background:{c['card']};color:{c['accent']};}}")
        self._ml.setMinimumHeight(200); self._ref(); lay.addWidget(self._ml)
        row=QHBoxLayout(); row.setSpacing(8)
        add=QPushButton("＋  Add Model"); add.setStyleSheet(f"background:{c['accent']};color:#000;border:none;border-radius:{r}px;padding:7px 16px;font-weight:700;"); add.clicked.connect(self._add)
        rem=QPushButton("✕  Remove"); rem.setObjectName("danger"); rem.clicked.connect(self._del)
        row.addWidget(add); row.addWidget(rem); row.addStretch(); lay.addLayout(row); lay.addStretch(); return w

    def _ref(self):
        self._ml.clear()
        for m in S.models():
            p=PROVIDERS.get(m.get("provider",""),{}).get("label","Custom").split("(")[0].strip()
            it=QListWidgetItem(f"  {m.get('display_name',m.get('model_name','?'))}   —   {p}"); it.setData(Qt.UserRole,m["id"]); self._ml.addItem(it)

    def _add(self):
        dlg=AddModelDlg(self)
        if dlg.exec_()==QDialog.Accepted: self._ref()

    def _del(self):
        its=self._ml.selectedItems()
        if its and QMessageBox.question(self,"Remove","Remove this model?",QMessageBox.Yes|QMessageBox.No)==QMessageBox.Yes:
            S.del_model(its[0].data(Qt.UserRole)); self._ref()

    def _prefs_tab(self):
        c=S._c; w=QWidget(); w.setStyleSheet(f"background:{c['bg']};"); lay=QVBoxLayout(w); lay.setContentsMargins(16,14,16,14); lay.setSpacing(12)
        self._ts=QCheckBox("Show message timestamps"); self._ts.setChecked(S.a("show_ts",True))
        self._as=QCheckBox("Auto-scroll to new messages"); self._as.setChecked(S.a("auto_scroll",True))
        self._st=QCheckBox("Streaming text effect (text appears as it generates)"); self._st.setChecked(S.a("stream",True))
        for cb in [self._ts,self._as,self._st]: lay.addWidget(cb)
        lay.addStretch(); return w

    def _save(self):
        S.set_a("show_ts",self._ts.isChecked()); S.set_a("auto_scroll",self._as.isChecked()); S.set_a("stream",self._st.isChecked())
        self.saved.emit(); self.accept()

# ─── Customize Dialog ────────────────────────────────────────
class CustomizeDlg(QDialog):
    applied=pyqtSignal()
    def __init__(self,parent):
        super().__init__(parent); self.setWindowTitle(f"{APP} — Customize"); self.setMinimumSize(820,620); self.setModal(True)
        self._pickers={}; self._sliders={}; self._font_combos={}; self._build()

    def _build(self):
        c=S._c; fs=S.l("font_size"); r=S.l("radius")
        lay=QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.setSpacing(0)
        hdr=QFrame(); hdr.setFixedHeight(52); hdr.setStyleSheet(f"background:{c['panel']};border-bottom:1px solid {c['border']};")
        hl=QHBoxLayout(hdr); hl.setContentsMargins(20,0,20,0)
        hl.addWidget(lbl("🎨  Customize Interface",f"color:{c['accent']};font-size:{fs+2}px;font-weight:700;")); hl.addStretch()
        pl=lbl("Quick preset:",f"color:{c['sub']};font-size:{fs-1}px;"); hl.addWidget(pl)
        pc=QComboBox(); pc.setFixedWidth(200); pc.addItem("── Choose preset ──")
        for name in PRESETS: pc.addItem(name)
        pc.currentTextChanged.connect(lambda n: (S.preset(n),self._reload_pickers(),self.applied.emit()) if n in PRESETS else None)
        hl.addWidget(pc); lay.addWidget(hdr)

        body=QHBoxLayout(); body.setContentsMargins(0,0,0,0); body.setSpacing(0)
        nav=QFrame(); nav.setFixedWidth(170); nav.setStyleSheet(f"background:{c['panel']};border-right:1px solid {c['border']};")
        nl=QVBoxLayout(nav); nl.setContentsMargins(6,10,6,10); nl.setSpacing(2)
        self._navs=[]; items=[("🎨","Colors"),("📐","Layout & Size"),("🔤","Fonts")]
        for i,(icon,label) in enumerate(items):
            b=QPushButton(f"  {icon}  {label}"); b.setCheckable(True)
            b.setStyleSheet(f"QPushButton{{background:transparent;border:none;border-radius:{r}px;padding:9px 10px;text-align:left;font-size:{fs}px;color:{c['sub']};min-height:0;}} QPushButton:hover{{background:{c['card']};color:{c['text']};}} QPushButton:checked{{background:{c['card']};color:{c['accent']};font-weight:600;border-left:2px solid {c['accent']};border-radius:0 {r}px {r}px 0;}}")
            b.setCursor(Qt.PointingHandCursor); b.clicked.connect(lambda _,idx=i: self._tab(idx))
            nl.addWidget(b); self._navs.append(b)
        self._navs[0].setChecked(True); nl.addStretch()
        body.addWidget(nav)
        self._stack=QStackedWidget()
        self._stack.addWidget(self._colors_tab())
        self._stack.addWidget(self._layout_tab())
        self._stack.addWidget(self._fonts_tab())
        body.addWidget(self._stack); lay.addLayout(body)

        ftr=QFrame(); ftr.setFixedHeight(52); ftr.setStyleSheet(f"background:{c['panel']};border-top:1px solid {c['border']};")
        fl=QHBoxLayout(ftr); fl.setContentsMargins(20,0,20,0); fl.setSpacing(8)
        rst=QPushButton("↺  Reset Defaults"); rst.setStyleSheet(f"background:transparent;color:{c['sub']};border:1px solid {c['border']};border-radius:{r}px;padding:6px 14px;"); rst.clicked.connect(self._reset)
        fl.addWidget(rst); fl.addStretch()
        can=QPushButton("Cancel"); can.setStyleSheet(f"background:transparent;color:{c['sub']};border:1px solid {c['border']};border-radius:{r}px;padding:6px 14px;"); can.clicked.connect(self.reject)
        apl=QPushButton("  Apply Changes  "); apl.setObjectName("primary"); apl.setStyleSheet(f"background:{c['accent']};color:#000;border:none;border-radius:{r}px;padding:6px 18px;font-weight:700;"); apl.clicked.connect(self._apply)
        fl.addWidget(can); fl.addWidget(apl); lay.addWidget(ftr)

    def _tab(self,idx):
        self._stack.setCurrentIndex(idx)
        for i,b in enumerate(self._navs): b.setChecked(i==idx)

    def _colors_tab(self):
        c=S._c; fs=S.l("font_size")
        sc=QScrollArea(); sc.setWidgetResizable(True); sc.setStyleSheet("border:none;")
        w=QWidget(); w.setStyleSheet(f"background:{c['bg']};")
        lay=QVBoxLayout(w); lay.setContentsMargins(22,14,22,14); lay.setSpacing(3)

        ALL_COLORS=[
            ("BACKGROUNDS",   [("bg","Main Background"),("panel","Panels & Sidebar"),("actbar","Activity Bar (left strip)"),("card","Cards & Inputs"),("input_bg","Input Fields"),("code_bg","Code Block Background")]),
            ("TEXT",          [("text","Primary Text"),("sub","Secondary / Dim Text")]),
            ("ACCENT COLORS", [("accent","Accent (links, active)"),("accent2","Accent 2 (code, AI name)")]),
            ("BORDERS",       [("border","Borders & Dividers")]),
            ("MESSAGES",      [("user_bg","User Message Background"),("user_bd","User Message Border"),("code_bd","Code Block Border")]),
            ("STATUS BAR",    [("status","Status Bar Background"),("status_txt","Status Bar Text")]),
            ("INDICATORS",    [("green","Success / Ready"),("red","Error"),("yellow","Warning / Loading")]),
        ]
        for sect,items in ALL_COLORS:
            sl=QLabel(sect); sl.setStyleSheet(f"color:{c['accent']};font-size:9px;font-weight:700;letter-spacing:2px;margin-top:12px;margin-bottom:2px;")
            div=QFrame(); div.setFixedHeight(1); div.setStyleSheet(f"background:{c['border']};margin-bottom:6px;")
            lay.addWidget(sl); lay.addWidget(div)
            for key,label in items:
                row=QHBoxLayout(); row.setSpacing(12)
                row.addWidget(lbl(label,f"color:{c['text']};font-size:{fs}px;min-width:210px;"))
                btn=ColorBtn(c.get(key,"#000"))
                hex_l=lbl(c.get(key,"#000"),f"color:{c['sub']};font-size:{fs-2}px;font-family:'Consolas';min-width:70px;")
                btn.changed.connect(lambda col,hl=hex_l: hl.setText(col))
                row.addWidget(btn); row.addWidget(hex_l); row.addStretch()
                lay.addLayout(row); self._pickers[key]=btn
        lay.addStretch(); sc.setWidget(w); return sc

    def _layout_tab(self):
        c=S._c; fs=S.l("font_size"); r=S.l("radius")
        w=QWidget(); w.setStyleSheet(f"background:{c['bg']};")
        lay=QVBoxLayout(w); lay.setContentsMargins(22,16,22,16); lay.setSpacing(12)

        def sect(label):
            sl=QLabel(label); sl.setStyleSheet(f"color:{c['accent']};font-size:9px;font-weight:700;letter-spacing:2px;margin-top:6px;")
            div=QFrame(); div.setFixedHeight(1); div.setStyleSheet(f"background:{c['border']};margin-bottom:2px;")
            lay.addWidget(sl); lay.addWidget(div)

        def srow(label, hint, key, lo, hi, suffix=""):
            row=QHBoxLayout(); row.setSpacing(12)
            row.addWidget(lbl(label,f"color:{c['text']};font-size:{fs}px;min-width:190px;"))
            sl=QSlider(Qt.Horizontal); sl.setRange(lo,hi); sl.setValue(S.l(key,lo)); sl.setFixedWidth(180)
            vl=lbl(f"{S.l(key,lo)}{suffix}",f"color:{c['accent']};font-size:{fs}px;min-width:52px;font-weight:700;font-family:'Consolas';")
            sl.valueChanged.connect(lambda v,vl=vl,sf=suffix:vl.setText(f"{v}{sf}"))
            row.addWidget(sl); row.addWidget(vl); row.addStretch(); lay.addLayout(row)
            if hint: lay.addWidget(lbl(hint,f"color:{c['sub']};font-size:{fs-2}px;margin-bottom:2px;"))
            self._sliders[key]=sl

        sect("PANELS")
        srow("Sidebar Width","Drag the splitter line too — this sets the default","sidebar_w",100,500,"px")
        srow("Chat Max Width","Max width of the message bubbles","chat_w",300,1400,"px")
        srow("Message Padding","Horizontal padding around messages","padding",8,60,"px")
        sect("STYLE")
        srow("Border Radius","Roundness of cards, inputs, buttons","radius",0,16,"px")
        sect("FONT SIZE")
        srow("Font Size","All text in the interface","font_size",9,24,"px")
        lay.addStretch(); return w

    def _fonts_tab(self):
        c=S._c; fs=S.l("font_size"); r=S.l("radius")
        w=QWidget(); w.setStyleSheet(f"background:{c['bg']};")
        lay=QVBoxLayout(w); lay.setContentsMargins(22,16,22,16); lay.setSpacing(10)
        all_f=sorted(QFontDatabase().families())

        def frow(label, key):
            row=QHBoxLayout(); row.setSpacing(10)
            row.addWidget(lbl(label,f"color:{c['text']};font-size:{fs}px;min-width:190px;"))
            combo=QComboBox(); combo.setFixedWidth(260); combo.addItems(all_f)
            cur=S.t(key)
            if cur in all_f: combo.setCurrentText(cur)
            pv=lbl("Aa Bb 01 #!",f"color:{c['sub']};font-size:{fs}px;font-family:'{cur}';")
            combo.currentTextChanged.connect(lambda f,pv=pv: pv.setFont(QFont(f,fs)))
            row.addWidget(combo); row.addWidget(pv); row.addStretch(); lay.addLayout(row)
            self._font_combos[key]=combo

        lay.addWidget(lbl("INTERFACE FONT",f"color:{c['accent']};font-size:9px;font-weight:700;letter-spacing:2px;"))
        lay.addWidget(sep()); frow("UI Font  (menus, buttons, labels)","font_ui")
        lay.addWidget(lbl("MONOSPACE FONT",f"color:{c['accent']};font-size:9px;font-weight:700;letter-spacing:2px;margin-top:10px;"))
        lay.addWidget(sep()); frow("Mono Font  (code blocks)","font_mono")

        lay.addWidget(lbl("LOAD CUSTOM FONT FILE",f"color:{c['accent']};font-size:9px;font-weight:700;letter-spacing:2px;margin-top:10px;"))
        lay.addWidget(sep())
        lay.addWidget(lbl("Load any .ttf or .otf font. It will appear in the dropdowns above.",f"color:{c['sub']};font-size:{fs-2}px;"))
        fr=QHBoxLayout(); fr.setSpacing(8)
        self._fp=QLineEdit(); self._fp.setReadOnly(True); self._fp.setPlaceholderText("No custom font loaded")
        br=QPushButton("📂  Browse…"); br.setStyleSheet(f"QPushButton{{background:{c['card']};color:{c['text']};border:1px solid {c['border']};border-radius:{r}px;padding:6px 12px;}} QPushButton:hover{{border-color:{c['accent']};}}")
        br.clicked.connect(self._load_font)
        fr.addWidget(self._fp); fr.addWidget(br); lay.addLayout(fr)
        lay.addStretch(); return w

    def _load_font(self):
        path,_=QFileDialog.getOpenFileName(self,"Load Font",str(Path.home()),"Fonts (*.ttf *.otf)")
        if not path: return
        try:
            dest=FONTS/Path(path).name; shutil.copy2(path,dest)
            fid=QFontDatabase.addApplicationFont(str(dest))
            if fid>=0:
                fams=QFontDatabase.applicationFontFamilies(fid)
                if fams:
                    self._fp.setText(f"Loaded: {fams[0]}")
                    nf=sorted(QFontDatabase().families())
                    for combo in self._font_combos.values():
                        combo.blockSignals(True); combo.clear(); combo.addItems(nf); combo.blockSignals(False)
                    return
        except: pass
        QMessageBox.warning(self,"Error","Could not load font file.")

    def _reload_pickers(self):
        for k,btn in self._pickers.items(): btn.set(S.c(k))

    def _reset(self):
        if QMessageBox.question(self,"Reset","Reset all settings to defaults?",QMessageBox.Yes|QMessageBox.No)==QMessageBox.Yes:
            S._c=copy.deepcopy(DEF_COLORS); S._l=copy.deepcopy(DEF_LAYOUT); S._t=copy.deepcopy(DEF_TYPO); S.save()
            self.applied.emit(); self.accept()

    def _apply(self):
        for k,btn in self._pickers.items(): S.set_c(k,btn.val())
        for k,sl in self._sliders.items(): S.set_l(k,sl.value())
        for k,combo in self._font_combos.items(): S.set_t(k,combo.currentText())
        S.save(); self.applied.emit(); self.accept()

# ─── Mini Widget ─────────────────────────────────────────────
class MiniW(QFrame):
    expand=pyqtSignal(); send=pyqtSignal(str)
    def __init__(self):
        super().__init__(None,Qt.FramelessWindowHint|Qt.WindowStaysOnTopHint|Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground); self._dp=None
        c=S._c; fs=S.l("font_size"); r=S.l("radius")
        inner=QFrame(self); inner.setObjectName("M")
        inner.setStyleSheet(f"QFrame#M{{background:{c['panel']};border:1px solid {c['border']};border-radius:{r+2}px;}}")
        lay=QHBoxLayout(inner); lay.setContentsMargins(10,6,10,6); lay.setSpacing(8)
        lay.addWidget(lbl(APP,f"color:{c['accent']};font-size:{fs-1}px;font-weight:700;"))
        self._inp=QLineEdit(); self._inp.setPlaceholderText("Ask AI…")
        self._inp.setStyleSheet(f"QLineEdit{{background:{c['input_bg']};color:{c['text']};border:1px solid {c['border']};border-radius:{r}px;padding:5px 10px;font-size:{fs}px;font-family:'{S.t('font_ui')}';}} QLineEdit:focus{{border-color:{c['accent']};}}")
        self._inp.returnPressed.connect(self._do); lay.addWidget(self._inp)
        sb=QPushButton("⏎"); sb.setFixedSize(30,30)
        sb.setStyleSheet(f"QPushButton{{background:{c['accent']};color:#000;border:none;border-radius:{r}px;font-size:14px;font-weight:700;min-height:0;}} QPushButton:hover{{background:{c['accent2']};color:#fff;}}")
        sb.clicked.connect(self._do); lay.addWidget(sb)
        ex=QPushButton("⤢"); ex.setFixedSize(28,28)
        ex.setStyleSheet(f"QPushButton{{background:transparent;border:1px solid {c['border']};border-radius:{r}px;color:{c['sub']};font-size:12px;min-height:0;}} QPushButton:hover{{color:{c['accent']};border-color:{c['accent']};}}")
        ex.clicked.connect(self.expand); lay.addWidget(ex)
        cl=QPushButton("✕"); cl.setFixedSize(24,24)
        cl.setStyleSheet(f"QPushButton{{background:transparent;border:none;color:{c['sub']};font-size:11px;min-height:0;}} QPushButton:hover{{color:{c['red']};}}")
        cl.clicked.connect(self.hide); lay.addWidget(cl)
        self.resize(500,46); inner.setGeometry(0,0,500,46)
        self.resizeEvent=lambda e: inner.setGeometry(0,0,e.size().width(),e.size().height())
        scr=QApplication.primaryScreen().geometry(); self.move(scr.center().x()-250,4)
    def _do(self):
        t=self._inp.text().strip()
        if t: self._inp.clear(); self.send.emit(t)
    def mousePressEvent(self,e):
        if e.button()==Qt.LeftButton: self._dp=e.globalPos()-self.frameGeometry().topLeft()
    def mouseMoveEvent(self,e):
        if e.buttons()==Qt.LeftButton and self._dp: self.move(e.globalPos()-self._dp)

# ─── Main Window ─────────────────────────────────────────────
class MainWin(QMainWindow):
    def __init__(self):
        super().__init__()
        self._conv=None; self._folder=""; self._worker=None; self._buf=""; self._sw=None
        self.setWindowTitle(f"{APP}  AI Terminal  v{VER}")
        self.setMinimumSize(280,260)  # very small allowed
        self.resize(1120,720)
        self._build_ui()
        self._mini=MiniW(); self._mini.expand.connect(self._expand); self._mini.send.connect(self._send)
        self._init_data()
        self._shortcuts()

    def _build_ui(self):
        cw=QWidget(); self.setCentralWidget(cw); cw.setStyleSheet(f"background:{S.c('bg')};")
        ml=QVBoxLayout(cw); ml.setContentsMargins(0,0,0,0); ml.setSpacing(0)

        # Top bar (title + model + folder)
        top=QFrame(); top.setFixedHeight(36)
        top.setStyleSheet(f"QFrame{{background:{S.c('panel')};border-bottom:1px solid {S.c('border')};border-radius:0;}}")
        tl=QHBoxLayout(top); tl.setContentsMargins(12,0,12,0); tl.setSpacing(10)
        self._title_lbl=lbl("New Conversation",f"color:{S.c('text')};font-size:{S.l('font_size')}px;font-weight:600;font-family:'{S.t('font_ui')}';")
        tl.addWidget(self._title_lbl); tl.addStretch()
        self._folder_btn=QPushButton("📁  Open Folder")
        self._folder_btn.setStyleSheet(f"QPushButton{{background:transparent;color:{S.c('sub')};border:1px solid {S.c('border')};border-radius:{S.l('radius')}px;padding:4px 10px;font-size:{S.l('font_size')-2}px;min-height:0;}} QPushButton:hover{{color:{S.c('accent')};border-color:{S.c('accent')};}}")
        self._folder_btn.clicked.connect(self._pick_folder); tl.addWidget(self._folder_btn)
        self._model_cb=QComboBox(); self._model_cb.setFixedWidth(210)
        self._model_cb.setCursor(Qt.PointingHandCursor); self._ref_models()
        self._model_cb.currentIndexChanged.connect(self._on_model)
        tl.addWidget(self._model_cb); ml.addWidget(top)

        # Body
        body=QHBoxLayout(); body.setContentsMargins(0,0,0,0); body.setSpacing(0)
        self._actbar=ActBar()
        self._actbar.sig_toggle_side.connect(self._toggle_sidebar)
        self._actbar.sig_models.connect(self._open_settings)
        self._actbar.sig_customize.connect(self._open_customize)
        self._actbar.sig_settings.connect(self._open_settings)
        self._actbar.sig_pin.connect(self._toggle_pin)
        self._actbar.sig_mini.connect(self._go_mini)
        body.addWidget(self._actbar)

        # Horizontal splitter: sidebar | right
        self._h_split=QSplitter(Qt.Horizontal)
        self._h_split.setHandleWidth(1)
        self._h_split.setStyleSheet(f"QSplitter::handle:horizontal{{background:{S.c('border')};width:1px;}} QSplitter::handle:horizontal:hover{{background:{S.c('accent')};width:2px;}}")

        self._sidebar=SideBar()
        self._sidebar.new_chat.connect(self._new_conv)
        self._sidebar.selected.connect(self._load_conv)
        self._sidebar.deleted.connect(self._del_conv)
        self._sidebar.renamed.connect(self._ren_conv)
        self._h_split.addWidget(self._sidebar)

        # Vertical splitter: chat messages | input  ← THIS IS THE KEY RESIZE
        self._v_split=QSplitter(Qt.Vertical)
        self._v_split.setHandleWidth(5)
        self._v_split.setStyleSheet(f"""
            QSplitter::handle:vertical{{
                background:{S.c('border')};
                height:5px;
                margin:0 8px;
                border-radius:2px;
            }}
            QSplitter::handle:vertical:hover{{
                background:{S.c('accent')};
            }}
        """)

        self._chat=ChatArea(); self._v_split.addWidget(self._chat)
        self._input=InputArea(); self._input.send.connect(self._send); self._v_split.addWidget(self._input)
        self._v_split.setSizes([580,110])
        self._v_split.setCollapsible(0,False)
        self._v_split.setCollapsible(1,False)

        self._h_split.addWidget(self._v_split)
        self._h_split.setSizes([S.l("sidebar_w",260), 860])
        self._h_split.setCollapsible(0,True)
        self._h_split.setCollapsible(1,False)

        body.addWidget(self._h_split); ml.addLayout(body)

        # Status bar
        self._sb=QFrame(); self._sb.setFixedHeight(22)
        self._sb.setStyleSheet(f"QFrame{{background:{S.c('status')};border:none;border-radius:0;}}")
        sbl=QHBoxLayout(self._sb); sbl.setContentsMargins(10,0,10,0); sbl.setSpacing(16)
        self._sb_status=lbl("● Ready",f"color:{S.c('status_txt')};font-size:{S.l('font_size')-3}px;font-family:'Consolas';")
        self._sb_model=lbl("No model",f"color:{S.c('status_txt')};font-size:{S.l('font_size')-3}px;font-family:'Consolas';")
        self._sb_folder=lbl("",f"color:{S.c('status_txt')};font-size:{S.l('font_size')-3}px;font-family:'Consolas';")
        sbl.addWidget(self._sb_status); sbl.addWidget(self._sb_model); sbl.addStretch(); sbl.addWidget(self._sb_folder)
        ml.addWidget(self._sb)
        m=S.active()
        if m: self._sb_model.setText(f"⬡ {m.get('display_name','')}")

    def _ref_models(self):
        self._model_cb.blockSignals(True); self._model_cb.clear()
        ms=S.models()
        if not ms: self._model_cb.addItem("No models — click 🤖"); self._model_cb.setEnabled(False)
        else:
            self._model_cb.setEnabled(True); aid=S.a("active_model")
            for i,m in enumerate(ms):
                self._model_cb.addItem(m.get("display_name",m.get("model_name","?")))
                self._model_cb.setItemData(i,m["id"],Qt.UserRole)
                if m["id"]==aid: self._model_cb.setCurrentIndex(i)
        self._model_cb.blockSignals(False)

    def _on_model(self,idx):
        mid=self._model_cb.itemData(idx,Qt.UserRole)
        if mid:
            S.set_a("active_model",mid); m=S.active()
            self._sb_model.setText(f"⬡ {m.get('display_name','')}" if m else "")

    def _init_data(self):
        cvs=DB.all()
        if cvs: self._load_conv(cvs[0]["id"]); self._sidebar.load(cvs[0]["id"])
        else: self._sidebar.load(); self._chat.welcome(S.active().get("display_name","") if S.active() else "")

    def _load_conv(self,cid):
        cv=DB.get(cid)
        if not cv: return
        self._conv=cv; self._chat.clear()
        for msg in cv.get("messages",[]): self._chat.add(msg["role"],msg["content"],msg.get("ts",""))
        if not cv.get("messages"): self._chat.welcome(S.active().get("display_name","") if S.active() else "")
        self._title_lbl.setText(cv.get("name","Chat"))
        self._folder=cv.get("folder","")
        self._folder_btn.setText(f"📁  {Path(self._folder).name}" if self._folder else "📁  Open Folder")
        self._sb_folder.setText(f"📁 {Path(self._folder).name}" if self._folder else "")
        self._sidebar.set_active(cid)

    def _new_conv(self):
        m=S.active(); cv=DB.new(m,self._folder); self._conv=cv
        self._chat.clear(); self._chat.welcome(m.get("display_name","") if m else "")
        self._title_lbl.setText(cv.get("name","New Chat")); self._sidebar.load(cv["id"]); self._input.focus()

    def _del_conv(self,cid):
        DB.delete(cid)
        if self._conv and self._conv.get("id")==cid: self._conv=None; self._chat.clear()
        cvs=DB.all()
        if cvs: self._load_conv(cvs[0]["id"]); self._sidebar.load(cvs[0]["id"])
        else: self._sidebar.load()

    def _ren_conv(self,cid,name):
        DB.rename(cid,name)
        if self._conv and self._conv.get("id")==cid: self._conv["name"]=name; self._title_lbl.setText(name)
        self._sidebar.load(self._conv["id"] if self._conv else None)

    def _pick_folder(self):
        f=QFileDialog.getExistingDirectory(self,"Select Project Folder",self._folder or str(Path.home()))
        if f:
            self._folder=f
            self._folder_btn.setText(f"📁  {Path(f).name}")
            self._sb_folder.setText(f"📁 {Path(f).name}")
            if self._conv: self._conv["folder"]=f; DB.save(self._conv)

    def _toggle_sidebar(self): self._sidebar.setVisible(not self._sidebar.isVisible())
    def _toggle_pin(self,on):
        fl=self.windowFlags()
        if on: self.setWindowFlags(fl|Qt.WindowStaysOnTopHint)
        else: self.setWindowFlags(fl&~Qt.WindowStaysOnTopHint)
        self.show()
    def _go_mini(self): self.hide(); self._mini.show(); self._mini.activateWindow()
    def _expand(self): self._mini.hide(); self.show(); self.activateWindow(); self.raise_()
    def _open_settings(self): dlg=SettingsDlg(self); dlg.saved.connect(self._reload); dlg.exec_()
    def _open_customize(self): dlg=CustomizeDlg(self); dlg.applied.connect(self._reload); dlg.exec_()

    def _reload(self):
        QApplication.instance().setStyleSheet(make_css())
        cid=self._conv["id"] if self._conv else None
        old=self.centralWidget(); self._build_ui()
        if old: old.deleteLater()
        self._mini=MiniW(); self._mini.expand.connect(self._expand); self._mini.send.connect(self._send)
        self._ref_models()
        cvs=DB.all()
        if cid: self._load_conv(cid); self._sidebar.load(cid)
        elif cvs: self._load_conv(cvs[0]["id"]); self._sidebar.load(cvs[0]["id"])
        else: self._sidebar.load(); self._chat.welcome(S.active().get("display_name","") if S.active() else "")

    def _sys(self):
        p=[f"You are {APP} AI — professional AI assistant. Use markdown for code. Keep context from conversation history."]
        if self._folder:
            try:
                root=Path(self._folder); lines=[f"📁 {root.name}/"]; cnt=[0]; skip={'.git','node_modules','__pycache__','.venv','venv','dist','build'}
                def walk(d,pfx,depth):
                    if depth>3 or cnt[0]>60: return
                    try:
                        for i,it in enumerate(sorted(d.iterdir(),key=lambda x:(x.is_file(),x.name.lower()))):
                            if cnt[0]>60: lines.append(f"{pfx}  …"); return
                            if it.name.startswith('.') and it.name not in{'.env','.gitignore'}: continue
                            if it.is_dir() and it.name in skip: continue
                            last=i==len(list(d.iterdir()))-1
                            lines.append(f"{pfx}{'└── ' if last else '├── '}{it.name}"); cnt[0]+=1
                            if it.is_dir(): walk(it,pfx+("    " if last else "│   "),depth+1)
                    except: pass
                walk(root,"",1); p.append(f"\nProject: {self._folder}\n\n{chr(10).join(lines)}")
            except: pass
        return "\n".join(p)

    def _send(self,text):
        m=S.active()
        if not m:
            QMessageBox.information(self,"No Model",f"Click the 🤖 icon in the left bar to add an AI model first.\n\nSupported: Anthropic · OpenAI · Google · Groq · Ollama · Custom")
            return
        if not self._conv: self._conv=DB.new(m,self._folder); self._sidebar.load(self._conv["id"])
        DB.add_msg(self._conv,"user",text); self._chat.add("user",text)
        if len(self._conv["messages"])==1:
            nm=text[:46]+("…" if len(text)>46 else "")
            self._conv["name"]=nm; DB.save(self._conv); self._title_lbl.setText(nm); self._sidebar.load(self._conv["id"])
        self._input.set_enabled(False); self._sb_status.setText("● Generating…")
        self._chat.show_typing()
        api_msgs=[{"role":mg["role"],"content":mg["content"]} for mg in self._conv["messages"]]
        self._worker=APIWorker(m,api_msgs,self._sys())
        self._buf=""; self._sw=None
        self._worker.chunk.connect(self._on_chunk)
        self._worker.done.connect(self._on_done)
        self._worker.err.connect(self._on_err)
        self._worker.start()

    def _on_chunk(self,t):
        if self._sw is None: self._chat.rm_ty(); self._sw=self._chat.start_stream()
        self._chat.stream(t); self._buf+=t

    def _on_done(self,full):
        self._chat.end_stream(); final=full or self._buf
        if not self._buf and final: self._chat.rm_ty(); self._chat.add("assistant",final)
        if final and self._conv: DB.add_msg(self._conv,"assistant",final)
        self._buf=""; self._sw=None; self._input.set_enabled(True); self._input.focus()
        self._sb_status.setText("● Ready")

    def _on_err(self,msg):
        self._chat.rm_ty(); self._chat.end_stream()
        self._chat.add("assistant",f"**Error**\n\n{msg}")
        self._buf=""; self._sw=None; self._input.set_enabled(True); self._input.focus()
        self._sb_status.setText("● Error")

    def _shortcuts(self):
        for key,fn in [("Ctrl+N",self._new_conv),("Ctrl+B",self._toggle_sidebar),
                       ("Ctrl+,",self._open_customize),("Ctrl+T",self._actbar._do_pin),
                       ("Ctrl+M",self._go_mini),("Ctrl+S",self._open_settings)]:
            QShortcut(QKeySequence(key),self,fn)

    def closeEvent(self,e):
        if self._worker and self._worker.isRunning(): self._worker.terminate(); self._worker.wait(800)
        e.accept()

# ─── Entry ───────────────────────────────────────────────────
def main():
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling,True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps,True)
    app=QApplication(sys.argv)
    app.setApplicationName(APP); app.setApplicationVersion(VER)
    S.load()
    app.setFont(QFont(S.t("font_ui","Segoe UI"),S.l("font_size",13)))
    app.setStyleSheet(make_css())
    win=MainWin(); win.show()
    sys.exit(app.exec_())

if __name__=="__main__":
    main()
