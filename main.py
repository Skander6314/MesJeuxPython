import os, runpy, sys, threading, types
import flet as ft
import flet.canvas as cv

VIRT_W = 1040.0

def _hex_rgba(col, alpha=1.0):
    if not col or col == "": return ft.Colors.TRANSPARENT
    noms = {"white": "#ffffff", "black": "#000000", "red": "#dc2626", "green": "#16a34a", "blue": "#2563eb", "yellow": "#facc15", "gray": "#64748b"}
    c = noms.get(str(col).lower(), str(col))
    if c.startswith("#") and len(c) == 7 and alpha < 1.0:
        return f"#{int(alpha*255):02x}{c[1:]}"
    return c

class _Var:
    def __init__(self, value=None): self._v = value
    def get(self): return self._v
    def set(self, v): self._v = v

class _WidgetBase:
    def __init__(self, master=None, **kw):
        self.master = master; self.kw = kw; self._children = []; self._binds = {}
        self.ctrl = self._build()
        if master and hasattr(master, "_children"): master._children.append(self)

    def _build(self): return ft.Stack(expand=True)

    def _echelle(self):
        p = self._get_page()
        w = (p.width if p and p.width else 400.0)
        return w / VIRT_W

    def _virt_h(self):
        p = self._get_page()
        w = (p.width if p and p.width else 400.0)
        h = (p.height if p and p.height else 800.0)
        return VIRT_W * (h / max(1.0, w))

    def _get_page(self):
        cur = self
        while cur:
            if hasattr(cur, "_page") and cur._page: return cur._page
            cur = cur.master
        return None

    def pack(self, **kw):
        if self.master and hasattr(self.master, "ctrl") and hasattr(self.master.ctrl, "controls"):
            if self.ctrl not in self.master.ctrl.controls:
                self.master.ctrl.controls.append(self.ctrl)
                self._upd()

    def grid(self, **kw): self.pack()

    def place(self, **kw):
        if self.master and hasattr(self.master, "ctrl") and hasattr(self.master.ctrl, "controls"):
            s = self._echelle(); p = self._get_page()
            W = (p.width if p and p.width else 400.0); H = (p.height if p and p.height else 800.0)
            x = kw.get("x", 0) * s + kw.get("relx", 0) * W
            y = kw.get("y", 0) * s + kw.get("rely", 0) * H
            anc = kw.get("anchor", "nw")
            cw = getattr(self.ctrl, "width", 140) or 140
            ch = getattr(self.ctrl, "height", 42) or 42
            if "e" in anc: x -= cw
            elif "w" not in anc: x -= cw / 2
            if "s" in anc: y -= ch
            elif "n" not in anc: y -= ch / 2
            self.ctrl.left = max(0, x); self.ctrl.top = max(0, y)
            if self.ctrl not in self.master.ctrl.controls:
                self.master.ctrl.controls.append(self.ctrl)
            self._upd()
    def destroy(self):
        if self.master and hasattr(self.master, "ctrl") and self.ctrl in self.master.ctrl.controls:
            self.master.ctrl.controls.remove(self.ctrl)
        self._children.clear(); self._upd()

    def winfo_children(self): return list(self._children)
    def winfo_exists(self): return True
    def winfo_width(self): return int(VIRT_W)
    def winfo_height(self): return int(self._virt_h())

    def lift(self):
        if self.master and hasattr(self.master, "ctrl") and self.ctrl in self.master.ctrl.controls:
            self.master.ctrl.controls.remove(self.ctrl)
            self.master.ctrl.controls.append(self.ctrl)
            self._upd()

    def configure(self, **kw):
        if "text" in kw and hasattr(self.ctrl, "value"): self.ctrl.value = str(kw["text"])
        if "text" in kw and hasattr(self.ctrl, "text"): self.ctrl.text = str(kw["text"])
        if "bg" in kw and hasattr(self.ctrl, "bgcolor"): self.ctrl.bgcolor = _hex_rgba(kw["bg"])
        self._upd()

    config = configure
    def bind(self, seq, fn): self._binds[seq] = fn
    def unbind(self, seq): self._binds.pop(seq, None)

    def _upd(self):
        p = self._get_page()
        if p:
            try: p.update()
            except Exception: pass

class _Frame(_WidgetBase):
    def _build(self):
        return ft.Stack(expand=True)

class _Label(_WidgetBase):
    def _build(self):
        s = self._echelle()
        return ft.Text(value=str(self.kw.get("text", "")), color=_hex_rgba(self.kw.get("fg", "#ffffff")), size=max(12, int(16 * s)), weight=ft.FontWeight.BOLD, width=int(340 * s))

