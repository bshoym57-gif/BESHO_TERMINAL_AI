#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BESHOY MAGDY — AI Terminal  v2.0
Modern · Clean · Professional
"""

import sys, os, json, uuid, re, time, datetime, shutil
from pathlib import Path

try:
    from PyQt5.QtWidgets import *
    from PyQt5.QtCore import *
    from PyQt5.QtGui import *
except ImportError:
    os.system(f'"{sys.executable}" -m pip install PyQt5 --quiet')
    from PyQt5.QtWidgets import *
    from PyQt5.QtCore import *
    from PyQt5.QtGui import *

try:
    import requests; HAS_REQ = True
except ImportError:
    HAS_REQ = False

# ─────────────────────────────────────────────────────────
APP_NAME   = "BESHOY MAGDY"
APP_VER    = "2.0"
DATA_DIR   = Path.home() / ".bm_ai_v2"
CONV_DIR   = DATA_DIR / "conversations"
FONTS_DIR  = DATA_DIR / "fonts"
SETS_FILE  = DATA_DIR / "settings.json"
for d in (DATA_DIR, CONV_DIR, FONTS_DIR): d.mkdir(parents=True, exist_ok=True)

# ─────────────────────────────────────────────────────────
# DEFAULT CONFIG
# ─────────────────────────────────────────────────────────
DEFAULT_CFG = {
    "colors": {
        "bg":           "#0F172A",
        "card":         "#111827",
        "card2":        "#1E293B",
        "border":       "#334155",
        "text":         "#E5E7EB",
        "text_sub":     "#64748B",
        "accent":       "#2563EB",
        "accent_h":     "#1D4ED8",
        "user_bg":      "#1E3A5F",
        "user_bd":      "#2563EB",
        "ai_bg":        "#111827",
        "ai_bd":        "#1E293B",
        "code_bg":      "#0F172A",
        "code_bd":      "#334155",
        "sidebar":      "#0B1120",
        "sidebar_h":    "#1E293B",
        "sidebar_act":  "#1E3A5F",
        "input_bg":     "#111827",
        "input_bd":     "#334155",
        "scrollbar":    "#1E293B",
        "scroll_h":     "#334155",
    },
    "layout": {
        "sidebar_w":    280,
        "radius":       10,
        "border_w":     1,
        "chat_w":       720,
        "font_size":    14,
        "scale":        100,
        "padding":      18,
        "msg_spacing":  8,
    },
    "typo": {
        "font_ui":      "Segoe UI",
        "font_mono":    "Consolas",
        "line_height":  "165%",
    },
    "window": {
        "on_top":       False,
        "models":       [],
        "active_model": None,
        "show_ts":      True,
        "stream":       True,
        "auto_scroll":  True,
    }
}

PRESETS = {
    "Modern Dark": {
        "bg":"#0F172A","card":"#111827","card2":"#1E293B","border":"#334155",
        "text":"#E5E7EB","text_sub":"#64748B","accent":"#2563EB","accent_h":"#1D4ED8",
        "user_bg":"#1E3A5F","user_bd":"#2563EB","ai_bg":"#111827","ai_bd":"#1E293B",
        "code_bg":"#0F172A","code_bd":"#334155","sidebar":"#0B1120","sidebar_h":"#1E293B",
        "sidebar_act":"#1E3A5F","input_bg":"#111827","input_bd":"#334155",
        "scrollbar":"#1E293B","scroll_h":"#334155",
    },
    "Midnight Blue": {
        "bg":"#0A0F1E","card":"#0D1526","card2":"#112040","border":"#1E3A5F",
        "text":"#CBD5E1","text_sub":"#475569","accent":"#3B82F6","accent_h":"#2563EB",
        "user_bg":"#0F2040","user_bd":"#3B82F6","ai_bg":"#0D1526","ai_bd":"#1E3A5F",
        "code_bg":"#080D18","code_bd":"#1E3A5F","sidebar":"#070C18","sidebar_h":"#0F2040",
        "sidebar_act":"#1E3A5F","input_bg":"#0D1526","input_bd":"#1E3A5F",
        "scrollbar":"#112040","scroll_h":"#1E3A5F",
    },
    "Pure Black": {
        "bg":"#000000","card":"#0A0A0A","card2":"#111111","border":"#222222",
        "text":"#F1F5F9","text_sub":"#4B5563","accent":"#6366F1","accent_h":"#4F46E5",
        "user_bg":"#16102A","user_bd":"#6366F1","ai_bg":"#0A0A0A","ai_bd":"#111111",
        "code_bg":"#050505","code_bd":"#222222","sidebar":"#050505","sidebar_h":"#111111",
        "sidebar_act":"#16102A","input_bg":"#0A0A0A","input_bd":"#222222",
        "scrollbar":"#111111","scroll_h":"#222222",
    },
    "Soft Gray": {
        "bg":"#18181B","card":"#1C1C1F","card2":"#27272A","border":"#3F3F46",
        "text":"#F4F4F5","text_sub":"#71717A","accent":"#22D3EE","accent_h":"#06B6D4",
        "user_bg":"#0C3040","user_bd":"#22D3EE","ai_bg":"#1C1C1F","ai_bd":"#27272A",
        "code_bg":"#18181B","code_bd":"#3F3F46","sidebar":"#111113","sidebar_h":"#27272A",
        "sidebar_act":"#0C3040","input_bg":"#1C1C1F","input_bd":"#3F3F46",
        "scrollbar":"#27272A","scroll_h":"#3F3F46",
    },
    "Forest": {
        "bg":"#0D1F17","card":"#111E18","card2":"#162B1E","border":"#1A4030",
        "text":"#D1FAE5","text_sub":"#4B7A5E","accent":"#10B981","accent_h":"#059669",
        "user_bg":"#0A2E1E","user_bd":"#10B981","ai_bg":"#111E18","ai_bd":"#162B1E",
        "code_bg":"#091710","code_bd":"#1A4030","sidebar":"#091710","sidebar_h":"#162B1E",
        "sidebar_act":"#0A2E1E","input_bg":"#111E18","input_bd":"#1A4030",
        "scrollbar":"#162B1E","scroll_h":"#1A4030",
    },
}

PROVIDERS = {
    "anthropic": {"name":"Anthropic (Claude)","url":"https://api.anthropic.com/v1/messages",
                  "models":["claude-opus-4-5","claude-sonnet-4-5","claude-haiku-3-5"],"fmt":"anthropic"},
    "openai":    {"name":"OpenAI (GPT)","url":"https://api.openai.com/v1/chat/completions",
                  "models":["gpt-4o","gpt-4o-mini","gpt-4-turbo","gpt-3.5-turbo"],"fmt":"openai"},
    "google":    {"name":"Google Gemini","url":"https://generativelanguage.googleapis.com",
                  "models":["gemini-1.5-pro","gemini-1.5-flash"],"fmt":"google"},
    "groq":      {"name":"Groq","url":"https://api.groq.com/openai/v1/chat/completions",
                  "models":["llama-3.3-70b-versatile","mixtral-8x7b-32768","gemma2-9b-it"],"fmt":"openai"},
    "ollama":    {"name":"Ollama (Local)","url":"http://localhost:11434/api/chat",
                  "models":[],"fmt":"ollama"},
    "custom":    {"name":"Custom API","url":"","models":[],"fmt":"openai"},
}

# ─────────────────────────────────────────────────────────
# SETTINGS
# ─────────────────────────────────────────────────────────
import copy

class Settings:
    def __init__(self):
        self._d = copy.deepcopy(DEFAULT_CFG)
        self.load()

    def load(self):
        try:
            if SETS_FILE.exists():
                saved = json.loads(SETS_FILE.read_text(encoding="utf-8"))
                self._merge(self._d, saved)
        except Exception: pass

    def _merge(self, base, update):
        for k, v in update.items():
            if isinstance(v, dict) and k in base and isinstance(base[k], dict):
                self._merge(base[k], v)
            else:
                base[k] = v

    def save(self):
        try: SETS_FILE.write_text(json.dumps(self._d, indent=2), encoding="utf-8")
        except Exception as e: print(f"Save error: {e}")

    def c(self, key): return self._d["colors"].get(key, "#000000")
    def l(self, key): return self._d["layout"].get(key, 0)
    def t(self, key): return self._d["typo"].get(key, "")
    def w(self, key): return self._d["window"].get(key)

    def set_c(self, k, v): self._d["colors"][k]=v; self.save()
    def set_l(self, k, v): self._d["layout"][k]=v; self.save()
    def set_t(self, k, v): self._d["typo"][k]=v; self.save()
    def set_w(self, k, v): self._d["window"][k]=v; self.save()

    def get_models(self): return self._d["window"].get("models",[])
    def add_model(self, m):
        m["id"]=str(uuid.uuid4()); self._d["window"].setdefault("models",[]).append(m); self.save(); return m["id"]
    def del_model(self, mid):
        self._d["window"]["models"]=[x for x in self.get_models() if x.get("id")!=mid]; self.save()
    def active_model(self):
        aid=self._d["window"].get("active_model")
        for m in self.get_models():
            if m.get("id")==aid: return m
        mods=self.get_models(); return mods[0] if mods else None

    def apply_preset(self, name):
        if name in PRESETS:
            self._d["colors"].update(PRESETS[name])
            self.save()

    def get_scale(self): return self._d["layout"].get("scale",100)/100.0

    def load_user_font(self, path: str) -> str:
        """Load a TTF/OTF font file and return family name."""
        try:
            dest = FONTS_DIR / Path(path).name
            shutil.copy2(path, dest)
            fid = QFontDatabase.addApplicationFont(str(dest))
            if fid >= 0:
                families = QFontDatabase.applicationFontFamilies(fid)
                if families: return families[0]
        except Exception as e: print(f"Font load error: {e}")
        return ""

# ─────────────────────────────────────────────────────────
# STORAGE
# ─────────────────────────────────────────────────────────
class Store:
    def new(self, model=None, folder=""):
        now=datetime.datetime.now()
        c={"id":str(uuid.uuid4()),"name":f"Chat {now.strftime('%d/%m %H:%M')}",
           "created":now.isoformat(),"updated":now.isoformat(),
           "model":model or {},"folder":folder,"messages":[]}
        self._w(c); return c

    def all(self):
        out=[]
        try:
            for f in sorted(CONV_DIR.iterdir(),key=lambda p:p.stat().st_mtime,reverse=True):
                if f.suffix==".json":
                    try: out.append(json.loads(f.read_text(encoding="utf-8")))
                    except: pass
        except: pass
        return out

    def get(self,cid):
        p=CONV_DIR/f"{cid}.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None

    def save(self,c): c["updated"]=datetime.datetime.now().isoformat(); self._w(c)
    def delete(self,cid):
        p=CONV_DIR/f"{cid}.json"
        if p.exists(): p.unlink()
    def rename(self,cid,name):
        c=self.get(cid)
        if c: c["name"]=name; self._w(c)
    def add_msg(self,c,role,content):
        m={"id":str(uuid.uuid4()),"role":role,"content":content,"ts":datetime.datetime.now().isoformat()}
        c["messages"].append(m); self.save(c); return m
    def _w(self,c):
        (CONV_DIR/f"{c['id']}.json").write_text(json.dumps(c,indent=2,ensure_ascii=False),encoding="utf-8")

# ─────────────────────────────────────────────────────────
# API WORKER
# ─────────────────────────────────────────────────────────
class APIWorker(QThread):
    chunk=pyqtSignal(str); done=pyqtSignal(str); err=pyqtSignal(str)
    def __init__(self,model,messages,system=""):
        super().__init__(); self.model=model; self.messages=messages; self.system=system; self._buf=""
    def run(self):
        if not HAS_REQ: self.err.emit("⚠ Install requests: pip install requests"); return
        try:
            p=self.model.get("provider","openai")
            fmt=PROVIDERS.get(p,{}).get("fmt","openai")
            ak=self.model.get("api_key",""); mn=self.model.get("model_name","")
            bu=self.model.get("base_url","") or PROVIDERS.get(p,{}).get("url","")
            if fmt=="anthropic": self._anthropic(ak,mn,bu)
            elif fmt=="google": self._google(ak,mn)
            elif fmt=="ollama": self._ollama(bu,mn)
            else: self._openai(ak,mn,bu)
        except Exception as e: self.err.emit(f"⚠ {e}")

    def _anthropic(self,ak,mn,url):
        hdrs={"x-api-key":ak,"anthropic-version":"2023-06-01","content-type":"application/json"}
        msgs=[{"role":"user" if m["role"]=="user" else "assistant","content":m["content"]} for m in self.messages]
        body={"model":mn,"max_tokens":4096,"messages":msgs,"stream":True}
        if self.system: body["system"]=self.system
        r=requests.post(url,headers=hdrs,json=body,stream=True,timeout=60)
        if r.status_code!=200: self.err.emit(f"⚠ {r.status_code}: {r.text[:200]}"); return
        for line in r.iter_lines():
            if not line: continue
            l=line.decode("utf-8","replace")
            if l.startswith("data: "):
                ds=l[6:]
                if ds=="[DONE]": break
                try:
                    d=json.loads(ds)
                    if d.get("type")=="content_block_delta":
                        txt=d.get("delta",{}).get("text","")
                        if txt: self._buf+=txt; self.chunk.emit(txt)
                except: pass
        self.done.emit(self._buf)

    def _openai(self,ak,mn,url):
        if not url: url="https://api.openai.com/v1/chat/completions"
        hdrs={"Authorization":f"Bearer {ak}","Content-Type":"application/json"}
        msgs=[{"role":"system","content":self.system}] if self.system else []
        msgs+=[{"role":m["role"],"content":m["content"]} for m in self.messages]
        r=requests.post(url,headers=hdrs,json={"model":mn,"messages":msgs,"stream":True,"max_tokens":4096},stream=True,timeout=60)
        if r.status_code!=200: self.err.emit(f"⚠ {r.status_code}: {r.text[:200]}"); return
        for line in r.iter_lines():
            if not line: continue
            l=line.decode("utf-8","replace")
            if l.startswith("data: "):
                ds=l[6:].strip()
                if ds=="[DONE]": break
                try:
                    txt=json.loads(ds)["choices"][0].get("delta",{}).get("content","")
                    if txt: self._buf+=txt; self.chunk.emit(txt)
                except: pass
        self.done.emit(self._buf)

    def _google(self,ak,mn):
        url=f"https://generativelanguage.googleapis.com/v1beta/models/{mn}:generateContent?key={ak}"
        parts=[{"role":"user" if m["role"]=="user" else "model","parts":[{"text":m["content"]}]} for m in self.messages]
        r=requests.post(url,json={"contents":parts,"generationConfig":{"maxOutputTokens":4096}},timeout=60)
        if r.status_code!=200: self.err.emit(f"⚠ {r.status_code}: {r.text[:200]}"); return
        txt=r.json()["candidates"][0]["content"]["parts"][0]["text"]
        for ch in txt: self._buf+=ch; self.chunk.emit(ch); time.sleep(0.004)
        self.done.emit(self._buf)

    def _ollama(self,url,mn):
        if not url: url="http://localhost:11434/api/chat"
        msgs=[]
        if self.system: msgs.append({"role":"system","content":self.system})
        msgs+=[{"role":m["role"],"content":m["content"]} for m in self.messages]
        r=requests.post(url,json={"model":mn,"messages":msgs,"stream":True},stream=True,timeout=120)
        if r.status_code!=200: self.err.emit(f"⚠ {r.status_code}: {r.text[:200]}"); return
        for line in r.iter_lines():
            if not line: continue
            try:
                d=json.loads(line.decode("utf-8","replace"))
                txt=d.get("message",{}).get("content","")
                if txt: self._buf+=txt; self.chunk.emit(txt)
                if d.get("done"): break
            except: pass
        self.done.emit(self._buf)

# ─────────────────────────────────────────────────────────
# STYLESHEET GENERATOR
# ─────────────────────────────────────────────────────────
def make_css(s: Settings) -> str:
    c=s._d["colors"]; l=s._d["layout"]; t=s._d["typo"]
    fs=l["font_size"]; r=l["radius"]; bw=l["border_w"]
    ui=t["font_ui"]; mono=t["font_mono"]; lh=t["line_height"]
    pad=l["padding"]
    return f"""
