import os, runpy, sys, types

if "tkinter" not in sys.modules:
    from kivy.app import App
    from kivy.clock import Clock
    from kivy.core.window import Window
    from kivy.graphics import Color, Ellipse, Line, Rectangle
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.button import Button
    from kivy.uix.floatlayout import FloatLayout
    from kivy.uix.label import Label
    from kivy.uix.popup import Popup
    from kivy.uix.widget import Widget

    VIRT_W = 1040.0
    def _virt_h(): return VIRT_W * (Window.height / max(1.0, float(Window.width)))
    def _echelle(): return Window.width / VIRT_W

    def _hex_rgba(col, alpha=1.0):
        if not col or col == "": return (0, 0, 0, 0)
        noms = {"white": "#ffffff", "black": "#000000", "red": "#dc2626", "green": "#16a34a", "blue": "#2563eb", "yellow": "#facc15", "gray": "#64748b"}
        col = noms.get(str(col).lower(), str(col))
        if col.startswith("#") and len(col) == 7:
            return (int(col[1:3], 16)/255.0, int(col[3:5], 16)/255.0, int(col[5:7], 16)/255.0, alpha)
        return (0.2, 0.2, 0.2, alpha)

    class _Var:
        def __init__(self, value=None): self._v = value
        def get(self): return self._v
        def set(self, v): self._v = v

    class _WidgetBase:
        def __init__(self, master=None, **kw):
            self.master = master; self.kw = kw; self._children = []; self._binds = {}
            self.kivy_w = self._build()
            if master and hasattr(master, "_children"): master._children.append(self)

        def _build(self): return FloatLayout()
        def pack(self, **kw):
            if self.master and hasattr(self.master, "kivy_w") and self.kivy_w.parent is None:
                self.master.kivy_w.add_widget(self.kivy_w)
        def grid(self, **kw): self.pack()
        def place(self, **kw):
            if self.master and hasattr(self.master, "kivy_w"):
                s = _echelle(); w, h = Window.width, Window.height
                x = kw.get("x", 0) * s + kw.get("relx", 0) * w
                y = h - (kw.get("y", 0) * s + kw.get("rely", 0) * h)
                anc = kw.get("anchor", "nw")
                if "e" in anc: x -= self.kivy_w.width
                elif "c" not in anc and "w" not in anc: x -= self.kivy_w.width / 2
                if "n" in anc: y -= self.kivy_w.height
                elif "s" not in anc: y -= self.kivy_w.height / 2
                self.kivy_w.pos = (x, y)
                if self.kivy_w.parent is None: self.master.kivy_w.add_widget(self.kivy_w)
        def destroy(self):
            if self.kivy_w.parent: self.kivy_w.parent.remove_widget(self.kivy_w)
            self._children.clear()
        def winfo_children(self): return list(self._children)
        def winfo_exists(self): return self.kivy_w.parent is not None
        def winfo_width(self): return int(VIRT_W)
        def winfo_height(self): return int(_virt_h())
        def lift(self):
            if self.kivy_w.parent:
                p = self.kivy_w.parent; p.remove_widget(self.kivy_w); p.add_widget(self.kivy_w)
        def configure(self, **kw):
            if "text" in kw and hasattr(self.kivy_w, "text"): self.kivy_w.text = str(kw["text"])
            if "bg" in kw and hasattr(self.kivy_w, "background_color"): self.kivy_w.background_color = _hex_rgba(kw["bg"])
        config = configure
        def bind(self, seq, func): self._binds[seq] = func
        def unbind(self, seq): self._binds.pop(seq, None)
    class _Frame(_WidgetBase):
        def _build(self):
            fl = FloatLayout(size_hint=(None, None), size=Window.size)
            bg = self.kw.get("bg")
            if bg:
                with fl.canvas.before:
                    Color(*_hex_rgba(bg))
                    fl._bg_rect = Rectangle(pos=fl.pos, size=fl.size)
                fl.bind(pos=lambda i, v: setattr(i._bg_rect, "pos", v), size=lambda i, v: setattr(i._bg_rect, "size", v))
            return fl

    class _Label(_WidgetBase):
        def _build(self):
            s = _echelle()
            return Label(text=str(self.kw.get("text", "")), color=_hex_rgba(self.kw.get("fg", "#ffffff")), size_hint=(None, None), size=(int(340 * s), int(44 * s)), font_size=max(12, int(16 * s)), bold=True)

    class _Button(_WidgetBase):
        def _build(self):
            s = _echelle()
            w_btn = max(int(95 * s), int(self.kw.get("width", 14) * 14 * s))
            h_btn = int(self.kw.get("height", 44) * s)
            btn = Button(text=str(self.kw.get("text", "")), background_normal="", background_color=_hex_rgba(self.kw.get("bg", "#166534")), color=_hex_rgba(self.kw.get("fg", "#facc15")), size_hint=(None, None), size=(w_btn, h_btn), font_size=max(11, int(14 * s)), bold=True)
            cmd = self.kw.get("command")
            if cmd: btn.bind(on_release=lambda *a: cmd())
            return btn

    class _Radiobutton(_Button):
        def _build(self):
            btn = super()._build()
            var, val = self.kw.get("variable"), self.kw.get("value")
            def on_sel(*a):
                if var: var.set(val)
                if self.kw.get("command"): self.kw["command"]()
            btn.bind(on_release=on_sel)
            return btn

    class _Canvas(_WidgetBase):
        def _build(self):
            w = Widget(size_hint=(None, None), size=Window.size)
            self._items = {}; self._nid = 1; self._tag_binds = {}
            def on_touch(inst, touch):
                s = _echelle()
                tx, ty = touch.x / s, (Window.height - touch.y) / s
                for tag, fn in list(self._tag_binds.items()):
                    for it in self._items.values():
                        if tag in it["tags"] and it["bbox"][0] <= tx <= it["bbox"][2] and it["bbox"][1] <= ty <= it["bbox"][3]:
                            fn(types.SimpleNamespace(x=tx, y=ty)); return True
                if "<Button-1>" in self._binds or "<ButtonPress-1>" in self._binds:
                    fn = self._binds.get("<Button-1>") or self._binds.get("<ButtonPress-1>")
                    fn(types.SimpleNamespace(x=tx, y=ty)); return True
                return False
            w.bind(on_touch_down=on_touch)
            return w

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
        def delete(self, tag_or_id):
            if tag_or_id == "all": self._items.clear()
            elif isinstance(tag_or_id, int): self._items.pop(tag_or_id, None)
            else: self._items = {k: v for k, v in self._items.items() if tag_or_id not in v["tags"]}
            self._redraw()

        def itemconfig(self, tag_or_id, **kw):
            for k, v in self._items.items():
                if k == tag_or_id or (isinstance(tag_or_id, str) and tag_or_id in v["tags"]):
                    if "state" in kw: v["state"] = kw["state"]
                    v["props"].update(kw)
            self._redraw()

        def itemcget(self, tag_or_id, opt):
            for k, v in self._items.items():
                if k == tag_or_id or (isinstance(tag_or_id, str) and tag_or_id in v["tags"]): return v["props"].get(opt, "")
            return ""

        def find_withtag(self, t): return [k for k, v in self._items.items() if k == t or t in v["tags"]]
        def tag_bind(self, tag, seq, fn):
            if "Button" in seq: self._tag_binds[tag] = fn
        def tag_raise(self, tag): pass

        def _redraw(self):
            s = _echelle(); H = Window.height
            self.kivy_w.canvas.clear(); self.kivy_w.clear_widgets()
            with self.kivy_w.canvas:
                for it in self._items.values():
                    if it["state"] == "hidden": continue
                    p = it["props"]; x0, y0, x1, y1 = [c * s for c in it["bbox"]]
                    if it["kind"] in ("rect", "oval"):
                        fill = p.get("fill", "")
                        if fill:
                            Color(*_hex_rgba(fill, 0.35 if p.get("stipple") else 1.0))
                            if it["kind"] == "rect": Rectangle(pos=(x0, H - y1), size=(x1 - x0, y1 - y0))
                            else: Ellipse(pos=(x0, H - y1), size=(x1 - x0, y1 - y0))
                    elif it["kind"] == "line":
                        Color(*_hex_rgba(p.get("fill", "#ffffff")))
                        cs = p["coords"]; pts = [cs[i] * s if i % 2 == 0 else H - cs[i] * s for i in range(len(cs))]
                        Line(points=pts, width=max(1, p.get("width", 1) * s))
                    elif it["kind"] == "text":
                        lbl = Label(text=str(p.get("text", "")), color=_hex_rgba(p.get("fill", "#ffffff")), pos=(p["x"] * s - 130, H - p["y"] * s - 24), size=(260, 48), font_size=max(12, int(15 * s)), bold=True)
                        self.kivy_w.add_widget(lbl)

    class _Tk(_Frame):
        def __init__(self):
            super().__init__(None, bg="#5c3a21")
            self.kivy_w.size = Window.size
        def title(self, t=""): pass
        def geometry(self, g=""): pass
        def minsize(self, w=0, h=0): pass
        def state(self, s=None): return "zoomed"
        def attributes(self, *a, **kw): pass
        def protocol(self, *a): pass
        def update_idletasks(self): pass
        def update(self): pass
        def withdraw(self): pass
        def deiconify(self): pass
        def after(self, ms, fn=None, *args):
            if fn: return Clock.schedule_once(lambda dt: fn(*args), max(0.008, ms / 1000.0))
        def after_cancel(self, ev):
            if ev: ev.cancel()
        def mainloop(self): pass

    def _msgbox(title, msg, **kw):
        box = BoxLayout(orientation="vertical", padding=12, spacing=10)
        box.add_widget(Label(text=str(msg)))
        btn = Button(text="OK", size_hint_y=None, height=48)
        box.add_widget(btn)
        pop = Popup(title=str(title), content=box, size_hint=(0.85, 0.45))
        btn.bind(on_release=pop.dismiss); pop.open()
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

    class MesJeuxAndroidApp(App):
        def build(self):
            os.chdir(os.path.dirname(os.path.abspath(__file__)))
            runpy.run_path("Lanceur de jeux python.py", run_name="__main__")
            return self._root_tk.kivy_w if hasattr(self, "_root_tk") else Widget()

    _orig_tk_init = _Tk.__init__
    def _patched_tk_init(self):
        _orig_tk_init(self)
        App.get_running_app()._root_tk = self
    _Tk.__init__ = _patched_tk_init

    if __name__ == "__main__":
        MesJeuxAndroidApp().run()

