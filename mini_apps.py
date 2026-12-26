# -*- coding: utf-8 -*-
"""Mini games and utilities for Black GTF. Uses only Python's standard library."""
import json
import math
import random
import secrets
import string
import time
import tkinter as tk
from tkinter import messagebox

BG = "#101318"
PANEL = "#1a2029"
FG = "#edf2f7"
MUTED = "#9aa7b5"
ACCENT = "#00d4e8"
DATA_DIR = __import__("os").path.dirname(__file__)
TODO_FILE = __import__("os").path.join(DATA_DIR, "black_gtf_todos.json")
NOTES_FILE = __import__("os").path.join(DATA_DIR, "black_gtf_notes.json")


def normalize(text):
    text = (text or "").strip().lower().replace("\u200c", " ").replace("\u200f", " ")
    for a, b in (("ي", "ی"), ("ك", "ک"), ("ۀ", "ه")):
        text = text.replace(a, b)
    text = " ".join(text.split())
    return text


def detect_app(message):
    """Recognize natural Persian requests and return an app key."""
    t = normalize(message)
    # Exact/general requests should open the catalogue.
    if any(x in t for x in ("یه بازی بساز", "یک بازی بساز", "بازی جدید بساز", "یه بازی جدید",
                            "برام بازی طراحی کن", "از توضیحم بازی بساز", "بازی با توضیح",
                            "یه بازی میخوام بسازی", "یک بازی طراحی کن")):
        return "builder"
    if any(x in t for x in ("بازی پیشنهاد بده", "حوصله ام سر رفته", "حوصله‌ام سر رفته",
                            "یه برنامه سبک", "برنامه سبک میخوام", "برنامه سبک می خواهم",
                            "مرکز برنامه", "لیست بازی", "لیست برنامه", "چه بازی هایی داری", "چه برنامه هایی داری")):
        return "hub"
    rules = [
        ("rps", ("سنگ کاغذ قیچی", "سنگ، کاغذ، قیچی", "بیا سنگ", "بازی سنگ")),
        ("guess", ("حدس عدد", "عدد حدس", "بازی حدس")),
        ("dice", ("تاس چهار نفره", "بازی تاس", "چهار نفره تاس", "تاس بازی")),
        ("memory", ("بازی حافظه", "حافظه بازی", "حافظه ساده", "توالی حافظه")),
        ("pairs", ("جفت پیدا کن", "جفت‌پیدا کن", "پیدا کردن جفت", "کارت های مشابه", "کارت‌های مشابه")),
        ("calculator", ("ماشین حساب", "حسابگر", "محاسبه کن")),
        ("todo", ("فهرست کار", "لیست کار", "کارهای روزانه", "برنامه ریزی کار", "todo")),
        ("password", ("تولید رمز", "رمز عبور بساز", "رمز قوی", "پسورد بساز", "گذرواژه بساز")),
        ("converter", ("تبدیل واحد", "تبدیل دما", "تبدیل طول", "سانتیگراد به", "فارنهایت")),
        ("stopwatch", ("کرونومتر", "زمان سنج", "زمان‌سنج", "وقت بگیر", "زمان بگیر")),
        ("notes", ("دفترچه یادداشت", "یادداشت بنویس", "یه چیزی یادداشت", "یادداشت هام", "یادداشت‌ها")),
    ]
    for key, phrases in rules:
        if any(normalize(p) in t for p in phrases):
            return key
    # Short natural forms
    if t in ("بازی", "بازی کن", "یه بازی", "برنامه", "ابزار"):
        return "hub"
    return None


def _window(root, title, size="520x430"):
    win = tk.Toplevel(root)
    win.title("Black GTF | " + title)
    win.geometry(size)
    win.minsize(380, 300)
    win.configure(bg=BG)
    return win


def _label(parent, text, size=11, color=FG, bold=False):
    return tk.Label(parent, text=text, bg=parent.cget("bg"), fg=color,
                    font=("Tahoma", size, "bold" if bold else "normal"))


def _button(parent, text, command, width=None):
    return tk.Button(parent, text=text, command=command, bg="#263544", fg=FG,
                     activebackground="#34516a", activeforeground="white",
                     relief="flat", padx=12, pady=7, cursor="hand2",
                     font=("Tahoma", 10), width=width)