* {{ box-sizing: border-box; }}
QMainWindow, QDialog {{ background:{c['bg']}; color:{c['text']}; font-family:"{ui}"; font-size:{fs}px; }}
QWidget {{ color:{c['text']}; font-family:"{ui}"; background:transparent; }}

/* ── Scrollbar ─────────────── */
QScrollBar:vertical {{ background:{c['bg']}; width:7px; border-radius:3px; margin:0; }}
QScrollBar::handle:vertical {{ background:{c['scrollbar']}; border-radius:3px; min-height:24px; }}
QScrollBar::handle:vertical:hover {{ background:{c['scroll_h']}; }}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {{ height:0; }}
QScrollBar:horizontal {{ background:{c['bg']}; height:7px; border-radius:3px; margin:0; }}
QScrollBar::handle:horizontal {{ background:{c['scrollbar']}; border-radius:3px; }}
QScrollBar::handle:horizontal:hover {{ background:{c['scroll_h']}; }}
QScrollBar::add-line:horizontal,QScrollBar::sub-line:horizontal {{ width:0; }}

/* ── Inputs ─────────────────── */
QLineEdit {{ background:{c['input_bg']}; color:{c['text']}; border:{bw}px solid {c['input_bd']}; border-radius:{r}px; padding:8px 14px; font-size:{fs}px; selection-background-color:{c['accent']}; selection-color:#fff; }}
QLineEdit:focus {{ border-color:{c['accent']}; }}
QLineEdit::placeholder {{ color:{c['text_sub']}; }}
QTextEdit,QPlainTextEdit {{ background:{c['input_bg']}; color:{c['text']}; border:{bw}px solid {c['input_bd']}; border-radius:{r}px; padding:10px 14px; font-size:{fs}px; selection-background-color:{c['accent']}; selection-color:#fff; }}
QTextEdit:focus,QPlainTextEdit:focus {{ border-color:{c['accent']}; }}

/* ── ComboBox ───────────────── */
QComboBox {{ background:{c['input_bg']}; color:{c['text']}; border:{bw}px solid {c['input_bd']}; border-radius:{r}px; padding:7px 14px; font-size:{fs}px; min-width:160px; }}
QComboBox:hover {{ border-color:{c['accent']}; }}
QComboBox::drop-down {{ border:none; width:28px; }}
QComboBox::down-arrow {{ image:none; border-left:4px solid transparent; border-right:4px solid transparent; border-top:5px solid {c['text_sub']}; margin-right:10px; }}
QComboBox QAbstractItemView {{ background:{c['card2']}; color:{c['text']}; border:{bw}px solid {c['border']}; border-radius:{r}px; selection-background-color:{c['accent']}; selection-color:#fff; padding:4px; outline:none; }}
QComboBox QAbstractItemView::item {{ padding:8px 14px; border-radius:{max(r-2,4)}px; margin:1px; }}

/* ── Buttons ────────────────── */
QPushButton {{ background:{c['card2']}; color:{c['text']}; border:{bw}px solid {c['border']}; border-radius:{r}px; padding:8px 18px; font-size:{fs}px; font-family:"{ui}"; }}
QPushButton:hover {{ border-color:{c['accent']}; color:{c['accent']}; background:{c['card2']}; }}
QPushButton:pressed {{ background:{c['bg']}; }}
QPushButton:disabled {{ color:{c['text_sub']}; border-color:{c['border']}; }}
QPushButton#primary {{ background:{c['accent']}; color:#ffffff; border:none; font-weight:600; }}
QPushButton#primary:hover {{ background:{c['accent_h']}; }}
QPushButton#ghost {{ background:transparent; border:none; color:{c['text_sub']}; padding:6px 10px; }}
QPushButton#ghost:hover {{ color:{c['text']}; background:{c['sidebar_h']}; border-radius:{r}px; }}
QPushButton#icon {{ background:transparent; border:none; color:{c['text_sub']}; padding:0; }}
QPushButton#icon:hover {{ color:{c['accent']}; }}

/* ── CheckBox ───────────────── */
QCheckBox {{ color:{c['text']}; spacing:10px; }}
QCheckBox::indicator {{ width:17px; height:17px; border-radius:4px; border:{bw}px solid {c['border']}; background:{c['input_bg']}; }}
QCheckBox::indicator:checked {{ background:{c['accent']}; border-color:{c['accent']}; }}

/* ── SpinBox ────────────────── */
QSpinBox {{ background:{c['input_bg']}; color:{c['text']}; border:{bw}px solid {c['input_bd']}; border-radius:{r}px; padding:7px 14px; font-size:{fs}px; }}
QSpinBox:focus {{ border-color:{c['accent']}; }}
QSpinBox::up-button,QSpinBox::down-button {{ width:20px; border:none; background:transparent; }}
QSpinBox::up-arrow {{ border-left:4px solid transparent; border-right:4px solid transparent; border-bottom:5px solid {c['text_sub']}; }}
QSpinBox::down-arrow {{ border-left:4px solid transparent; border-right:4px solid transparent; border-top:5px solid {c['text_sub']}; }}

/* ── Slider ─────────────────── */
QSlider::groove:horizontal {{ height:4px; background:{c['border']}; border-radius:2px; }}
QSlider::handle:horizontal {{ background:{c['accent']}; width:14px; height:14px; margin:-5px 0; border-radius:7px; }}
QSlider::sub-page:horizontal {{ background:{c['accent']}; border-radius:2px; }}

/* ── Tabs ───────────────────── */
QTabWidget::pane {{ border:none; background:{c['bg']}; }}
QTabBar::tab {{ background:transparent; color:{c['text_sub']}; border:none; border-bottom:2px solid transparent; padding:10px 18px; font-size:{fs-1}px; margin-right:2px; }}
QTabBar::tab:selected {{ color:{c['accent']}; border-bottom:2px solid {c['accent']}; }}
QTabBar::tab:hover {{ color:{c['text']}; }}

/* ── ListWidget ─────────────── */
QListWidget {{ background:transparent; border:none; outline:none; }}
QListWidget::item {{ padding:10px 14px; border-radius:{r}px; margin:1px 4px; color:{c['text_sub']}; font-size:{fs-1}px; }}
QListWidget::item:hover {{ background:{c['sidebar_h']}; color:{c['text']}; }}
QListWidget::item:selected {{ background:{c['sidebar_act']}; color:{c['accent']}; }}

/* ── GroupBox ───────────────── */
QGroupBox {{ color:{c['text_sub']}; border:{bw}px solid {c['border']}; border-radius:{r}px; margin-top:16px; padding:18px 12px 12px; font-size:{fs-2}px; font-weight:700; letter-spacing:1px; text-transform:uppercase; }}
QGroupBox::title {{ subcontrol-origin:margin; subcontrol-position:top left; left:12px; padding:0 6px; background:{c['card']}; color:{c['accent']}; font-size:{fs-3}px; }}

/* ── Menu ───────────────────── */
QMenu {{ background:{c['card2']}; color:{c['text']}; border:{bw}px solid {c['border']}; border-radius:{r}px; padding:6px; }}
QMenu::item {{ padding:8px 16px; border-radius:{max(r-2,4)}px; }}
QMenu::item:selected {{ background:{c['sidebar_h']}; color:{c['accent']}; }}
QMenu::separator {{ height:1px; background:{c['border']}; margin:4px 8px; }}

/* ── ToolTip ────────────────── */
QToolTip {{ background:{c['card2']}; color:{c['text']}; border:{bw}px solid {c['border']}; padding:6px 10px; border-radius:{r}px; font-size:{fs-2}px; }}

/* ── ScrollArea ─────────────── */
QScrollArea {{ border:none; background:transparent; }}
"""

# ─────────────────────────────────────────────────────────
# COLOR BUTTON WIDGET
# ─────────────────────────────────────────────────────────
class ColorBtn(QPushButton):
    color_changed=pyqtSignal(str)
    def __init__(self,color="#000000",parent=None):
        super().__init__(parent); self._color=color; self._paint()
        self.setFixedSize(40,28); self.clicked.connect(self._pick)
        self.setCursor(QCursor(Qt.PointingHandCursor))
    def _paint(self):
        self.setStyleSheet(f"QPushButton{{background:{self._color};border:1px solid rgba(255,255,255,0.15);border-radius:6px;}} QPushButton:hover{{border-color:rgba(255,255,255,0.4);}}")
    def _pick(self):
        c=QColorDialog.getColor(QColor(self._color),self,"Pick Color",QColorDialog.ShowAlphaChannel)
        if c.isValid(): self._color=c.name(); self._paint(); self.color_changed.emit(self._color)
    def value(self): return self._color
    def set_color(self,c): self._color=c; self._paint()

# ─────────────────────────────────────────────────────────
# CUSTOMIZATION DIALOG
# ─────────────────────────────────────────────────────────
class CustomizeDialog(QDialog):
    applied=pyqtSignal()
    def __init__(self,parent,s:Settings):
        super().__init__(parent); self._s=s; self._pickers={}; self._sliders={}; self._font_combos={}
        self.setWindowTitle(f"{APP_NAME} — Customize Interface")
        self.setMinimumSize(820,620); self.setModal(True)
        self._setup()

    def _setup(self):
        s=self._s; c=s._d["colors"]; l=s._d["layout"]; t=s._d["typo"]
        bg=c['bg']; card=c['card']; brd=c['border']; txt=c['text']; sub=c['text_sub']; acc=c['accent']

        lay=QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.setSpacing(0)

        # Header
        hdr=QFrame(); hdr.setFixedHeight(60)
        hdr.setStyleSheet(f"QFrame{{background:{card};border-bottom:1px solid {brd};}}")
        hl=QHBoxLayout(hdr); hl.setContentsMargins(24,0,24,0)
        tl=QLabel("✦  Customize Interface")
        tl.setStyleSheet(f"color:{acc};font-size:17px;font-weight:700;font-family:'{t['font_ui']}';letter-spacing:0.5px;")
        hl.addWidget(tl); hl.addStretch()

        # Preset dropdown
        preset_lbl=QLabel("Preset:")
        preset_lbl.setStyleSheet(f"color:{sub};font-size:13px;")
        hl.addWidget(preset_lbl)
        self._preset=QComboBox()
        self._preset.addItem("─ Select Preset ─")
        for name in PRESETS: self._preset.addItem(name)
        self._preset.currentTextChanged.connect(self._apply_preset)
        hl.addWidget(self._preset)
        lay.addWidget(hdr)

        # Body
        body=QHBoxLayout(); body.setContentsMargins(0,0,0,0); body.setSpacing(0)

        # Left nav
        nav=QFrame(); nav.setFixedWidth(168)
        nav.setStyleSheet(f"QFrame{{background:{card};border-right:1px solid {brd};}}")
        nl=QVBoxLayout(nav); nl.setContentsMargins(8,12,8,12); nl.setSpacing(4)
        self._nav_btns=[]; tabs_data=["🎨  Colors","📐  Layout","🔤  Typography","✦  About"]
        for i,lbl in enumerate(tabs_data):
            b=QPushButton(lbl); b.setCheckable(True)
            b.setStyleSheet(f"""QPushButton{{background:transparent;border:none;border-radius:8px;
                padding:10px 14px;text-align:left;font-size:13px;color:{sub};}}
                QPushButton:hover{{background:{c['sidebar_h']};color:{txt};}}
                QPushButton:checked{{background:{c['sidebar_act']};color:{acc};font-weight:600;}}""")
            b.setCursor(QCursor(Qt.PointingHandCursor))
            b.clicked.connect(lambda _,idx=i: self._show_tab(idx))
            nl.addWidget(b); self._nav_btns.append(b)
        nl.addStretch(); self._nav_btns[0].setChecked(True)

        # Tab stack
        self._stack=QStackedWidget()
        self._stack.setStyleSheet(f"background:{bg};")
        self._stack.addWidget(self._build_colors_tab(c,txt,sub,acc,card,brd))
        self._stack.addWidget(self._build_layout_tab(l,txt,sub,acc,card,brd))
        self._stack.addWidget(self._build_typo_tab(t,txt,sub,acc,card,brd))
        self._stack.addWidget(self._build_about_tab(txt,sub,acc,card,brd))

        body.addWidget(nav); body.addWidget(self._stack)
        lay.addLayout(body)

        # Footer
        ftr=QFrame(); ftr.setFixedHeight(58)
        ftr.setStyleSheet(f"QFrame{{background:{card};border-top:1px solid {brd};}}")
        fl=QHBoxLayout(ftr); fl.setContentsMargins(24,0,24,0); fl.setSpacing(12)

        reset_btn=QPushButton("↺  Reset Defaults")
        reset_btn.setStyleSheet(f"QPushButton{{background:transparent;color:{sub};border:1px solid {brd};border-radius:8px;padding:8px 16px;font-size:13px;}} QPushButton:hover{{color:{txt};border-color:{txt};}}")
        reset_btn.clicked.connect(self._reset_defaults)

        fl.addWidget(reset_btn); fl.addStretch()

        cancel_btn=QPushButton("Cancel")
        cancel_btn.setStyleSheet(f"QPushButton{{background:transparent;color:{sub};border:1px solid {brd};border-radius:8px;padding:8px 18px;font-size:13px;}} QPushButton:hover{{color:{txt};}}")
        cancel_btn.clicked.connect(self.reject)

        apply_btn=QPushButton("  Apply Changes  ")
        apply_btn.setObjectName("primary")
        apply_btn.setStyleSheet(f"QPushButton{{background:{acc};color:#fff;border:none;border-radius:8px;padding:8px 22px;font-size:13px;font-weight:600;}} QPushButton:hover{{background:{c['accent_h']};}}")
        apply_btn.clicked.connect(self._apply_all)

        fl.addWidget(cancel_btn); fl.addWidget(apply_btn)
        lay.addWidget(ftr)
        body.addWidget(nav); body.addWidget(self._stack)

    def _show_tab(self,idx):
        self._stack.setCurrentIndex(idx)
        for i,b in enumerate(self._nav_btns): b.setChecked(i==idx)

    def _row(self,lbl,widget,sub):
        row=QHBoxLayout(); row.setSpacing(12)
        l=QLabel(lbl); l.setStyleSheet(f"color:{sub};font-size:13px;min-width:160px;")
        row.addWidget(l); row.addWidget(widget); return row

    def _build_colors_tab(self,c,txt,sub,acc,card,brd):
        w=QWidget(); w.setStyleSheet(f"background:{self._s.c('bg')};")
        sc=QScrollArea(); sc.setWidget(w); sc.setWidgetResizable(True)
        sc.setStyleSheet("QScrollArea{border:none;background:transparent;}")
        lay=QVBoxLayout(w); lay.setContentsMargins(28,20,28,20); lay.setSpacing(6)

        sections=[
            ("BACKGROUNDS",["bg","card","card2","sidebar","code_bg","input_bg"]),
            ("TEXT & BORDERS",["text","text_sub","border","input_bd"]),
            ("ACCENT",["accent","accent_h"]),
            ("MESSAGES",["user_bg","user_bd","ai_bg","ai_bd"]),
            ("CODE BLOCK",["code_bg","code_bd"]),
            ("SIDEBAR",["sidebar","sidebar_h","sidebar_act"]),
            ("SCROLLBAR",["scrollbar","scroll_h"]),
        ]
        LABELS={"bg":"Background","card":"Card","card2":"Card 2","sidebar":"Sidebar","code_bg":"Code BG",
                "input_bg":"Input BG","text":"Primary Text","text_sub":"Secondary Text",
                "border":"Border","input_bd":"Input Border","accent":"Accent","accent_h":"Accent Hover",
                "user_bg":"User Msg BG","user_bd":"User Msg Border","ai_bg":"AI Msg BG",
                "ai_bd":"AI Msg Border","code_bd":"Code Border","sidebar_h":"Sidebar Hover",
                "sidebar_act":"Sidebar Active","scrollbar":"Scrollbar","scroll_h":"Scrollbar Hover"}

        for section_lbl,keys in sections:
            sl=QLabel(section_lbl)
            sl.setStyleSheet(f"color:{acc};font-size:11px;font-weight:700;letter-spacing:1.5px;margin-top:12px;padding-bottom:4px;")
            lay.addWidget(sl)
            line=QFrame(); line.setFixedHeight(1); line.setStyleSheet(f"background:{brd};margin-bottom:8px;")
            lay.addWidget(line)
            for key in keys:
                row=QHBoxLayout(); row.setSpacing(14)
                lbl=QLabel(LABELS.get(key,key)); lbl.setStyleSheet(f"color:{txt};font-size:13px;min-width:180px;")
                btn=ColorBtn(c.get(key,"#000000"))
                hex_lbl=QLabel(c.get(key,"#000000")); hex_lbl.setStyleSheet(f"color:{sub};font-size:12px;font-family:'Consolas';min-width:70px;")
                btn.color_changed.connect(lambda col,k=key,hl=hex_lbl: hl.setText(col))
                row.addWidget(lbl); row.addWidget(btn); row.addWidget(hex_lbl); row.addStretch()
                lay.addLayout(row); self._pickers[key]=btn
        lay.addStretch()
        return sc

    def _build_layout_tab(self,l,txt,sub,acc,card,brd):
        w=QWidget(); w.setStyleSheet(f"background:{self._s.c('bg')};")
        lay=QVBoxLayout(w); lay.setContentsMargins(28,24,28,24); lay.setSpacing(20)

        def slider_row(label, key, lo, hi, suffix=""):
            row=QHBoxLayout(); row.setSpacing(16)
            lbl=QLabel(label); lbl.setStyleSheet(f"color:{txt};font-size:13px;min-width:180px;")
            sl=QSlider(Qt.Horizontal); sl.setRange(lo,hi); sl.setValue(l.get(key,lo))
            sl.setFixedWidth(200)
            val_lbl=QLabel(f"{l.get(key,lo)}{suffix}")
            val_lbl.setStyleSheet(f"color:{acc};font-size:13px;min-width:60px;font-weight:600;")
            sl.valueChanged.connect(lambda v,vl=val_lbl,sf=suffix: vl.setText(f"{v}{sf}"))
            row.addWidget(lbl); row.addWidget(sl); row.addWidget(val_lbl); row.addStretch()
            lay.addLayout(row); self._sliders[key]=sl

        def section(label):
            sl=QLabel(label); sl.setStyleSheet(f"color:{acc};font-size:11px;font-weight:700;letter-spacing:1.5px;margin-top:4px;")
            line=QFrame(); line.setFixedHeight(1); line.setStyleSheet(f"background:{brd};margin-top:2px;margin-bottom:4px;")
            lay.addWidget(sl); lay.addWidget(line)

        section("DIMENSIONS")
        slider_row("Sidebar Width", "sidebar_w", 180, 400, "px")
        slider_row("Chat Max Width", "chat_w", 400, 1200, "px")
        slider_row("Content Padding", "padding", 8, 48, "px")
        slider_row("Message Spacing", "msg_spacing", 2, 24, "px")

        section("STYLE")
        slider_row("Border Radius", "radius", 0, 24, "px")
        slider_row("Border Width", "border_w", 0, 4, "px")

        section("SCALE")
        slider_row("Font Size", "font_size", 10, 24, "px")
        slider_row("UI Scale", "scale", 70, 150, "%")

        lay.addStretch()
        return w

    def _build_typo_tab(self,t,txt,sub,acc,card,brd):
        w=QWidget(); w.setStyleSheet(f"background:{self._s.c('bg')};")
        lay=QVBoxLayout(w); lay.setContentsMargins(28,24,28,24); lay.setSpacing(16)

        def section(label):
            sl=QLabel(label); sl.setStyleSheet(f"color:{acc};font-size:11px;font-weight:700;letter-spacing:1.5px;margin-top:4px;")
            line=QFrame(); line.setFixedHeight(1); line.setStyleSheet(f"background:{brd};margin-top:2px;margin-bottom:4px;")
            lay.addWidget(sl); lay.addWidget(line)

        # Get all system fonts
        db=QFontDatabase()
        all_fonts=sorted(db.families())

        def font_row(label, key, current):
            row=QHBoxLayout(); row.setSpacing(12)
            lbl=QLabel(label); lbl.setStyleSheet(f"color:{txt};font-size:13px;min-width:180px;")
            combo=QComboBox(); combo.addItems(all_fonts)
            if current in all_fonts: combo.setCurrentText(current)
            combo.setFixedWidth(280)
            preview=QLabel("Aa Bb Cc 123")
            preview.setStyleSheet(f"color:{sub};font-size:13px;font-family:'{current}';")
            combo.currentTextChanged.connect(lambda fnt,pr=preview: pr.setFont(QFont(fnt,13)))
            row.addWidget(lbl); row.addWidget(combo); row.addWidget(preview); row.addStretch()
            lay.addLayout(row); self._font_combos[key]=combo

        section("INTERFACE FONT")
        font_row("UI Font", "font_ui", t.get("font_ui","Segoe UI"))
        section("MONOSPACE FONT")
        font_row("Mono Font", "font_mono", t.get("font_mono","Consolas"))

        section("LOAD CUSTOM FONT FILE")
        load_row=QHBoxLayout()
        load_lbl=QLabel("Font file (.ttf / .otf):")
        load_lbl.setStyleSheet(f"color:{txt};font-size:13px;min-width:180px;")
        self._font_path=QLineEdit(); self._font_path.setPlaceholderText("Path to font file…"); self._font_path.setReadOnly(True)
        browse_btn=QPushButton("Browse…")
        browse_btn.setStyleSheet(f"QPushButton{{background:{card};color:{txt};border:1px solid {brd};border-radius:8px;padding:7px 14px;font-size:13px;}} QPushButton:hover{{border-color:{acc};color:{acc};}}")
        browse_btn.clicked.connect(self._browse_font)
        load_row.addWidget(load_lbl); load_row.addWidget(self._font_path); load_row.addWidget(browse_btn)
        lay.addLayout(load_row)

        load_info=QLabel("Loaded fonts appear automatically in the dropdowns above.")
        load_info.setStyleSheet(f"color:{sub};font-size:12px;margin-top:4px;")
        lay.addWidget(load_info)

        lay.addStretch()
        return w

    def _build_about_tab(self,txt,sub,acc,card,brd):
        w=QWidget(); w.setStyleSheet(f"background:{self._s.c('bg')};")
        lay=QVBoxLayout(w); lay.setContentsMargins(28,28,28,28); lay.setSpacing(16)
        lay.setAlignment(Qt.AlignTop)

        box=QFrame(); box.setStyleSheet(f"QFrame{{background:{card};border:1px solid {brd};border-radius:12px;}}")
        bl=QVBoxLayout(box); bl.setContentsMargins(24,20,24,20); bl.setSpacing(8)
        t1=QLabel(APP_NAME); t1.setStyleSheet(f"color:{acc};font-size:22px;font-weight:700;letter-spacing:1px;")
        t2=QLabel("AI Terminal"); t2.setStyleSheet(f"color:{sub};font-size:13px;letter-spacing:4px;")
        t3=QLabel(f"Version {APP_VER}"); t3.setStyleSheet(f"color:{sub};font-size:12px;")
        t4=QLabel("Professional multi-model AI terminal.\nSupports Anthropic · OpenAI · Google · Groq · Ollama · Custom APIs.\nAll data stored locally on your machine.")
        t4.setWordWrap(True); t4.setStyleSheet(f"color:{txt};font-size:13px;line-height:160%;margin-top:8px;")
        for lbl in [t1,t2,t3,t4]: bl.addWidget(lbl)
        lay.addWidget(box)

        info=QLabel("Keyboard Shortcuts")
        info.setStyleSheet(f"color:{acc};font-size:12px;font-weight:700;letter-spacing:1px;margin-top:8px;")
        lay.addWidget(info)
        shortcuts=[("Ctrl+N","New Conversation"),("Ctrl+B","Toggle Sidebar"),("Ctrl+,","Settings / Customize"),
                   ("Ctrl+T","Always on Top"),("Ctrl+M","Mini Widget Mode"),("Enter","Send message"),("Shift+Enter","New line")]
        box2=QFrame(); box2.setStyleSheet(f"QFrame{{background:{card};border:1px solid {brd};border-radius:12px;}}")
        bl2=QVBoxLayout(box2); bl2.setContentsMargins(20,14,20,14); bl2.setSpacing(6)
        for k,v in shortcuts:
            r=QHBoxLayout()
            kl=QLabel(k); kl.setStyleSheet(f"color:{acc};font-family:'Consolas';font-size:12px;min-width:120px;")
            vl=QLabel(v); vl.setStyleSheet(f"color:{txt};font-size:13px;")
            r.addWidget(kl); r.addWidget(vl); r.addStretch(); bl2.addLayout(r)
        lay.addWidget(box2)
        lay.addStretch()
        return w

    def _browse_font(self):
        path,_=QFileDialog.getOpenFileName(self,"Select Font File",str(Path.home()),"Font Files (*.ttf *.otf *.TTF *.OTF)")
        if path:
            family=self._s.load_user_font(path)
            if family:
                self._font_path.setText(path)
                # Refresh font combos
                db=QFontDatabase(); all_fonts=sorted(db.families())
                for combo in self._font_combos.values():
                    combo.blockSignals(True); combo.clear(); combo.addItems(all_fonts); combo.blockSignals(False)
                # Set this font in UI combo
                if family in all_fonts and "font_ui" in self._font_combos:
                    self._font_combos["font_ui"].setCurrentText(family)
            else:
                QMessageBox.warning(self,"Error","Could not load font file.")

    def _apply_preset(self, name):
        if name in PRESETS:
            self._s.apply_preset(name)
            # Update pickers
            c=self._s._d["colors"]
            for k,btn in self._pickers.items():
                btn.set_color(c.get(k,"#000000"))
            self.applied.emit()

    def _reset_defaults(self):
        if QMessageBox.question(self,"Reset","Reset all settings to defaults?",QMessageBox.Yes|QMessageBox.No)==QMessageBox.Yes:
            import copy; self._s._d=copy.deepcopy(DEFAULT_CFG); self._s.save()
            self.applied.emit(); self.accept()

    def _apply_all(self):
        for k,btn in self._pickers.items(): self._s.set_c(k,btn.value())
        for k,sl in self._sliders.items(): self._s.set_l(k,sl.value())
        for k,combo in self._font_combos.items(): self._s.set_t(k,combo.currentText())
        self._s.save(); self.applied.emit(); self.accept()

# ─────────────────────────────────────────────────────────
# MODEL DIALOG
# ─────────────────────────────────────────────────────────
class AddModelDlg(QDialog):
    def __init__(self,parent,s:Settings):
        super().__init__(parent); self._s=s
        self.setWindowTitle("Add AI Model"); self.setMinimumWidth(500); self.setModal(True)
        c=s._d["colors"]; self.setStyleSheet(f"QDialog{{background:{c['bg']};}} QLabel{{color:{c['text']};font-size:13px;}}")
        lay=QVBoxLayout(self); lay.setContentsMargins(24,20,24,20); lay.setSpacing(12)
        tl=QLabel("Add AI Model"); tl.setStyleSheet(f"color:{c['accent']};font-size:16px;font-weight:700;")
        lay.addWidget(tl)

        self._provider=QComboBox()
        for k,v in PROVIDERS.items(): self._provider.addItem(v["name"]); self._provider.setItemData(self._provider.count()-1,k,Qt.UserRole)
        self._provider.currentIndexChanged.connect(self._on_prov)
        lay.addWidget(QLabel("Provider:")); lay.addWidget(self._provider)

        self._model=QLineEdit(); self._model.setPlaceholderText("e.g. claude-opus-4-5, gpt-4o, llama3.1")
        lay.addWidget(QLabel("Model Name:")); lay.addWidget(self._model)

        self._quick=QHBoxLayout()
        self._quick_btns=[]
        lay.addLayout(self._quick)
        self._update_quick()

        self._key=QLineEdit(); self._key.setEchoMode(QLineEdit.Password); self._key.setPlaceholderText("sk-... (leave empty for Ollama)")
        lay.addWidget(QLabel("API Key:")); lay.addWidget(self._key)

        self._url=QLineEdit(); self._url.setPlaceholderText("https://api.example.com/v1/... (optional)")
        self._url_lbl=QLabel("Base URL (custom/Ollama):"); lay.addWidget(self._url_lbl); lay.addWidget(self._url)
        self._url.hide(); self._url_lbl.hide()

        self._name=QLineEdit(); self._name.setPlaceholderText("My Model (optional)")
        lay.addWidget(QLabel("Display Name:")); lay.addWidget(self._name)

        btns=QHBoxLayout(); btns.addStretch()
        cancel=QPushButton("Cancel"); cancel.setStyleSheet(f"background:transparent;color:{c['text_sub']};border:1px solid {c['border']};border-radius:8px;padding:8px 18px;"); cancel.clicked.connect(self.reject)
        add=QPushButton("  Add Model  "); add.setStyleSheet(f"background:{c['accent']};color:#fff;border:none;border-radius:8px;padding:8px 20px;font-weight:600;"); add.clicked.connect(self._do_add)
        btns.addWidget(cancel); btns.addWidget(add); lay.addLayout(btns)

    def _on_prov(self,idx):
        pk=self._provider.itemData(idx,Qt.UserRole)
        show=pk in("custom","ollama"); self._url.setVisible(show); self._url_lbl.setVisible(show)
        self._update_quick()

    def _update_quick(self):
        for b in self._quick_btns: b.deleteLater()
        self._quick_btns.clear()
        idx=self._provider.currentIndex(); pk=self._provider.itemData(idx,Qt.UserRole)
        mods=PROVIDERS.get(pk,{}).get("models",[])[:5]
        c=self._s._d["colors"]
        for m in mods:
            b=QPushButton(m)
            b.setStyleSheet(f"QPushButton{{background:{c['card2']};color:{c['accent']};border:1px solid {c['border']};border-radius:6px;padding:4px 10px;font-size:11px;}} QPushButton:hover{{border-color:{c['accent']};}}")
            b.clicked.connect(lambda _,n=m:self._model.setText(n)); self._quick.addWidget(b); self._quick_btns.append(b)
        self._quick.addStretch()

    def _do_add(self):
        mn=self._model.text().strip()
        if not mn: QMessageBox.warning(self,"Error","Enter a model name."); return
        idx=self._provider.currentIndex(); pk=self._provider.itemData(idx,Qt.UserRole)
        cfg={"provider":pk,"model_name":mn,"api_key":self._key.text().strip(),
             "base_url":self._url.text().strip(),"display_name":self._name.text().strip() or mn}
        self._s.add_model(cfg); self.accept()

# ─────────────────────────────────────────────────────────
# SETTINGS DIALOG
# ─────────────────────────────────────────────────────────
class SettingsDlg(QDialog):
    saved=pyqtSignal()
    def __init__(self,parent,s:Settings):
        super().__init__(parent); self._s=s
        c=s._d["colors"]
        self.setWindowTitle(f"{APP_NAME} — Settings"); self.setMinimumSize(640,520); self.setModal(True)
        lay=QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.setSpacing(0)

        hdr=QFrame(); hdr.setFixedHeight(60); hdr.setStyleSheet(f"background:{c['card']};border-bottom:1px solid {c['border']};")
        hl=QHBoxLayout(hdr); hl.setContentsMargins(24,0,24,0)
        tl=QLabel("⚙  Settings"); tl.setStyleSheet(f"color:{c['accent']};font-size:17px;font-weight:700;")
        hl.addWidget(tl); lay.addWidget(hdr)

        tabs=QTabWidget(); lay.addWidget(tabs)

        # Models tab
        models_w=QWidget(); models_w.setStyleSheet(f"background:{c['bg']};")
        ml=QVBoxLayout(models_w); ml.setContentsMargins(20,16,20,16); ml.setSpacing(10)
        info=QLabel("Add AI models. API keys stored locally on your machine.")
        info.setStyleSheet(f"color:{c['text_sub']};font-size:13px;")
        ml.addWidget(info)
        self._mlist=QListWidget()
        self._mlist.setStyleSheet(f"QListWidget{{background:{c['card']};border:1px solid {c['border']};border-radius:10px;padding:4px;}} QListWidget::item{{padding:10px 14px;border-radius:8px;margin:2px;color:{c['text']};}} QListWidget::item:hover{{background:{c['card2']};}} QListWidget::item:selected{{background:{c['sidebar_act']};color:{c['accent']};}}")
        self._refresh_mlist(); ml.addWidget(self._mlist)
        mbtns=QHBoxLayout()
        add=QPushButton("⊕  Add Model"); add.setStyleSheet(f"background:{c['accent']};color:#fff;border:none;border-radius:8px;padding:8px 16px;font-size:13px;font-weight:600;"); add.clicked.connect(self._add_model)
        rem=QPushButton("✕  Remove"); rem.setStyleSheet(f"background:transparent;color:#f87171;border:1px solid #b91c1c;border-radius:8px;padding:8px 16px;font-size:13px;"); rem.clicked.connect(self._del_model)
        mbtns.addWidget(add); mbtns.addWidget(rem); mbtns.addStretch(); ml.addLayout(mbtns)
        tabs.addTab(models_w,"  Models  ")

        # General tab
        gen_w=QWidget(); gen_w.setStyleSheet(f"background:{c['bg']};")
        gl=QVBoxLayout(gen_w); gl.setContentsMargins(20,16,20,16); gl.setSpacing(12)
        self._ts=QCheckBox("Show message timestamps"); self._ts.setChecked(s.w("show_ts"))
        self._as_=QCheckBox("Auto-scroll to latest message"); self._as_.setChecked(s.w("auto_scroll"))
        self._st=QCheckBox("Enable streaming text effect"); self._st.setChecked(s.w("stream"))
        for cb in [self._ts,self._as_,self._st]: gl.addWidget(cb)
        gl.addStretch()
        tabs.addTab(gen_w,"  General  ")

        # Footer
        ftr=QFrame(); ftr.setFixedHeight(58); ftr.setStyleSheet(f"background:{c['card']};border-top:1px solid {c['border']};")
        fl=QHBoxLayout(ftr); fl.setContentsMargins(24,0,24,0); fl.addStretch()
        cancel=QPushButton("Cancel"); cancel.setStyleSheet(f"background:transparent;color:{c['text_sub']};border:1px solid {c['border']};border-radius:8px;padding:8px 18px;"); cancel.clicked.connect(self.reject)
        save=QPushButton("  Save  "); save.setStyleSheet(f"background:{c['accent']};color:#fff;border:none;border-radius:8px;padding:8px 22px;font-weight:600;"); save.clicked.connect(self._save)
        fl.addWidget(cancel); fl.addWidget(save); lay.addWidget(ftr)

    def _refresh_mlist(self):
        self._mlist.clear()
        for m in self._s.get_models():
            pname=PROVIDERS.get(m.get("provider",""),{}).get("name","Custom")
            item=QListWidgetItem(f"  {m.get('display_name',m.get('model_name','?'))}  ·  {pname}")
            item.setData(Qt.UserRole,m["id"]); self._mlist.addItem(item)

    def _add_model(self):
        dlg=AddModelDlg(self,self._s)
        if dlg.exec_()==QDialog.Accepted: self._refresh_mlist()

    def _del_model(self):
        items=self._mlist.selectedItems()
        if items: self._s.del_model(items[0].data(Qt.UserRole)); self._refresh_mlist()

    def _save(self):
        self._s.set_w("show_ts",self._ts.isChecked())
        self._s.set_w("auto_scroll",self._as_.isChecked())
        self._s.set_w("stream",self._st.isChecked())
        self.saved.emit(); self.accept()

# ─────────────────────────────────────────────────────────
# MESSAGE WIDGET
# ─────────────────────────────────────────────────────────
class MsgWidget(QFrame):
    copy_clicked=pyqtSignal(str)
    def __init__(self,role,content,ts,s:Settings):
        super().__init__(); self._role=role; self._content=content; self._s=s
        self._build(ts)
    def _build(self,ts):
        s=self._s; c=s._d["colors"]; l=s._d["layout"]; t=s._d["typo"]
        is_user=self._role=="user"
        fs=l["font_size"]; r=l["radius"]; ui=t["font_ui"]; mono=t["font_mono"]
        bg=c["user_bg"] if is_user else c["ai_bg"]
        bd=c["user_bd"] if is_user else c["ai_bd"]
        mw=l.get("chat_w",720); pad=l.get("padding",18); sp=l.get("msg_spacing",8)

        out=QVBoxLayout(self); out.setContentsMargins(pad,sp//2,pad,sp//2); out.setSpacing(0)
        card=QFrame()
        card.setStyleSheet(f"""QFrame{{background:{bg};border:1px solid {bd};border-radius:{r}px;
            border-top-{"right" if is_user else "left"}-radius:{max(r-6,4)}px;}}""")
        cl=QVBoxLayout(card); cl.setContentsMargins(18,14,18,14); cl.setSpacing(8)

        # Header
        hrow=QHBoxLayout(); hrow.setSpacing(10)
        dot=QLabel("●"); dot.setStyleSheet(f"color:{bd};font-size:8px;")
        name=QLabel("You" if is_user else APP_NAME+" AI")
        name.setStyleSheet(f"color:{bd};font-size:{fs-2}px;font-weight:700;letter-spacing:0.5px;font-family:'{ui}';")
        hrow.addWidget(dot); hrow.addWidget(name); hrow.addStretch()
        if ts and s.w("show_ts"):
            try: ts_str=datetime.datetime.fromisoformat(ts).strftime("%H:%M")
            except: ts_str=""
            if ts_str:
                tsl=QLabel(ts_str); tsl.setStyleSheet(f"color:{c['text_sub']};font-size:{fs-3}px;")
                hrow.addWidget(tsl)
        cp=QPushButton("⎘"); cp.setFixedSize(26,26); cp.setToolTip("Copy"); cp.setCursor(QCursor(Qt.PointingHandCursor))
        cp.setStyleSheet(f"QPushButton{{background:transparent;border:none;color:{c['text_sub']};font-size:14px;}} QPushButton:hover{{color:{c['accent']};}}")
        cp.clicked.connect(lambda:self.copy_clicked.emit(self._content)); hrow.addWidget(cp)
        cl.addLayout(hrow)

        div=QFrame(); div.setFixedHeight(1); div.setStyleSheet(f"background:{bd};margin:0;")
        cl.addWidget(div)

        # Content
        self._content_w=self._render(self._content,c,l,t)
        cl.addWidget(self._content_w)

        row=QHBoxLayout(); row.setContentsMargins(0,0,0,0)
        card.setMaximumWidth(mw)
        if is_user: row.addStretch(); row.addWidget(card)
        else: row.addWidget(card); row.addStretch()
        out.addLayout(row)

    def _render(self,content,c,l,t):
        container=QWidget(); container.setStyleSheet("background:transparent;")
        lay=QVBoxLayout(container); lay.setContentsMargins(0,0,0,0); lay.setSpacing(8)
        fs=l["font_size"]; ui=t["font_ui"]; mono=t["font_mono"]

        segments=re.split(r"(```[\w]*\n[\s\S]*?```)",content)
        for seg in segments:
            if seg.startswith("```"):
                lang_m=re.match(r"```(\w*)\n?",seg); lang=lang_m.group(1) if lang_m else ""
                code=re.sub(r"```\w*\n?","",seg).rstrip("`\n").strip()
                # Code block
                cf=QFrame(); cf.setStyleSheet(f"QFrame{{background:{c['code_bg']};border:1px solid {c['code_bd']};border-radius:{l['radius']}px;}}")
                cv=QVBoxLayout(cf); cv.setContentsMargins(0,0,0,0); cv.setSpacing(0)
                ch=QFrame(); ch.setFixedHeight(34); ch.setStyleSheet(f"background:{c['card2']};border-bottom:1px solid {c['code_bd']};border-radius:{l['radius']}px {l['radius']}px 0 0;")
                chl=QHBoxLayout(ch); chl.setContentsMargins(14,0,10,0)
                ll=QLabel(lang.upper() or "CODE"); ll.setStyleSheet(f"color:{c['accent']};font-size:11px;font-weight:700;letter-spacing:1px;font-family:'{mono}';")
                cb=QPushButton("copy"); cb.setFixedHeight(22); cb.setStyleSheet(f"QPushButton{{background:{c['card']};color:{c['text_sub']};border:1px solid {c['border']};border-radius:4px;padding:0 8px;font-size:11px;}} QPushButton:hover{{color:{c['accent']};border-color:{c['accent']};}}")
                cb.clicked.connect(lambda _,code=code:QApplication.clipboard().setText(code))
                chl.addWidget(ll); chl.addStretch(); chl.addWidget(cb)
                cv.addWidget(ch)
                te=QPlainTextEdit(code); te.setReadOnly(True); te.setFrameShape(QFrame.NoFrame)
                te.setStyleSheet(f"QPlainTextEdit{{background:transparent;color:{c['text']};font-family:'{mono}';font-size:{fs-1}px;border:none;padding:12px 16px;selection-background-color:{c['accent']};selection-color:#fff;}}")
                lines=code.count("\n")+1; te.setFixedHeight(min(lines*(fs+6)+24,400))
                cv.addWidget(te); lay.addWidget(cf)
            elif seg.strip():
                txt=seg.strip()
                txt=re.sub(r"\*\*(.*?)\*\*",r"<b>\1</b>",txt)
                txt=re.sub(r"\*(.*?)\*",r"<i>\1</i>",txt)
                txt=re.sub(r"`([^`]+)`",f'<code style="background:{c["code_bg"]};color:{c["accent"]};padding:2px 6px;border-radius:4px;font-family:{t["font_mono"]};font-size:{l["font_size"]-1}px;">\1</code>',txt)
                txt=txt.replace("\n","<br>")
                lbl=QLabel(txt); lbl.setWordWrap(True); lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
                lbl.setStyleSheet(f"color:{c['text']};font-size:{fs}px;font-family:'{ui}';line-height:{t['line_height']};background:transparent;border:none;padding:0;")
                lay.addWidget(lbl)
        return container

    def update_content(self,content):
        self._content=content
        old=self._content_w; pl=old.parentWidget().layout() if old.parentWidget() else None
        if pl:
            idx=pl.indexOf(old); pl.removeWidget(old); old.deleteLater()
            nw=self._render(content,self._s._d["colors"],self._s._d["layout"],self._s._d["typo"])
            self._content_w=nw; pl.insertWidget(idx,nw)

# ─────────────────────────────────────────────────────────
# CHAT AREA
# ─────────────────────────────────────────────────────────
class ChatArea(QScrollArea):
    def __init__(self,s:Settings):
        super().__init__(); self._s=s; self._msgs=[]; self._typing=None; self._sw=None; self._sb=""
        self.setWidgetResizable(True); self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        c=s._d["colors"]; self.setStyleSheet(f"QScrollArea{{background:{c['bg']};border:none;}}")
        self._cont=QWidget(); self._cont.setStyleSheet(f"background:{c['bg']};")
        self._lay=QVBoxLayout(self._cont); self._lay.setContentsMargins(0,8,0,16); self._lay.setSpacing(0)
        self._lay.addStretch(); self.setWidget(self._cont)

    def add_msg(self,role,content,ts=""):
        if not ts: ts=datetime.datetime.now().isoformat()
        w=MsgWidget(role,content,ts,self._s)
        w.copy_clicked.connect(QApplication.clipboard().setText)
        self._msgs.append(w); self._lay.addWidget(w)
        QTimer.singleShot(40,self._scroll_bottom); return w

    def start_stream(self):
        self.remove_typing()
        w=self.add_msg("assistant",""); self._sw=w; self._sb=""; return w

    def stream_chunk(self,text):
        if self._sw: self._sb+=text; self._sw.update_content(self._sb); QTimer.singleShot(20,self._scroll_bottom)

    def end_stream(self): self._sw=None; self._sb=""

    def show_typing(self):
        if self._typing: return
        c=self._s._d["colors"]; l=self._s._d["layout"]; t=self._s._d["typo"]
        f=QFrame()
        f.setStyleSheet(f"QFrame{{background:{c['ai_bg']};border:1px solid {c['ai_bd']};border-radius:{l['radius']}px;max-width:{l.get('chat_w',720)}px;}}")
        fl=QHBoxLayout(f); fl.setContentsMargins(18,12,18,12)
        lbl=QLabel(f"{APP_NAME} AI  is typing")
        lbl.setStyleSheet(f"color:{c['text_sub']};font-size:{l['font_size']-1}px;font-family:'{t['font_ui']}';")
        self._dots=QLabel("●"); self._dots.setStyleSheet(f"color:{c['accent']};font-size:9px;")
        fl.addWidget(lbl); fl.addWidget(self._dots); fl.addStretch()
        self._dot_t=QTimer(); self._dot_f=0
        def anim():
            self._dot_f=(self._dot_f+1)%4
            self._dots.setText("●"*self._dot_f or "○")
        self._dot_t.timeout.connect(anim); self._dot_t.start(400)
        row=QHBoxLayout(); row.setContentsMargins(l.get('padding',18),4,l.get('padding',18),4)
        row.addWidget(f); row.addStretch()
        self._typing=f; self._typing_row=row; self._lay.addLayout(row); self._scroll_bottom()

    def remove_typing(self):
        if self._typing:
            if hasattr(self,'_dot_t'): self._dot_t.stop()
            self._typing.hide(); self._typing.deleteLater(); self._typing=None

    def clear(self):
        for w in self._msgs: w.deleteLater()
        self._msgs.clear(); self.remove_typing()

    def _scroll_bottom(self):
        if self._s.w("auto_scroll"): self.verticalScrollBar().setValue(self.verticalScrollBar().maximum())

    def show_welcome(self,model_name=""):
        c=self._s._d["colors"]; l=self._s._d["layout"]; t=self._s._d["typo"]
        wc=QWidget(); wl=QVBoxLayout(wc); wl.setAlignment(Qt.AlignCenter); wl.setSpacing(12)
        a=QLabel(APP_NAME)
        a.setAlignment(Qt.AlignCenter)
        a.setStyleSheet(f"color:{c['accent']};font-size:28px;font-weight:700;font-family:'{t['font_ui']}';letter-spacing:2px;")
        b=QLabel("AI Terminal")
        b.setAlignment(Qt.AlignCenter)
        b.setStyleSheet(f"color:{c['text_sub']};font-size:12px;letter-spacing:5px;")
        mo=QLabel(f"▸  {model_name}" if model_name else "Add a model in Settings ⚙ to begin")
        mo.setAlignment(Qt.AlignCenter)
        mo.setStyleSheet(f"color:{c['text_sub']};font-size:13px;margin-top:12px;")
        hint=QLabel("Type a message below  ↓")
        hint.setAlignment(Qt.AlignCenter)
        hint.setStyleSheet(f"color:{c['text_sub']};font-size:12px;opacity:0.6;margin-top:20px;")
        for w in [a,b,mo,hint]: wl.addWidget(w)
        wc.setMaximumHeight(320); self._lay.insertWidget(0,wc)

# ─────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────
class Sidebar(QFrame):
    selected=pyqtSignal(str); new_chat=pyqtSignal()
    deleted=pyqtSignal(str); renamed=pyqtSignal(str,str)
    def __init__(self,s:Settings,store:Store):
        super().__init__(); self._s=s; self._store=store; self._active=None
        self._build()

    def _build(self):
        s=self._s; c=s._d["colors"]; l=s._d["layout"]; t=s._d["typo"]
        w=l.get("sidebar_w",280); r=l.get("radius",10)
        self.setFixedWidth(w)
        self.setStyleSheet(f"QFrame{{background:{c['sidebar']};border-right:1px solid {c['border']};border-radius:0;}}")
        lay=QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.setSpacing(0)

        # Logo
        logo=QFrame(); logo.setFixedHeight(68)
        logo.setStyleSheet(f"background:{c['card']};border-bottom:1px solid {c['border']};")
        ll=QVBoxLayout(logo); ll.setContentsMargins(18,12,18,12); ll.setSpacing(2)
        n=QLabel(APP_NAME); n.setStyleSheet(f"color:{c['accent']};font-size:15px;font-weight:700;font-family:'{t['font_ui']}';letter-spacing:0.5px;")
        sub=QLabel("AI TERMINAL"); sub.setStyleSheet(f"color:{c['text_sub']};font-size:9px;letter-spacing:3px;font-family:'{t['font_ui']}';")
        ll.addWidget(n); ll.addWidget(sub); lay.addWidget(logo)

        # New chat
        bf=QFrame(); bf.setStyleSheet(f"background:{c['sidebar']};border-bottom:1px solid {c['border']};")
        bl=QHBoxLayout(bf); bl.setContentsMargins(12,10,12,10)
        nb=QPushButton("+ New Chat"); nb.setObjectName("primary")
        nb.setStyleSheet(f"QPushButton{{background:{c['accent']};color:#fff;border:none;border-radius:{r}px;padding:9px 16px;font-size:13px;font-weight:600;font-family:'{t['font_ui']}';}} QPushButton:hover{{background:{c['accent_h']};}}")
        nb.setCursor(QCursor(Qt.PointingHandCursor)); nb.clicked.connect(self.new_chat); bl.addWidget(nb)
        lay.addWidget(bf)

        lbl=QLabel("  CHATS")
        lbl.setStyleSheet(f"color:{c['text_sub']};font-size:10px;letter-spacing:2px;font-weight:700;padding:10px 16px 4px;")
        lay.addWidget(lbl)

        self._list=QListWidget()
        self._list.setStyleSheet(f"""QListWidget{{background:transparent;border:none;outline:none;padding:4px;}}
            QListWidget::item{{padding:10px 14px;border-radius:{r}px;margin:1px 6px;color:{c['text_sub']};font-size:13px;font-family:"{t['font_ui']}";}}
            QListWidget::item:hover{{background:{c['sidebar_h']};color:{c['text']};}}
            QListWidget::item:selected{{background:{c['sidebar_act']};color:{c['accent']};font-weight:600;}}""")
        self._list.itemClicked.connect(lambda i:self.selected.emit(i.data(Qt.UserRole)) if i.data(Qt.UserRole)!=self._active else None)
        self._list.setContextMenuPolicy(Qt.CustomContextMenu)
        self._list.customContextMenuRequested.connect(self._ctx_menu)
        lay.addWidget(self._list)

        ver=QLabel(f"v{APP_VER}  ·  {APP_NAME}"); ver.setAlignment(Qt.AlignCenter)
        ver.setStyleSheet(f"color:{c['text_sub']};font-size:10px;padding:10px;letter-spacing:0.5px;")
        lay.addWidget(ver)

    def load(self,active=None):
        self._list.clear(); self._active=active
        for cv in self._store.all():
            item=QListWidgetItem(f"  {cv['name']}")
            item.setData(Qt.UserRole,cv["id"]); self._list.addItem(item)
            if cv["id"]==active: item.setSelected(True)

    def set_active(self,cid):
        self._active=cid
        for i in range(self._list.count()):
            item=self._list.item(i); item.setSelected(item.data(Qt.UserRole)==cid)

    def _ctx_menu(self,pos):
        item=self._list.itemAt(pos)
        if not item: return
        cid=item.data(Qt.UserRole)
        menu=QMenu(self)
        ra=menu.addAction("✎  Rename"); da=menu.addAction("✕  Delete")
        action=menu.exec_(self._list.viewport().mapToGlobal(pos))
        if action==ra:
            from PyQt5.QtWidgets import QInputDialog
            name,ok=QInputDialog.getText(self,"Rename","New name:",text=item.text().strip())
            if ok and name.strip(): self.renamed.emit(cid,name.strip())
        elif action==da:
            if QMessageBox.question(self,"Delete","Delete this conversation?",QMessageBox.Yes|QMessageBox.No)==QMessageBox.Yes:
                self.deleted.emit(cid)

# ─────────────────────────────────────────────────────────
# MINI WIDGET (compact always-on-top bar)
# ─────────────────────────────────────────────────────────
class MiniWidget(QFrame):
    expand_requested=pyqtSignal()
    send_requested=pyqtSignal(str)
    def __init__(self,s:Settings):
        super().__init__(None,Qt.FramelessWindowHint|Qt.WindowStaysOnTopHint|Qt.Tool)
        self._s=s; self._drag_pos=None
        c=s._d["colors"]; l=s._d["layout"]; t=s._d["typo"]; r=l.get("radius",10)
        self.setFixedHeight(56); self.setMinimumWidth(480)
        self.setStyleSheet(f"QFrame{{background:{c['card']};border:1px solid {c['border']};border-radius:{r}px;}}")
        lay=QHBoxLayout(self); lay.setContentsMargins(10,8,10,8); lay.setSpacing(8)

        logo=QLabel(APP_NAME); logo.setStyleSheet(f"color:{c['accent']};font-size:13px;font-weight:700;font-family:'{t['font_ui']}';")
        lay.addWidget(logo)

        self._inp=QLineEdit(); self._inp.setPlaceholderText("Ask AI…")
        self._inp.setStyleSheet(f"QLineEdit{{background:{c['input_bg']};color:{c['text']};border:1px solid {c['input_bd']};border-radius:{r-2}px;padding:6px 12px;font-size:13px;font-family:'{t['font_ui']}';}} QLineEdit:focus{{border-color:{c['accent']};}}")
        self._inp.returnPressed.connect(self._send)
        lay.addWidget(self._inp)

        sb=QPushButton("⏎"); sb.setFixedSize(36,36)
        sb.setStyleSheet(f"QPushButton{{background:{c['accent']};color:#fff;border:none;border-radius:{r-2}px;font-size:14px;}} QPushButton:hover{{background:{c['accent_h']};}}")
        sb.setCursor(QCursor(Qt.PointingHandCursor)); sb.clicked.connect(self._send)
        lay.addWidget(sb)

        exp=QPushButton("⤢"); exp.setFixedSize(32,32); exp.setToolTip("Expand")
        exp.setStyleSheet(f"QPushButton{{background:transparent;border:1px solid {c['border']};border-radius:{r-2}px;color:{c['text_sub']};font-size:13px;}} QPushButton:hover{{color:{c['accent']};border-color:{c['accent']};}}")
        exp.clicked.connect(self.expand_requested); lay.addWidget(exp)

        cls=QPushButton("✕"); cls.setFixedSize(28,28)
        cls.setStyleSheet(f"QPushButton{{background:transparent;border:none;color:{c['text_sub']};font-size:12px;}} QPushButton:hover{{color:#f87171;}}")
        cls.clicked.connect(self.hide); lay.addWidget(cls)

        # Position at top center
        screen=QApplication.primaryScreen().geometry()
        self.move(screen.center().x()-240, 6)

    def _send(self):
        txt=self._inp.text().strip()
        if txt: self._inp.clear(); self.send_requested.emit(txt)

    def mousePressEvent(self,e):
        if e.button()==Qt.LeftButton: self._drag_pos=e.globalPos()-self.frameGeometry().topLeft(); e.accept()
    def mouseMoveEvent(self,e):
        if e.buttons()==Qt.LeftButton and self._drag_pos:
            self.move(e.globalPos()-self._drag_pos); e.accept()

# ─────────────────────────────────────────────────────────
# TOP BAR
# ─────────────────────────────────────────────────────────
class TopBar(QFrame):
    settings_clicked=pyqtSignal(); customize_clicked=pyqtSignal()
    folder_clicked=pyqtSignal(); toggle_sidebar=pyqtSignal()
    model_changed=pyqtSignal(str); pin_clicked=pyqtSignal(bool)
    mini_clicked=pyqtSignal()
    def __init__(self,s:Settings):
        super().__init__(); self._s=s; self._pinned=False; self._build()

    def _build(self):
        s=self._s; c=s._d["colors"]; l=s._d["layout"]; t=s._d["typo"]
        self.setFixedHeight(56)
        self.setStyleSheet(f"QFrame{{background:{c['card']};border-bottom:1px solid {c['border']};border-radius:0;}}")
        lay=QHBoxLayout(self); lay.setContentsMargins(14,0,14,0); lay.setSpacing(10)

        def iBtn(icon,tip,fn,size=34):
            b=QPushButton(icon); b.setFixedSize(size,size); b.setToolTip(tip)
            b.setStyleSheet(f"QPushButton{{background:transparent;border:none;color:{c['text_sub']};font-size:16px;border-radius:{l.get('radius',10)-2}px;}} QPushButton:hover{{color:{c['accent']};background:{c['sidebar_h']};}}")
            b.setCursor(QCursor(Qt.PointingHandCursor)); b.clicked.connect(fn); return b

        lay.addWidget(iBtn("☰","Toggle Sidebar (Ctrl+B)",self.toggle_sidebar))

        self._title=QLabel("New Conversation")
        self._title.setStyleSheet(f"color:{c['text']};font-size:14px;font-weight:600;font-family:'{t['font_ui']}';")
        lay.addWidget(self._title); lay.addStretch()

        self._folder_btn=QPushButton("📁  Folder")
        self._folder_btn.setStyleSheet(f"QPushButton{{background:transparent;color:{c['text_sub']};border:1px solid {c['border']};border-radius:{l.get('radius',10)}px;padding:6px 12px;font-size:12px;font-family:'{t['font_ui']}';}} QPushButton:hover{{color:{c['accent']};border-color:{c['accent']};}}")
        self._folder_btn.setCursor(QCursor(Qt.PointingHandCursor)); self._folder_btn.clicked.connect(self.folder_clicked)
        lay.addWidget(self._folder_btn)

        self._model_cb=QComboBox(); self._model_cb.setFixedWidth(220); self._model_cb.setCursor(QCursor(Qt.PointingHandCursor))
        self._refresh_models(); self._model_cb.currentIndexChanged.connect(self._on_model)
        lay.addWidget(self._model_cb)

        self._pin_btn=iBtn("📌","Always on Top (Ctrl+T)",self._toggle_pin)
        lay.addWidget(self._pin_btn)
        lay.addWidget(iBtn("⬛","Mini Widget (Ctrl+M)",self.mini_clicked))
        lay.addWidget(iBtn("🎨","Customize Interface (Ctrl+,)",self.customize_clicked))
        lay.addWidget(iBtn("⚙","Settings",self.settings_clicked))

    def _refresh_models(self):
        self._model_cb.blockSignals(True); self._model_cb.clear()
        models=self._s.get_models()
        if not models:
            self._model_cb.addItem("No models — add in ⚙"); self._model_cb.setEnabled(False)
        else:
            self._model_cb.setEnabled(True)
            aid=self._s.w("active_model")
            for i,m in enumerate(models):
                self._model_cb.addItem(m.get("display_name",m.get("model_name","?")))
                self._model_cb.setItemData(i,m["id"],Qt.UserRole)
                if m["id"]==aid: self._model_cb.setCurrentIndex(i)
        self._model_cb.blockSignals(False)

    def _on_model(self,idx):
        mid=self._model_cb.itemData(idx,Qt.UserRole)
        if mid: self._s.set_w("active_model",mid); self.model_changed.emit(mid)

    def _toggle_pin(self):
        self._pinned=not self._pinned
        c=self._s._d["colors"]
        self._pin_btn.setStyleSheet(f"QPushButton{{background:{''+c['sidebar_act'] if self._pinned else 'transparent'};border:none;color:{c['accent'] if self._pinned else c['text_sub']};font-size:16px;border-radius:{self._s.l('radius')-2}px;}} QPushButton:hover{{color:{c['accent']};background:{c['sidebar_h']};}}")
        self.pin_clicked.emit(self._pinned)

    def set_title(self,t): self._title.setText(t)
    def set_folder(self,f):
        self._folder_btn.setText(f"📁  {Path(f).name}" if f else "📁  Folder")
    def refresh_models(self): self._refresh_models()

# ─────────────────────────────────────────────────────────
# INPUT AREA
# ─────────────────────────────────────────────────────────
class InputArea(QFrame):
    send=pyqtSignal(str)
    def __init__(self,s:Settings):
        super().__init__(); self._s=s; self._build()
    def _build(self):
        s=self._s; c=s._d["colors"]; l=s._d["layout"]; t=s._d["typo"]
        r=l.get("radius",10); pad=l.get("padding",18)
        self.setStyleSheet(f"QFrame{{background:{c['card']};border-top:1px solid {c['border']};border-radius:0;}}")
        lay=QVBoxLayout(self); lay.setContentsMargins(pad,12,pad,14); lay.setSpacing(8)
        row=QHBoxLayout(); row.setSpacing(10)
        self._inp=QTextEdit()
        self._inp.setPlaceholderText(f"Message {APP_NAME} AI…  (Enter to send · Shift+Enter for new line)")
        self._inp.setMaximumHeight(130); self._inp.setMinimumHeight(52)
        self._inp.setStyleSheet(f"QTextEdit{{background:{c['input_bg']};color:{c['text']};border:1px solid {c['input_bd']};border-radius:{r}px;padding:12px 16px;font-size:{l['font_size']}px;font-family:'{t['font_ui']}';selection-background-color:{c['accent']};selection-color:#fff;}} QTextEdit:focus{{border-color:{c['accent']};}}")
        self._inp.installEventFilter(self)
        row.addWidget(self._inp)
        self._sb=QPushButton("⏎  Send"); self._sb.setFixedSize(96,52)
        self._sb.setStyleSheet(f"QPushButton{{background:{c['accent']};color:#fff;border:none;border-radius:{r}px;font-size:13px;font-weight:600;font-family:'{t['font_ui']}';}} QPushButton:hover{{background:{c['accent_h']};}} QPushButton:disabled{{background:{c['text_sub']};color:{c['card']};}} ")
        self._sb.setCursor(QCursor(Qt.PointingHandCursor)); self._sb.clicked.connect(self._do_send); row.addWidget(self._sb)
        lay.addLayout(row)
        self._status=QLabel(f"  {APP_NAME} AI  ·  Ready  ·  Ctrl+N new chat  ·  Ctrl+, customize")
        self._status.setStyleSheet(f"color:{c['text_sub']};font-size:11px;letter-spacing:0.3px;")
        lay.addWidget(self._status)

    def eventFilter(self,obj,e):
        if obj is self._inp and e.type()==e.KeyPress:
            if e.key()==Qt.Key_Return and not(e.modifiers()&Qt.ShiftModifier):
                self._do_send(); return True
        return super().eventFilter(obj,e)

    def _do_send(self):
        txt=self._inp.toPlainText().strip()
        if txt: self._inp.clear(); self.send.emit(txt)

    def set_enabled(self,en):
        self._inp.setEnabled(en); self._sb.setEnabled(en)
        c=self._s._d["colors"]
        self._status.setText(f"  ◌  Generating…" if not en else f"  {APP_NAME} AI  ·  Ready  ·  Ctrl+N new chat  ·  Ctrl+, customize")

    def focus(self): self._inp.setFocus()

# ─────────────────────────────────────────────────────────
# MAIN WINDOW
# ─────────────────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._s=Settings(); self._store=Store()
        self._conv=None; self._folder=""; self._worker=None
        self._stream_buf=""; self._stream_w=None
        self.setWindowTitle(f"{APP_NAME} — AI Terminal")
        self.setMinimumSize(960,640)
        self._apply_css()
        self._build()
        self._mini=MiniWidget(self._s)
        self._mini.expand_requested.connect(self._expand_from_mini)
        self._mini.send_requested.connect(self._send_msg)
        self._init_data()
        self._shortcuts()

    def _apply_css(self):
        QApplication.instance().setStyleSheet(make_css(self._s))
        if hasattr(Qt,'AA_EnableHighDpiScaling'):
            QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)

    def _build(self):
        c=self._s._d["colors"]
        cw=QWidget(); cw.setStyleSheet(f"background:{c['bg']};"); self.setCentralWidget(cw)
        ml=QVBoxLayout(cw); ml.setContentsMargins(0,0,0,0); ml.setSpacing(0)

        self._topbar=TopBar(self._s)
        self._topbar.settings_clicked.connect(self._open_settings)
        self._topbar.customize_clicked.connect(self._open_customize)
        self._topbar.folder_clicked.connect(self._pick_folder)
        self._topbar.toggle_sidebar.connect(self._toggle_sidebar)
        self._topbar.model_changed.connect(lambda _:None)
        self._topbar.pin_clicked.connect(self._toggle_pin)
        self._topbar.mini_clicked.connect(self._go_mini)
        ml.addWidget(self._topbar)

        body=QHBoxLayout(); body.setContentsMargins(0,0,0,0); body.setSpacing(0)
        self._sidebar=Sidebar(self._s,self._store)
        self._sidebar.new_chat.connect(self._new_conv)
        self._sidebar.selected.connect(self._load_conv)
        self._sidebar.deleted.connect(self._del_conv)
        self._sidebar.renamed.connect(self._ren_conv)
        body.addWidget(self._sidebar)

        cc=QVBoxLayout(); cc.setContentsMargins(0,0,0,0); cc.setSpacing(0)
        self._chat=ChatArea(self._s)
        cc.addWidget(self._chat)
        self._input=InputArea(self._s)
        self._input.send.connect(self._send_msg)
        cc.addWidget(self._input)
        body.addLayout(cc)
        ml.addLayout(body)

    def _init_data(self):
        convs=self._store.all()
        if convs: self._load_conv(convs[0]["id"]); self._sidebar.load(convs[0]["id"])
        else: self._sidebar.load(); self._chat.show_welcome(self._get_model_name())

    def _get_model_name(self):
        m=self._s.active_model(); return m.get("display_name","") if m else ""

    def _load_conv(self,cid):
        cv=self._store.get(cid)
        if not cv: return
        self._conv=cv; self._chat.clear()
        for msg in cv.get("messages",[]): self._chat.add_msg(msg["role"],msg["content"],msg.get("ts",""))
        if not cv.get("messages"): self._chat.show_welcome(self._get_model_name())
        self._topbar.set_title(cv.get("name","Chat"))
        self._folder=cv.get("folder",""); self._topbar.set_folder(self._folder)
        self._sidebar.set_active(cid); self._input.focus()

    def _new_conv(self):
        m=self._s.active_model()
        cv=self._store.new(m,self._folder); self._conv=cv
        self._chat.clear(); self._chat.show_welcome(self._get_model_name())
        self._topbar.set_title(cv.get("name","New Chat"))
        self._sidebar.load(cv["id"]); self._input.focus()

    def _del_conv(self,cid):
        self._store.delete(cid)
        if self._conv and self._conv.get("id")==cid: self._conv=None; self._chat.clear()
        convs=self._store.all()
        if convs: self._load_conv(convs[0]["id"]); self._sidebar.load(convs[0]["id"])
        else: self._sidebar.load()

    def _ren_conv(self,cid,name):
        self._store.rename(cid,name)
        if self._conv and self._conv.get("id")==cid:
            self._conv["name"]=name; self._topbar.set_title(name)
        self._sidebar.load(self._conv["id"] if self._conv else None)

    def _pick_folder(self):
        f=QFileDialog.getExistingDirectory(self,"Select Project Folder",self._folder or str(Path.home()))
        if f:
            self._folder=f; self._topbar.set_folder(f)
            if self._conv: self._conv["folder"]=f; self._store.save(self._conv)

    def _toggle_sidebar(self):
        self._sidebar.setVisible(not self._sidebar.isVisible())

    def _toggle_pin(self,on):
        flags=self.windowFlags()
        if on: self.setWindowFlags(flags|Qt.WindowStaysOnTopHint)
        else: self.setWindowFlags(flags&~Qt.WindowStaysOnTopHint)
        self.show()

    def _go_mini(self):
        self.hide(); self._mini.show(); self._mini.activateWindow()

    def _expand_from_mini(self):
        self._mini.hide(); self.show(); self.activateWindow()

    def _open_settings(self):
        dlg=SettingsDlg(self,self._s)
        dlg.saved.connect(self._reload_ui); dlg.exec_()

    def _open_customize(self):
        dlg=CustomizeDialog(self,self._s)
        dlg.applied.connect(self._reload_ui); dlg.exec_()

    def _reload_ui(self):
        self._apply_css()
        # Rebuild all UI with new settings
        cid=self._conv["id"] if self._conv else None
        old_cw=self.centralWidget()
        self._build()
        old_cw.deleteLater()
        self._mini=MiniWidget(self._s)
        self._mini.expand_requested.connect(self._expand_from_mini)
        self._mini.send_requested.connect(self._send_msg)
        convs=self._store.all()
        if cid: self._load_conv(cid); self._sidebar.load(cid)
        elif convs: self._load_conv(convs[0]["id"]); self._sidebar.load(convs[0]["id"])
        else: self._sidebar.load(); self._chat.show_welcome(self._get_model_name())
        self._topbar.refresh_models()

    def _build_sys(self):
        parts=[f"You are {APP_NAME} AI, a helpful professional assistant. Use markdown for code. Maintain conversation context."]
        if self._folder:
            try:
                tree=self._folder_tree(self._folder)
                parts.append(f"\nProject folder: {self._folder}\n\nFile structure:\n{tree}")
            except: pass
        return "\n".join(parts)

    def _folder_tree(self,path,depth=3,limit=60):
        lines=[]; root=Path(path); count=[0]
        skip={'.git','node_modules','__pycache__','.venv','venv','dist','build','.idea','.vscode'}
        def walk(p,pfx,d):
            if d>depth or count[0]>=limit: return
            try:
                items=sorted(p.iterdir(),key=lambda x:(x.is_file(),x.name.lower()))
                for i,item in enumerate(items):
                    if count[0]>=limit: lines.append(f"{pfx}  …"); return
                    if item.name.startswith('.')and item.name not in{'.env','.gitignore'}: continue
                    if item.is_dir()and item.name in skip: continue
                    last=i==len(items)-1; conn="└── "if last else "├── "
                    lines.append(f"{pfx}{conn}{item.name}"); count[0]+=1
                    if item.is_dir(): walk(item,pfx+("    "if last else "│   "),d+1)
            except: pass
        lines.append(f"📁 {root.name}/"); walk(root,"",1); return "\n".join(lines)

    def _send_msg(self,text):
        m=self._s.active_model()
        if not m: QMessageBox.warning(self,"No Model","Please add a model in Settings ⚙."); return
        if not self._conv:
            self._conv=self._store.new(m,self._folder)
            self._sidebar.load(self._conv["id"])
        self._store.add_msg(self._conv,"user",text)
        self._chat.add_msg("user",text)
        if len(self._conv["messages"])==1:
            name=text[:42]+("…"if len(text)>42 else "")
            self._conv["name"]=name; self._store.save(self._conv)
            self._topbar.set_title(name); self._sidebar.load(self._conv["id"])
        self._input.set_enabled(False); self._chat.show_typing()
        api_msgs=[{"role":mg["role"],"content":mg["content"]} for mg in self._conv["messages"]]
        self._worker=APIWorker(m,api_msgs,self._build_sys())
        self._worker.chunk.connect(self._on_chunk)
        self._worker.done.connect(self._on_done)
        self._worker.err.connect(self._on_err)
        self._worker.start()

    def _on_chunk(self,text):
        if self._stream_w is None:
            self._chat.remove_typing(); self._stream_w=self._chat.start_stream()
        self._chat.stream_chunk(text); self._stream_buf+=text

    def _on_done(self,full):
        self._chat.end_stream(); final=full or self._stream_buf
        if not self._stream_buf and final:
            self._chat.remove_typing(); self._chat.add_msg("assistant",final)
        if final and self._conv: self._store.add_msg(self._conv,"assistant",final)
        self._stream_buf=""; self._stream_w=None
        self._input.set_enabled(True); self._input.focus()

    def _on_err(self,msg):
        self._chat.remove_typing(); self._chat.end_stream()
        self._chat.add_msg("assistant",f"**Error**\n\n{msg}\n\n_Check your API key and settings._")
        self._stream_buf=""; self._stream_w=None
        self._input.set_enabled(True); self._input.focus()

    def _shortcuts(self):
        QShortcut(QKeySequence("Ctrl+N"),self,self._new_conv)
        QShortcut(QKeySequence("Ctrl+B"),self,self._toggle_sidebar)
        QShortcut(QKeySequence("Ctrl+,"),self,self._open_customize)
        QShortcut(QKeySequence("Ctrl+T"),self,lambda:self._topbar._toggle_pin())
        QShortcut(QKeySequence("Ctrl+M"),self,self._go_mini)

    def closeEvent(self,e):
        if self._worker and self._worker.isRunning(): self._worker.terminate(); self._worker.wait(800)
        e.accept()

# ─────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────
def main():
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling,True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps,True)
    app=QApplication(sys.argv)
    app.setApplicationName(APP_NAME); app.setApplicationVersion(APP_VER)
    # Load saved fonts
    try:
        for f in FONTS_DIR.iterdir():
            if f.suffix.lower() in('.ttf','.otf'): QFontDatabase.addApplicationFont(str(f))
    except: pass
    # Default font
    s=Settings()
    font=QFont(s.t("font_ui"),s.l("font_size"))
    app.setFont(font)
    app.setStyleSheet(make_css(s))
    w=MainWindow(); w.show()
    sys.exit(app.exec_())

if __name__=="__main__":
    main()