class _Button(_WidgetBase):
    def _build(self):
        s = self._echelle()
        w_btn = max(int(95 * s), int(self.kw.get("width", 14) * 14 * s))
        h_btn = int(self.kw.get("height", 44) * s)
        cmd = self.kw.get("command")
        return ft.ElevatedButton(
            text=str(self.kw.get("text", "")),
            bgcolor=_hex_rgba(self.kw.get("bg", "#166534")),
            color=_hex_rgba(self.kw.get("fg", "#facc15")),
            width=w_btn, height=h_btn,
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6)),
            on_click=(lambda e: cmd()) if cmd else None
        )

class _Radiobutton(_Button):
    def _build(self):
        btn = super()._build()
        var, val, cmd = self.kw.get("variable"), self.kw.get("value"), self.kw.get("command")
        def on_sel(e):
            if var: var.set(val)
            if cmd: cmd()
        btn.on_click = on_sel
        return btn

class _Canvas(_WidgetBase):
    def _build(self):
        self._items = {}; self._nid = 1; self._tag_binds = {}
        self._flet_cv = cv.Canvas(shapes=[], expand=True)
        def on_tap(e: ft.TapEvent):
            s = self._echelle()
            tx, ty = e.local_x / s, e.local_y / s
            for tag, fn in list(self._tag_binds.items()):
                for it in list(self._items.values()):
                    if tag in it["tags"] and it["bbox"][0] <= tx <= it["bbox"][2] and it["bbox"][1] <= ty <= it["bbox"][3]:
                        fn(types.SimpleNamespace(x=tx, y=ty)); return
            fn = self._binds.get("<Button-1>") or self._binds.get("<ButtonPress-1>")
            if fn: fn(types.SimpleNamespace(x=tx, y=ty))
        return ft.GestureDetector(content=self._flet_cv, on_tap_down=on_tap, expand=True)

    def _add(self, kind, bbox, tags, props):
        iid = self._nid; self._nid += 1
        t_set = {tags} if isinstance(tags, str) else set(tags or [])
        self._items[iid] = {"kind": kind, "bbox": bbox, "tags": t_set, "props": props, "state": "normal"}
        self._redraw(); return iid

    def create_rectangle(self, x0, y0, x1, y1, **kw): return self._add("rect", (min(x0,x1), min(y0,y1), max(x0,x1), max(y0,y1)), kw.get("tags"), kw)
    def create_oval(self, x0, y0, x1, y1, **kw): return self._add("oval", (min(x0,x1), min(y0,y1), max(x0,x1), max(y0,y1)), kw.get("tags"), kw)
    def create_line(self, *coords, **kw): return self._add("line", (0,0,0,0), kw.get("tags"), {**kw, "coords": coords})
    def create_polygon(self, *coords, **kw): return self._add("poly", (0,0,0,0), kw.get("tags"), {**kw, "coords": coords})
    def create_arc(self, x0, y0, x1, y1, **kw): return self._add("oval", (min(x0,x1), min(y0,y1), max(x0,x1), max(y0,y1)), kw.get("tags"), kw)
    def create_text(self, x, y, **kw): return self._add("text", (x-35, y-18, x+35, y+18), kw.get("tags"), {**kw, "x": x, "y": y})

    def delete(self, t):
        if t == "all": self._items.clear()
        elif isinstance(t, int): self._items.pop(t, None)
        else: self._items = {k: v for k, v in self._items.items() if t not in v["tags"]}
        self._redraw()

    def itemconfig(self, t, **kw):
        for k, v in self._items.items():
            if k == t or (isinstance(t, str) and t in v["tags"]):
                if "state" in kw: v["state"] = kw["state"]
                v["props"].update(kw)
        self._redraw()

    def itemcget(self, t, opt):
        for k, v in self._items.items():
            if k == t or (isinstance(t, str) and t in v["tags"]): return v["props"].get(opt, "")
        return ""

    def find_withtag(self, t): return [k for k, v in self._items.items() if k == t or t in v["tags"]]
    def tag_bind(self, tag, seq, fn):
        if "Button" in seq: self._tag_binds[tag] = fn
    def tag_raise(self, tag): pass

    def _redraw(self):
        s = self._echelle(); shapes = []
        for it in list(self._items.values()):
            if it["state"] == "hidden": continue
            p = it["props"]; x0, y0, x1, y1 = [c * s for c in it["bbox"]]
            fill = p.get("fill", ""); out = p.get("outline", "")
            if it["kind"] == "rect":
                if fill: shapes.append(cv.Rect(x0, y0, x1 - x0, y1 - y0, paint=ft.Paint(color=_hex_rgba(fill, 0.35 if p.get("stipple") else 1.0), style=ft.PaintingStyle.FILL)))
                if out: shapes.append(cv.Rect(x0, y0, x1 - x0, y1 - y0, paint=ft.Paint(color=_hex_rgba(out), stroke_width=max(1, p.get("width", 1)*s), style=ft.PaintingStyle.STROKE)))
            elif it["kind"] == "oval":
                if fill: shapes.append(cv.Oval(x0, y0, x1 - x0, y1 - y0, paint=ft.Paint(color=_hex_rgba(fill), style=ft.PaintingStyle.FILL)))
                if out: shapes.append(cv.Oval(x0, y0, x1 - x0, y1 - y0, paint=ft.Paint(color=_hex_rgba(out), stroke_width=max(1, p.get("width", 1)*s), style=ft.PaintingStyle.STROKE)))
            elif it["kind"] == "line":
                cs = [c * s for c in p["coords"]]
                for i in range(0, len(cs) - 2, 2):
                    shapes.append(cv.Line(cs[i], cs[i+1], cs[i+2], cs[i+3], paint=ft.Paint(color=_hex_rgba(fill or "#ffffff"), stroke_width=max(1, p.get("width", 1)*s))))
            elif it["kind"] == "text":
                shapes.append(cv.Text(p["x"] * s, p["y"] * s, str(p.get("text", "")), style=ft.TextStyle(color=_hex_rgba(fill or "#ffffff"), size=max(10, int(14 * s)), weight=ft.FontWeight.BOLD), alignment=ft.alignment.center))
        self._flet_cv.shapes = shapes; self._upd()