def _entry(parent, width=20):
    return tk.Entry(parent, bg="#0d1117", fg=FG, insertbackground=ACCENT,
                    relief="flat", font=("Tahoma", 12), width=width)


def open_hub(root):
    win = _window(root, "مرکز بازی‌ها و ابزارها", "650x620")
    _label(win, "مرکز بازی‌ها و ابزارهای Black GTF", 16, ACCENT, True).pack(pady=(18, 5))
    _label(win, "یکی از گزینه‌ها را انتخاب کن یا نامش را در چت بنویس.", 9, MUTED).pack(pady=(0, 14))
    body = tk.Frame(win, bg=BG)
    body.pack(fill="both", expand=True, padx=18, pady=8)
    groups = [
        ("بازی‌ها", [("سنگ، کاغذ، قیچی", "rps"), ("حدس عدد", "guess"),
                     ("تاس چهار نفره", "dice"), ("بازی حافظه", "memory"), ("جفت‌پیدا کن", "pairs")]),
        ("ابزارهای کاربردی", [("ماشین حساب", "calculator"), ("فهرست کارها", "todo"),
                              ("تولید رمز عبور", "password"), ("تبدیل واحد", "converter"),
                              ("کرونومتر", "stopwatch"), ("دفترچه یادداشت", "notes")])
    ]
    for title, items in groups:
        section = tk.Frame(body, bg=PANEL, padx=12, pady=10)
        section.pack(fill="x", pady=7)
        _label(section, title, 12, ACCENT, True).pack(anchor="e", pady=(0, 8))
        grid = tk.Frame(section, bg=PANEL)
        grid.pack(fill="x")
        for i, (name, key) in enumerate(items):
            _button(grid, name, lambda k=key: open_app(root, k), width=19).grid(
                row=i // 3, column=i % 3, padx=5, pady=5, sticky="ew")
        for c in range(3):
            grid.grid_columnconfigure(c, weight=1)


def open_app(root, key):
    handlers = {
        "hub": open_hub, "builder": game_builder, "rps": game_rps, "guess": game_guess, "dice": game_dice,
        "memory": game_memory, "pairs": game_pairs, "calculator": utility_calculator,
        "todo": utility_todo, "password": utility_password, "converter": utility_converter,
        "stopwatch": utility_stopwatch, "notes": utility_notes,
    }
    handler = handlers.get(key)
    if handler:
        handler(root)


def game_rps(root):
    win = _window(root, "سنگ، کاغذ، قیچی", "470x380")
    _label(win, "سنگ، کاغذ، قیچی", 17, ACCENT, True).pack(pady=18)
    result = _label(win, "انتخابت را انجام بده.", 12)
    result.pack(pady=16)
    score = {"you": 0, "cpu": 0}
    score_label = _label(win, "تو: ۰  |  Black GTF: ۰", 11, MUTED)
    score_label.pack(pady=8)
    row = tk.Frame(win, bg=BG); row.pack(pady=12)
    def play(choice):
        cpu = random.choice(["سنگ", "کاغذ", "قیچی"])
        if choice == cpu: msg = f"مساوی! هر دو {choice}."
        elif (choice, cpu) in (("سنگ","قیچی"),("کاغذ","سنگ"),("قیچی","کاغذ")):
            msg = f"بردی! تو {choice} و من {cpu} انتخاب کردم."; score["you"] += 1
        else:
            msg = f"این دور من بردم؛ تو {choice} و من {cpu} انتخاب کردم."; score["cpu"] += 1
        result.config(text=msg)
        score_label.config(text=f"تو: {score['you']}  |  Black GTF: {score['cpu']}")
    for choice in ("سنگ", "کاغذ", "قیچی"):
        _button(row, choice, lambda c=choice: play(c), width=9).pack(side="left", padx=6)
    _button(win, "شروع دوباره امتیازها", lambda: (score.update(you=0,cpu=0), score_label.config(text="تو: ۰  |  Black GTF: ۰"), result.config(text="انتخابت را انجام بده."))).pack(pady=15)


def game_guess(root):
    win = _window(root, "حدس عدد", "460x360")
    target = random.randint(1, 100); attempts = [0]
    _label(win, "یک عدد بین ۱ تا ۱۰۰ حدس بزن", 15, ACCENT, True).pack(pady=20)
    entry = _entry(win, 12); entry.pack(pady=8); entry.focus_set()
    status = _label(win, "منتظر حدس تو هستم.", 11); status.pack(pady=12)
    def check():
        try: n = int(entry.get())
        except ValueError: status.config(text="لطفاً یک عدد صحیح وارد کن."); return
        if not 1 <= n <= 100: status.config(text="عدد باید بین ۱ تا ۱۰۰ باشد."); return
        attempts[0] += 1
        if n < target: status.config(text="بزرگ‌تر حدس بزن.")
        elif n > target: status.config(text="کوچک‌تر حدس بزن.")
        else: status.config(text=f"آفرین! در {attempts[0]} تلاش درست حدس زدی.")
    _button(win, "بررسی حدس", check).pack(pady=5)
    def reset():
        nonlocal target
        target = random.randint(1,100); attempts[0]=0; entry.delete(0,"end"); status.config(text="بازی جدید شروع شد.")
    _button(win, "بازی جدید", reset).pack(pady=5)


def game_dice(root):
    win = _window(root, "تاس چهار نفره", "500x420")
    _label(win, "تاس چهار نفره", 16, ACCENT, True).pack(pady=16)
    labels = []
    for i in range(4):
        row = tk.Frame(win, bg=PANEL, padx=12, pady=10); row.pack(fill="x", padx=28, pady=5)
        _label(row, f"بازیکن {i+1}", 11).pack(side="right")
        value = _label(row, "—", 18, ACCENT, True); value.pack(side="left", padx=20); labels.append(value)
    status = _label(win, "برای هر چهار نفر تاس بینداز.", 10, MUTED); status.pack(pady=10)
    def roll():
        vals = [random.randint(1,6) for _ in range(4)]
        for label, val in zip(labels, vals): label.config(text=str(val))
        high=max(vals)
        winners=[str(i+1) for i,v in enumerate(vals) if v==high]
        status.config(text=f"بیشترین عدد {high}؛ برنده: بازیکن {' و '.join(winners)}")
    _button(win, "انداختن تاس برای همه", roll).pack(pady=8)


def game_memory(root):
    win = _window(root, "بازی حافظه", "460x390")
    _label(win, "توالی را به خاطر بسپار", 15, ACCENT, True).pack(pady=18)
    sequence=[]; level=[3]
    shown=_label(win, "وقتی آماده‌ای شروع کن.", 12); shown.pack(pady=12)
    answer=_entry(win, 25); answer.pack(pady=8)
    def start():
        sequence.clear(); sequence.extend(random.sample(["۱","۲","۳","۴","۵","۶","۷","۸","۹"], level[0]))
        shown.config(text="  ".join(sequence))
        answer.delete(0,"end")
        win.after(1800, lambda: shown.config(text="حالا اعداد را به همان ترتیب با فاصله وارد کن."))
    def check():
        guess=answer.get().replace(",", " ").split()
        if guess==sequence:
            level[0]=min(9,level[0]+1); shown.config(text=f"درست بود! مرحله بعد: {level[0]} رقم.")
        else:
            shown.config(text="این بار درست نبود. دوباره تلاش کن.")
            level[0]=3
    _button(win,"نمایش توالی",start).pack(pady=5)
    _button(win,"بررسی پاسخ",check).pack(pady=5)


def game_pairs(root):
    win = _window(root, "جفت‌پیدا کن", "520x520")
    _label(win, "کارت‌های هم‌شکل را پیدا کن", 15, ACCENT, True).pack(pady=12)
    symbols=["★","●","◆","♥","☀","♫","✿","▲"]
    cards=symbols*2; random.shuffle(cards)
    state={"open":[],"matched":set(),"moves":0}
    info=_label(win,"حرکت‌ها: ۰",10,MUTED); info.pack(pady=5)
    board=tk.Frame(win,bg=BG); board.pack(pady=10)
    buttons=[]
    def refresh():
        for i,b in enumerate(buttons):
            if i in state["matched"]: b.config(text=cards[i],state="disabled",bg="#174b43")
            elif i in state["open"]: b.config(text=cards[i],bg="#34516a")
            else: b.config(text="؟",bg="#263544",state="normal")
    def flip(i):
        if i in state["matched"] or i in state["open"] or len(state["open"])==2: return
        state["open"].append(i); refresh()
        if len(state["open"])==2:
            state["moves"]+=1; info.config(text=f"حرکت‌ها: {state['moves']}")
            a,b=state["open"]
            if cards[a]==cards[b]:
                state["matched"].update((a,b)); state["open"].clear(); refresh()
                if len(state["matched"])==len(cards): info.config(text=f"تمام شد! در {state['moves']} حرکت.")
            else:
                win.after(750, lambda: (state["open"].clear(),refresh()))
    for i in range(16):
        b=tk.Button(board,text="؟",width=5,height=2,font=("Tahoma",16,"bold"),bg="#263544",fg=FG,
                    relief="flat",command=lambda n=i:flip(n))
        b.grid(row=i//4,column=i%4,padx=5,pady=5); buttons.append(b)
    def reset():
        random.shuffle(cards); state.update(open=[],matched=set(),moves=0); info.config(text="حرکت‌ها: ۰"); refresh()
    _button(win,"شروع دوباره",reset).pack(pady=8)


def utility_calculator(root):
    win=_window(root,"ماشین حساب","420x340")
    _label(win,"ماشین حساب ساده",15,ACCENT,True).pack(pady=16)
    expr=_entry(win,28); expr.pack(pady=8); expr.insert(0,"12 * (3 + 2)")
    result=_label(win,"نتیجه نمایش داده می‌شود.",12); result.pack(pady=14)
    def calc():
        try:
            # Only arithmetic expression characters are accepted; no eval or code execution.
            raw=expr.get().strip()
            if not raw or any(c not in "0123456789.+-*/()% " for c in raw): raise ValueError
            result.config(text=f"نتیجه: {eval(raw, {'__builtins__': {}}, {})}")
        except Exception: result.config(text="عبارت ریاضی معتبر نیست.")
    _button(win,"محاسبه",calc).pack(pady=5)


def _load_json(path, default):
    try:
        with open(path,"r",encoding="utf-8") as f: return json.load(f)
    except Exception: return default


def _save_json(path, data):
    with open(path,"w",encoding="utf-8") as f: json.dump(data,f,ensure_ascii=False,indent=2)


def utility_todo(root):
    win=_window(root,"فهرست کارها","520x480")
    _label(win,"فهرست کارهای من",15,ACCENT,True).pack(pady=14)
    entry=_entry(win,30); entry.pack(pady=6)
    box=tk.Listbox(win,bg="#0d1117",fg=FG,selectbackground="#34516a",font=("Tahoma",11),height=12)
    box.pack(fill="both",expand=True,padx=18,pady=8)
    items=_load_json(TODO_FILE,[])
    def refresh():
        box.delete(0,"end")
        for item in items: box.insert("end",("✓ " if item.get("done") else "□ ")+item.get("text",""))
    def add():
        t=entry.get().strip()
        if t: items.append({"text":t,"done":False}); entry.delete(0,"end"); refresh(); _save_json(TODO_FILE,items)
    def toggle():
        sel=box.curselection()
        if sel: items[sel[0]]["done"]=not items[sel[0]].get("done",False); refresh(); _save_json(TODO_FILE,items)
    def delete():
        sel=box.curselection()
        if sel: items.pop(sel[0]); refresh(); _save_json(TODO_FILE,items)
    row=tk.Frame(win,bg=BG); row.pack(pady=8)
    _button(row,"افزودن",add).pack(side="left",padx=4); _button(row,"انجام شد/نشده",toggle).pack(side="left",padx=4); _button(row,"حذف",delete).pack(side="left",padx=4)
    refresh()


def utility_password(root):
    win=_window(root,"تولید رمز عبور","460x340")
    _label(win,"تولیدکننده رمز تصادفی",15,ACCENT,True).pack(pady=18)
    _label(win,"طول رمز (۸ تا ۶۴)",10,MUTED).pack()
    length=tk.IntVar(value=16)
    tk.Scale(win,from_=8,to=64,orient="horizontal",variable=length,bg=BG,fg=FG,
             highlightthickness=0,troughcolor="#34516a").pack(fill="x",padx=35)
    result=_entry(win,38); result.pack(pady=15)
    def generate():
        alphabet=string.ascii_letters+string.digits+"!@#$%&*+-_?"
        result.delete(0,"end"); result.insert(0,"".join(secrets.choice(alphabet) for _ in range(length.get())))
    def copy():
        if result.get(): win.clipboard_clear(); win.clipboard_append(result.get())
    row=tk.Frame(win,bg=BG); row.pack()
    _button(row,"ساخت رمز",generate).pack(side="left",padx=5); _button(row,"کپی",copy).pack(side="left",padx=5)
    generate()


def utility_converter(root):
    win=_window(root,"تبدیل واحد","500x400")
    _label(win,"تبدیل دما و طول",15,ACCENT,True).pack(pady=15)
    mode=tk.StringVar(value="دما")
    tk.OptionMenu(win,mode,"دما","طول").pack(pady=5)
    value=_entry(win,18); value.pack(pady=8); value.insert(0,"25")
    source=tk.StringVar(value="سانتی‌گراد")
    target=tk.StringVar(value="فارنهایت")
    choices={"دما":["سانتی‌گراد","فارنهایت","کلوین"],"طول":["متر","کیلومتر","سانتی‌متر","مایل"]}
    src_menu=tk.OptionMenu(win,source,*choices["دما"]); src_menu.pack(pady=4)
    dst_menu=tk.OptionMenu(win,target,*choices["دما"]); dst_menu.pack(pady=4)
    result=_label(win,"نتیجه اینجا نمایش داده می‌شود.",12); result.pack(pady=10)
    def update_choices(*_):
        opts=choices[mode.get()]
        source.set(opts[0]); target.set(opts[1])
        for menu,var in ((src_menu,source),(dst_menu,target)):
            m=menu["menu"]; m.delete(0,"end")
            for opt in opts: m.add_command(label=opt,command=lambda x=opt,v=var:v.set(x))
    mode.trace_add("write",update_choices)
    def convert():
        try: x=float(value.get())
        except ValueError: result.config(text="یک عدد معتبر وارد کن."); return
        if mode.get()=="دما":
            c={"سانتی‌گراد":x,"فارنهایت":(x-32)*5/9,"کلوین":x-273.15}[source.get()]
            out={"سانتی‌گراد":c,"فارنهایت":c*9/5+32,"کلوین":c+273.15}[target.get()]
        else:
            meters={"متر":x,"کیلومتر":x*1000,"سانتی‌متر":x/100,"مایل":x*1609.344}[source.get()]
            out={"متر":meters,"کیلومتر":meters/1000,"سانتی‌متر":meters*100,"مایل":meters/1609.344}[target.get()]
        result.config(text=f"{out:.6g} {target.get()}")
    _button(win,"تبدیل",convert).pack(pady=5)


def utility_stopwatch(root):
    win=_window(root,"کرونومتر","420x320")
    _label(win,"کرونومتر",16,ACCENT,True).pack(pady=18)
    display=_label(win,"00:00.0",28,FG,True); display.pack(pady=15)
    state={"running":False,"start":0.0,"elapsed":0.0}
    def tick():
        if state["running"]:
            total=state["elapsed"]+time.monotonic()-state["start"]
            mins=int(total//60); secs=total%60
            display.config(text=f"{mins:02d}:{secs:04.1f}")
            win.after(100,tick)
    def start():
        if not state["running"]: state["running"]=True; state["start"]=time.monotonic(); tick()
    def pause():
        if state["running"]: state["elapsed"]+=time.monotonic()-state["start"]; state["running"]=False
    def reset():
        state.update(running=False,start=0.0,elapsed=0.0); display.config(text="00:00.0")
    row=tk.Frame(win,bg=BG); row.pack(pady=10)
    _button(row,"شروع",start).pack(side="left",padx=4); _button(row,"مکث",pause).pack(side="left",padx=4); _button(row,"ریست",reset).pack(side="left",padx=4)


def utility_notes(root):
    win=_window(root,"دفترچه یادداشت","600x520")
    _label(win,"دفترچه یادداشت",15,ACCENT,True).pack(pady=12)
    area=tk.Text(win,bg="#0d1117",fg=FG,insertbackground=ACCENT,font=("Tahoma",11),wrap="word",relief="flat")
    area.pack(fill="both",expand=True,padx=16,pady=8)
    saved=_load_json(NOTES_FILE,{"text":""})
    area.insert("1.0",saved.get("text",""))
    def save():
        _save_json(NOTES_FILE,{"text":area.get("1.0","end-1c")})
        messagebox.showinfo("Black GTF","یادداشت ذخیره شد.",parent=win)
    _button(win,"ذخیره یادداشت",save).pack(pady=9)
    win.protocol("WM_DELETE_WINDOW",lambda:(save(),win.destroy()))


# ---------------------------------------------------------------------------
# Text-to-game builder: creates playable mini-games from a short description.
# This is a safe, template-based generator; it never executes generated code.
# ---------------------------------------------------------------------------

def game_builder(root):
    win = _window(root, "سازنده بازی متنی", "620x520")
    _label(win, "سازنده بازی با توضیح متنی", 16, ACCENT, True).pack(pady=(16, 5))
    _label(win, "بازی دلخواهت را توصیف کن؛ Black GTF آن را با یکی از قالب‌های آماده می‌سازد.",
           10, MUTED).pack(pady=(0, 12))
    prompt = tk.Text(win, height=5, bg="#0d1117", fg=FG, insertbackground=ACCENT,
                     font=("Tahoma", 11), wrap="word", relief="flat")
    prompt.pack(fill="x", padx=20, pady=5)
    prompt.insert("1.0", "یک بازی سوال و جواب درباره فضا بساز")
    kind = tk.StringVar(value="تشخیص خودکار")
    row = tk.Frame(win, bg=BG); row.pack(pady=8)
    _label(row, "نوع بازی:", 10).pack(side="right", padx=6)
    tk.OptionMenu(row, kind, "تشخیص خودکار", "سوال و جواب", "حدس عدد",
                  "سرعت عمل", "حافظه", "سنگ کاغذ قیچی").pack(side="right")
    feedback = _label(win, "قالب‌های پشتیبانی‌شده: سوال و جواب، حدس عدد، سرعت عمل، حافظه و سنگ‌کاغذقیچی.",
                      9, MUTED)
    feedback.pack(pady=8)

    def build():
        description = prompt.get("1.0", "end-1c").strip()
        if not description:
            feedback.config(text="اول توضیح کوتاهی درباره بازی بنویس.", fg="#ffb86c")
            return
        text_value = normalize(description)
        selected = kind.get()
        if selected == "تشخیص خودکار":
            if any(w in text_value for w in ("سوال", "معما", "quiz", "جواب", "اطلاعات عمومی")):
                selected = "سوال و جواب"
            elif any(w in text_value for w in ("سرعت", "کلیک", "واکنش", "تند")):
                selected = "سرعت عمل"
            elif any(w in text_value for w in ("حافظه", "به خاطر", "یادآوری")):
                selected = "حافظه"
            elif any(w in text_value for w in ("سنگ", "کاغذ", "قیچی")):
                selected = "سنگ کاغذ قیچی"
            else:
                selected = "حدس عدد"
        win.destroy()
        if selected == "سوال و جواب":
            game_quiz(root, description)
        elif selected == "حدس عدد":
            game_guess_custom(root, description)
        elif selected == "سرعت عمل":
            game_reaction(root, description)
        elif selected == "حافظه":
            game_memory(root)
        else:
            game_rps(root)

    _button(win, "ساخت و اجرای بازی", build).pack(pady=12)


def game_guess_custom(root, description="بازی حدس عدد"):
    win = _window(root, "بازی ساخته‌شده | حدس عدد", "470x370")
    _label(win, description[:90], 11, ACCENT, True).pack(pady=(16, 6))
    _label(win, "یک عدد بین ۱ تا ۱۰۰ پیدا کن.", 12).pack(pady=8)
    target = random.randint(1, 100)
    tries = [0]
    entry = _entry(win, 14); entry.pack(pady=8)
    status = _label(win, "حدست را وارد کن.", 11); status.pack(pady=10)
    def check():
        try: n = int(entry.get())
        except ValueError:
            status.config(text="لطفاً عدد صحیح وارد کن."); return
        if not 1 <= n <= 100:
            status.config(text="عدد باید بین ۱ تا ۱۰۰ باشد."); return
        tries[0] += 1
        if n < target: status.config(text="عدد هدف بزرگ‌تر است.")
        elif n > target: status.config(text="عدد هدف کوچک‌تر است.")
        else: status.config(text=f"آفرین! در {tries[0]} تلاش برنده شدی.")
    _button(win, "ثبت حدس", check).pack(pady=5)
    def reset():
        nonlocal target
        target = random.randint(1, 100); tries[0] = 0
        entry.delete(0, "end"); status.config(text="بازی تازه شروع شد.")
    _button(win, "بازی دوباره", reset).pack(pady=5)


def game_quiz(root, description="بازی سوال و جواب"):
    win = _window(root, "بازی ساخته‌شده | سوال و جواب", "540x440")
    _label(win, description[:90], 11, ACCENT, True).pack(pady=(16, 8))
    questions = [
        ("بزرگ‌ترین سیاره منظومه شمسی کدام است؟", ["زمین", "مشتری", "مریخ"], 1),
        ("کدام گاز برای تنفس انسان ضروری است؟", ["اکسیژن", "هلیم", "نیتروژن"], 0),
        ("پایتخت ژاپن کدام شهر است؟", ["کیوتو", "اوساکا", "توکیو"], 2),
        ("عدد ۷ ضربدر ۸ چند می‌شود؟", ["۵۴", "۵۶", "۶۴"], 1),
        ("کدام جانور پستاندار است؟", ["کوسه", "دلفین", "اختاپوس"], 1),
    ]
    state = {"index": 0, "score": 0, "answered": False}
    question = _label(win, "", 13); question.pack(pady=15)
    choice = tk.StringVar(value="")
    options_frame = tk.Frame(win, bg=BG); options_frame.pack(fill="x", padx=30)
    status = _label(win, "", 10, MUTED); status.pack(pady=10)
    def render():
        state["answered"] = False; choice.set(""); status.config(text="")
        q, opts, _ = questions[state["index"]]
        question.config(text=f"سوال {state['index']+1} از {len(questions)}: {q}")
        for child in options_frame.winfo_children(): child.destroy()
        for i, opt in enumerate(opts):
            tk.Radiobutton(options_frame, text=opt, variable=choice, value=str(i),
                           bg=BG, fg=FG, selectcolor=PANEL, activebackground=BG,
                           activeforeground=FG, font=("Tahoma", 11)).pack(anchor="e", pady=4)
    def submit():
        if state["answered"]: return
        if choice.get() == "": status.config(text="یک گزینه انتخاب کن."); return
        correct = questions[state["index"]][2]
        if int(choice.get()) == correct:
            state["score"] += 1; status.config(text="درست بود!")
        else:
            status.config(text="این گزینه درست نبود.")
        state["answered"] = True
        next_btn.config(state="normal")
    def next_q():
        state["index"] += 1
        if state["index"] >= len(questions):
            for child in options_frame.winfo_children(): child.destroy()
            question.config(text=f"بازی تمام شد! امتیاز تو: {state['score']} از {len(questions)}")
            status.config(text="برای بازی دوباره پنجره را ببند و دوباره بساز.")
            submit_btn.config(state="disabled"); next_btn.config(state="disabled")
        else: render()
    buttons = tk.Frame(win, bg=BG); buttons.pack(pady=10)
    submit_btn = _button(buttons, "ثبت پاسخ", submit); submit_btn.pack(side="right", padx=5)
    next_btn = _button(buttons, "سوال بعدی", next_q); next_btn.pack(side="right", padx=5)
    next_btn.config(state="disabled")
    render()


def game_reaction(root, description="بازی سرعت عمل"):
    win = _window(root, "بازی ساخته‌شده | سرعت عمل", "470x350")
    _label(win, description[:90], 11, ACCENT, True).pack(pady=(16, 8))
    status = _label(win, "روی شروع بزن؛ وقتی رنگ دکمه عوض شد سریع کلیک کن.", 11)
    status.pack(pady=15)
    target = tk.Button(win, text="شروع", font=("Tahoma", 16, "bold"), width=18, height=3,
                       bg="#263544", fg=FG, relief="flat")
    target.pack(pady=20)
    state = {"start": 0.0, "ready": False, "after": None}
    def arm():
        state["ready"] = False
        target.config(text="صبر کن...", bg="#8a5a18", state="disabled")
        delay = random.randint(1300, 3500)
        def ready():
            state["ready"] = True; state["start"] = time.perf_counter()
            target.config(text="حالا کلیک کن!", bg="#147d55", state="normal")
        state["after"] = win.after(delay, ready)
    def click():
        if not state["ready"]:
            if target["text"] == "شروع":
                arm()
            else:
                if state["after"]: win.after_cancel(state["after"])
                target.config(text="زود کلیک کردی! دوباره شروع کن.", bg="#8b3030", state="normal")
            return
        elapsed = (time.perf_counter() - state["start"]) * 1000
        state["ready"] = False
        target.config(text=f"{elapsed:.0f} میلی‌ثانیه! دوباره شروع کن.", bg="#263544")
    target.config(command=click)