class _Tk(_Frame):
    def __init__(self):
        super().__init__(None, bg="#5c3a21")
        self._page = getattr(_Tk, "_active_page", None)
        if self._page:
            self._page.bgcolor = "#5c3a21"
            self._page.controls.clear()
            self._page.add(self.ctrl)

    def title(self, t=""): pass
    def geometry(self, g=""): pass
    def minsize(self, w=0, h=0): pass
    def state(self, s=None): return "zoomed"
    def attributes(self, *a, **kw): pass
    def protocol(self, *a): pass
    def update_idletasks(self): self._upd()
    def update(self): self._upd()
    def withdraw(self): pass
    def deiconify(self): pass
    def after(self, ms, fn=None, *args):
        if fn:
            t = threading.Timer(max(0.01, ms / 1000.0), lambda: fn(*args))
            t.daemon = True; t.start(); return t
    def after_cancel(self, ev):
        if ev: ev.cancel()
    def mainloop(self): self._upd()

def _msgbox(title, msg, **kw):
    p = getattr(_Tk, "_active_page", None)
    if p:
        dlg = ft.AlertDialog(title=ft.Text(str(title)), content=ft.Text(str(msg)), actions=[ft.TextButton("OK", on_click=lambda e: p.close(dlg))])
        p.open(dlg)
    return True

tk_mod = types.ModuleType("tkinter")
tk_mod.Tk = _Tk; tk_mod.Frame = _Frame; tk_mod.Label = _Label; tk_mod.Button = _Button
tk_mod.Radiobutton = _Radiobutton; tk_mod.Canvas = _Canvas; tk_mod.Scrollbar = _Frame
tk_mod.IntVar = _Var; tk_mod.StringVar = _Var
mb_mod = types.ModuleType("tkinter.messagebox")
mb_mod.showinfo = mb_mod.showwarning = mb_mod.showerror = mb_mod.askyesno = _msgbox
fd_mod = types.ModuleType("tkinter.filedialog")
fd_mod.askdirectory = lambda **kw: ""
sd_mod = types.ModuleType("tkinter.simpledialog")
sd_mod.askstring = lambda *a, **kw: "E"
tk_mod.messagebox = mb_mod; tk_mod.filedialog = fd_mod; tk_mod.simpledialog = sd_mod
sys.modules["tkinter"] = tk_mod; sys.modules["tkinter.messagebox"] = mb_mod
sys.modules["tkinter.filedialog"] = fd_mod; sys.modules["tkinter.simpledialog"] = sd_mod

def main(page: ft.Page):
    page.padding = 0
    page.bgcolor = "#5c3a21"
    _Tk._active_page = page
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    runpy.run_path("Lanceur de jeux python.py", run_name="__main__")

if __name__ == "__main__":
    ft.app(target=main)
