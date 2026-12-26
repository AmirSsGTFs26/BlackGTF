# -*- coding: utf-8 -*-
"""Black GTF Android edition - native touch UI built with Kivy."""
import ast
import json
import os
import random
import secrets
import string
import time
import traceback
from difflib import SequenceMatcher

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.utils import get_color_from_hex
from kivy.logger import Logger

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    def rtl(value):
        try:
            return get_display(arabic_reshaper.reshape(str(value)))
        except Exception:
            return str(value)
except Exception:
    def rtl(value):
        return str(value)

BG = "#101318"
PANEL = "#1A2029"
FG = "#EDF2F7"
MUTED = "#9AA7B5"
ACCENT = "#00D4E8"
BUTTON = "#263544"

def color(value):
    return get_color_from_hex(value)

def safe_calc(expression):
    allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant,
               ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv,
               ast.Mod, ast.Pow, ast.UAdd, ast.USub)
    tree = ast.parse(expression, mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, allowed):
            raise ValueError("عبارت نامعتبر است")
        if isinstance(node, ast.Constant) and (not isinstance(node.value, (int, float))):
            raise ValueError("فقط عدد مجاز است")
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            if not isinstance(node.right, ast.Constant) or not isinstance(node.right.value, (int, float)) or abs(node.right.value) > 8:
                raise ValueError("توان خیلی بزرگ است")
    result = eval(compile(tree, "<calculator>", "eval"), {"__builtins__": {}}, {})
    if abs(result) > 1e100:
        raise ValueError("نتیجه بیش از حد بزرگ است")
    return result

class BlackGTFApp(App):
    title = "Black GTF"

    def _build_ui(self):
        Window.clearcolor = color(BG)
        self.data_dir = self.user_data_dir
        self.memory_path = os.path.join(self.data_dir, "black_gtf_memory.json")
        self.history_path = os.path.join(self.data_dir, "black_gtf_history.json")
        self.todos_path = os.path.join(self.data_dir, "todos.json")
        self.notes_path = os.path.join(self.data_dir, "notes.json")
        self.memory = self.load_json(self.memory_path, self.default_memory())
        self.history = self.load_json(self.history_path, [])
        self.todos = self.load_json(self.todos_path, [])
        self.notes = self.load_json(self.notes_path, [])
        self.manager = ScreenManager(transition=FadeTransition())
        self.manager.add_widget(self.make_home())
        self.manager.add_widget(self.make_hub())
        self.manager.add_widget(self.make_settings())
        self.manager.add_widget(self.make_chat())
        return self.manager

    def build(self):
        """Build the UI safely and expose startup errors instead of silently exiting."""
        try:
            Logger.info("BlackGTF: beginning UI startup")
            root = self._build_ui()
            Logger.info("BlackGTF: UI startup completed")
            return root
        except Exception as exc:
            details = traceback.format_exc()
            Logger.exception("BlackGTF: startup failed")
            try:
                error_path = os.path.join(os.path.expanduser("~"), "blackgtf-startup-error.txt")
                with open(error_path, "w", encoding="utf-8") as report:
                    report.write(details)
            except Exception:
                Logger.exception("BlackGTF: could not save startup report")
            fallback = BoxLayout(orientation="vertical", padding=dp(18), spacing=dp(12))
            fallback.add_widget(Label(
                text="Black GTF نتوانست اجرا شود",
                color=color(ACCENT), font_size=sp(21), size_hint_y=None, height=dp(60)))
            fallback.add_widget(Label(
                text="خطا ثبت شد. لطفاً از گزارش خطا عکس بگیر یا آن را ارسال کن.\\n\\n" + str(exc),
                color=color(FG), font_size=sp(13), halign="left", valign="middle"))
            return fallback

    def default_memory(self):
        return {
            "سلام": ["سلام! اومدی کد بزنیم یا بازی کنیم؟", "سلام! خوش اومدی به Black GTF."],
            "درود": ["درود! چطور می‌تونم کمکت کنم؟"],
            "خوبی": ["خوبم، ممنون! تو چطوری؟"],
            "اسمت چیه": ["من Black GTF هستم؛ دستیار هوشمند آفلاین."],
            "کی هستی": ["من Black GTF هستم؛ دستیار فارسی و مجموعه‌ای از بازی‌ها و ابزارها."],
            "خداحافظ": ["خداحافظ! تا گفت‌وگوی بعدی."],
            "ممنون": ["خواهش می‌کنم!"],
            "پایتون چیه": ["پایتون یک زبان برنامه‌نویسی ساده و قدرتمند است."],
            "متغیر چیه": ["متغیر جایی برای نگهداری داده است.\nمثال:\nname = 'Ali'\nage = 15"],
            "تابع چیه": ["تابع یک بخش کد قابل استفاده مجدد است.\ndef greet(name):\n    return 'سلام ' + name"],
            "هوش مصنوعی چیه": ["هوش مصنوعی شاخه‌ای از علوم رایانه است که ساخت سامانه‌های هوشمند را بررسی می‌کند."],
            "دستور cd": ["دستور cd برای تغییر پوشه در خط فرمان استفاده می‌شود.\nمثال: cd Desktop"],
            "دستور dir": ["دستور dir فهرست فایل‌ها و پوشه‌ها را در ویندوز نشان می‌دهد."],
            "سنگ کاغذ قیچی": ["برای اجرای بازی سنگ، کاغذ، قیچی از بخش برنامه‌ها و بازی‌ها وارد شو."]
        }

    def load_json(self, path, fallback):
        try:
            with open(path, "r", encoding="utf-8") as file:
                return json.load(file)
        except Exception:
            return fallback

    def save_json(self, path, data):
        os.makedirs(self.data_dir, exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

    def label(self, text, size=16, color_hex=FG, height=None):
        w = Label(text=rtl(text), color=color(color_hex), font_size=sp(size),
                  halign="right", valign="middle", size_hint_y=None,
                  height=dp(height or max(42, size * 2.2)))
        w.bind(size=lambda obj, val: setattr(obj, "text_size", (val[0]-dp(12), None)))
        return w

    def button(self, text, callback, height=48):
        b = Button(text=rtl(text), size_hint_y=None, height=dp(height),
                   background_normal="", background_down="",
                   background_color=color(BUTTON), color=color(FG),
                   font_size=sp(15))
        b.bind(on_release=lambda *_: callback())
        return b

    def field(self, hint="", multiline=False, height=48):
        return TextInput(hint_text=rtl(hint), multiline=multiline,
                         size_hint_y=None, height=dp(height),
                         background_color=color(PANEL), foreground_color=color(FG),
                         cursor_color=color(ACCENT), hint_text_color=color(MUTED),
                         padding=[dp(12), dp(12)], font_size=sp(16))

    def base_screen(self, name, title):
        screen = Screen(name=name)
        root = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(10))
        head = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
        back = self.button("بازگشت", lambda: self.go("home"), 44)
        back.size_hint_x = None
        back.width = dp(88)
        head.add_widget(back)
        head.add_widget(self.label(title, 19, ACCENT))
        root.add_widget(head)
        screen.add_widget(root)
        return screen, root

    def go(self, name):
        self.manager.current = name

    def make_home(self):
        screen = Screen(name="home")
        root = BoxLayout(orientation="vertical", padding=dp(22), spacing=dp(16))
        root.add_widget(Label(text="BLACK GTF", color=color(ACCENT), bold=True, font_size=sp(32)))
        root.add_widget(self.label("نسخه اندروید | دستیار و مرکز بازی‌ها", 15, MUTED))
        root.add_widget(self.button("شروع گفت‌وگو", lambda: self.go("chat"), 58))
        root.add_widget(self.button("بازی‌ها و ابزارها", lambda: self.go("hub"), 58))
        root.add_widget(self.button("تنظیمات و اطلاعات", lambda: self.go("settings"), 52))
        root.add_widget(self.label("قابل استفاده بدون اینترنت؛ پاسخ‌های دستیار بر پایه حافظه داخلی هستند.", 12, MUTED, 70))
        screen.add_widget(root)
        return screen

    def make_hub(self):
        screen, root = self.base_screen("hub", "مرکز بازی‌ها و ابزارها")
        scroll = ScrollView()
        body = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
        body.bind(minimum_height=body.setter("height"))
        body.add_widget(self.label("بازی‌ها", 17, ACCENT))
        games = [("سنگ، کاغذ، قیچی", "rps"), ("حدس عدد", "guess"), ("تاس چهار نفره", "dice"),
                 ("بازی حافظه", "memory"), ("جفت‌پیدا کن", "pairs")]
        for title, key in games:
            body.add_widget(self.button(title, lambda k=key: self.open_tool(k)))
        body.add_widget(self.label("ابزارهای کاربردی", 17, ACCENT))
        tools = [("ماشین حساب", "calculator"), ("فهرست کارها", "todo"), ("تولید رمز", "password"),
                 ("تبدیل واحد", "converter"), ("کرونومتر", "stopwatch"), ("دفترچه یادداشت", "notes")]
        for title, key in tools:
            body.add_widget(self.button(title, lambda k=key: self.open_tool(k)))
        scroll.add_widget(body)
        root.add_widget(scroll)
        return screen

    def make_settings(self):
        screen, root = self.base_screen("settings", "تنظیمات")
        root.add_widget(self.label("Black GTF Android", 22, ACCENT))
        root.add_widget(self.label("نسخه اولیه اندروید\nحالت آفلاین\nگفت‌وگو و ابزارها روی دستگاه ذخیره می‌شوند.", 15))
        root.add_widget(self.button("پاک کردن تاریخچه گفت‌وگو", self.clear_history))
        root.add_widget(self.label("برای پاسخ‌های مبتنی بر اینترنت یا مدل هوش مصنوعی آنلاین، اتصال و سرویس جداگانه لازم است.", 12, MUTED, 90))
        return screen

    def clear_history(self):
        self.history = []
        self.save_json(self.history_path, self.history)
        self.notice("تاریخچه پاک شد.")

    def make_chat(self):
        screen, root = self.base_screen("chat", "گفت‌وگو با Black GTF")
        self.chat_log = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
        self.chat_log.bind(minimum_height=self.chat_log.setter("height"))
        scroll = ScrollView()
        scroll.add_widget(self.chat_log)
        root.add_widget(scroll)
        row = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(6))
        self.chat_input = self.field("پیامت را بنویس...")
        self.chat_input.multiline = False
        row.add_widget(self.chat_input)
        row.add_widget(self.button("ارسال", self.send_chat, 52))
        row.children[0].size_hint_x = 0.28
        root.add_widget(row)
        for item in self.history[-30:]:
            self.add_message(item.get("role", "assistant"), item.get("text", ""))
        if not self.history:
            self.add_message("assistant", "سلام! من Black GTF هستم. هر سوالی داری بنویس.")
        return screen

    def add_message(self, role, text):
        prefix = "تو: " if role == "user" else "Black GTF: "
        self.chat_log.add_widget(self.label(prefix + str(text), 14, ACCENT if role == "assistant" else FG, 72))

    def answer(self, message):
        text = " ".join(message.lower().replace("ي", "ی").replace("ك", "ک").replace("\u200c", " ").split())
        best_key, best_score = None, 0
        for key in self.memory:
            candidate = " ".join(key.lower().split())
            score = SequenceMatcher(None, text, candidate).ratio()
            a, b = set(text.split()), set(candidate.split())
            if a or b:
                score = max(score, len(a & b) / max(1, len(a | b)))
            if score > best_score:
                best_key, best_score = key, score
        if best_key and best_score >= 0.34:
            values = self.memory[best_key]
            return random.choice(values if isinstance(values, list) else [values])
        return "هنوز پاسخ مناسبی در حافظه آفلاینم ندارم. می‌تونی سوال رو ساده‌تر بنویسی یا از بخش بازی‌ها و ابزارها استفاده کنی."

    def send_chat(self):
        message = self.chat_input.text.strip()
        if not message:
            return
        self.chat_input.text = ""
        self.add_message("user", message)
        response = self.answer(message)
        self.add_message("assistant", response)
        self.history.extend([{"role": "user", "text": message}, {"role": "assistant", "text": response}])
        self.history = self.history[-300:]
        self.save_json(self.history_path, self.history)

    def notice(self, message):
        self.add_message("assistant", message) if hasattr(self, "chat_log") else None

    def open_tool(self, key):
        if "tool" in self.manager.screen_names:
            self.tool_screen = self.manager.get_screen("tool")
            self.tool_screen.clear_widgets()
        else:
            self.tool_screen = Screen(name="tool")
            self.manager.add_widget(self.tool_screen)
        self.tool_root = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(9))
        head = BoxLayout(size_hint_y=None, height=dp(48))
        head.add_widget(self.button("بازگشت به فهرست", lambda: self.go("hub"), 44))
        self.tool_root.add_widget(head)
        self.tool_root.add_widget(self.label(dict(rps="سنگ، کاغذ، قیچی", guess="حدس عدد", dice="تاس چهار نفره",
            memory="بازی حافظه", pairs="جفت‌پیدا کن", calculator="ماشین حساب", todo="فهرست کارها",
            password="تولید رمز", converter="تبدیل واحد", stopwatch="کرونومتر", notes="دفترچه یادداشت")[key], 19, ACCENT))
        self.tool_screen.add_widget(self.tool_root)
        self.manager.current = "tool"
        getattr(self, "tool_" + key)()

    def tool_rps(self):
        self.tool_root.add_widget(self.label("انتخابت را انجام بده.", 16))
        result = self.label("", 16, ACCENT); self.tool_root.add_widget(result)
        score = [0, 0]; score_label = self.label("تو: ۰ | Black GTF: ۰", 14); self.tool_root.add_widget(score_label)
        for choice in ("سنگ", "کاغذ", "قیچی"):
            def play(c=choice):
                cpu = random.choice(("سنگ", "کاغذ", "قیچی"))
                if c == cpu: msg = "مساوی!"
                elif (c, cpu) in (("سنگ","قیچی"),("کاغذ","سنگ"),("قیچی","کاغذ")):
                    score[0] += 1; msg = "بردی! انتخاب من: " + cpu
                else:
                    score[1] += 1; msg = "این دور من بردم. انتخاب من: " + cpu
                result.text = rtl(msg); score_label.text = rtl(f"تو: {score[0]} | Black GTF: {score[1]}")
            self.tool_root.add_widget(self.button(choice, play))

    def tool_guess(self):
        self.target = random.randint(1, 100); self.attempts = 0
        entry = self.field("عدد بین ۱ تا ۱۰۰"); self.tool_root.add_widget(entry)
        status = self.label("یک عدد حدس بزن.", 15); self.tool_root.add_widget(status)
        def check():
            try: n = int(entry.text)
            except ValueError: status.text = rtl("یک عدد صحیح وارد کن."); return
            self.attempts += 1
            status.text = rtl("بزرگ‌تر!" if n < self.target else "کوچک‌تر!" if n > self.target else f"آفرین! در {self.attempts} تلاش درست بود.")
        self.tool_root.add_widget(self.button("بررسی", check))
        def reset():
            self.target = random.randint(1,100); self.attempts = 0; entry.text = ""; status.text = rtl("بازی جدید شروع شد.")
        self.tool_root.add_widget(self.button("بازی جدید", reset))

    def tool_dice(self):
        result = self.label("برای چهار بازیکن تاس بینداز.", 16); self.tool_root.add_widget(result)
        def roll():
            vals = [random.randint(1,6) for _ in range(4)]; high = max(vals)
            winners = " و ".join(str(i+1) for i,v in enumerate(vals) if v == high)
            result.text = rtl(" | ".join(f"بازیکن {i+1}: {v}" for i,v in enumerate(vals)) + f"\nبرنده: بازیکن {winners}")
        self.tool_root.add_widget(self.button("انداختن تاس", roll))

    def tool_memory(self):
        self.sequence = []
        display = self.label("برای شروع دکمه را بزن.", 16); self.tool_root.add_widget(display)
        entry = self.field("اعداد را با فاصله وارد کن"); self.tool_root.add_widget(entry)
        def start():
            self.sequence = [str(x) for x in random.sample(range(1,10), 3)]
            display.text = rtl("  ".join(self.sequence))
            Clock.schedule_once(lambda dt: setattr(display, "text", rtl("حالا توالی را وارد کن.")), 2)
        def check():
            if entry.text.replace(",", " ").split() == self.sequence:
                display.text = rtl("درست بود! یک دور دیگر شروع کن.")
            else: display.text = rtl("این بار درست نبود؛ دوباره امتحان کن.")
        self.tool_root.add_widget(self.button("نمایش توالی", start))
        self.tool_root.add_widget(self.button("بررسی پاسخ", check))

    def tool_pairs(self):
        symbols = ["★","●","◆","♥","☀","♫","✿","▲"] * 2
        random.shuffle(symbols); opened=[]; matched=set(); moves=[0]
        info=self.label("حرکت‌ها: ۰",14); self.tool_root.add_widget(info)
        grid=BoxLayout(orientation="vertical", spacing=dp(5))
        self.tool_root.add_widget(grid)
        buttons=[]
        def refresh():
            for i,b in enumerate(buttons):
                b.text = symbols[i] if i in matched or i in opened else "؟"
                b.disabled = i in matched
        def flip(i):
            if i in matched or i in opened or len(opened)==2: return
            opened.append(i); refresh()
            if len(opened)==2:
                moves[0]+=1; info.text=rtl(f"حرکت‌ها: {moves[0]}")
                if symbols[opened[0]] == symbols[opened[1]]:
                    matched.update(opened); opened.clear(); refresh()
                    if len(matched)==16: info.text=rtl(f"تمام شد! {moves[0]} حرکت.")
                else:
                    def hide(dt):
                        opened.clear(); refresh()
                    Clock.schedule_once(hide, 0.8)
        for row in range(4):
            line=BoxLayout(spacing=dp(5))
            grid.add_widget(line)
            for col in range(4):
                i=row*4+col; b=self.button("؟", lambda n=i: flip(n), 62); line.add_widget(b); buttons.append(b)
        refresh()

    def tool_calculator(self):
        entry=self.field("مثلاً 12 * (3 + 2)"); self.tool_root.add_widget(entry)
        result=self.label("نتیجه اینجا نمایش داده می‌شود.",15); self.tool_root.add_widget(result)
        def calc():
            try: result.text=rtl(str(safe_calc(entry.text)))
            except Exception: result.text=rtl("عبارت نامعتبر است.")
        self.tool_root.add_widget(self.button("محاسبه",calc))

    def tool_todo(self):
        entry=self.field("کار جدید"); self.tool_root.add_widget(entry)
        listing=self.label("",13,FG,120); self.tool_root.add_widget(listing)
        def refresh(): listing.text=rtl("\n".join(f"{i+1}. {x}" for i,x in enumerate(self.todos)) or "فهرست خالی است.")
        def add():
            if entry.text.strip():
                self.todos.append(entry.text.strip()); self.save_json(self.todos_path,self.todos); entry.text=""; refresh()
        def clear():
            self.todos=[]; self.save_json(self.todos_path,self.todos); refresh()
        self.tool_root.add_widget(self.button("افزودن کار",add))
        self.tool_root.add_widget(self.button("پاک کردن فهرست",clear)); refresh()

    def tool_password(self):
        length=self.field("طول رمز (مثلاً 16)"); self.tool_root.add_widget(length)
        result=self.label("",15,ACCENT); self.tool_root.add_widget(result)
        def make():
            try: n=max(8,min(64,int(length.text or "16")))
            except ValueError: n=16
            alphabet=string.ascii_letters+string.digits+"!@#$%&*?"
            result.text=rtl("رمز: "+''.join(secrets.choice(alphabet) for _ in range(n)))
        self.tool_root.add_widget(self.button("ساخت رمز",make))

    def tool_converter(self):
        entry=self.field("مقدار بر حسب متر"); self.tool_root.add_widget(entry)
        result=self.label("تبدیل متر به کیلومتر و سانتی‌متر",14); self.tool_root.add_widget(result)
        def convert():
            try:
                n=float(entry.text); result.text=rtl(f"کیلومتر: {n/1000:g}\nسانتی‌متر: {n*100:g}")
            except ValueError: result.text=rtl("یک عدد وارد کن.")
        self.tool_root.add_widget(self.button("تبدیل",convert))

    def tool_stopwatch(self):
        elapsed=[0.0]; running=[False]; start=[0.0]
        display=self.label("00:00.0",28,ACCENT); self.tool_root.add_widget(display)
        def tick(dt):
            if running[0]:
                total=elapsed[0]+time.monotonic()-start[0]
                display.text=rtl(f"{int(total//60):02d}:{total%60:04.1f}")
        Clock.schedule_interval(tick,0.1)
        def toggle():
            if running[0]: elapsed[0]+=time.monotonic()-start[0]; running[0]=False
            else: start[0]=time.monotonic(); running[0]=True
        def reset():
            elapsed[0]=0; running[0]=False; display.text="00:00.0"
        self.tool_root.add_widget(self.button("شروع / توقف",toggle))
        self.tool_root.add_widget(self.button("صفر کردن",reset))

    def tool_notes(self):
        entry=self.field("یادداشت جدید",True,100); self.tool_root.add_widget(entry)
        listing=self.label("",13,FG,130); self.tool_root.add_widget(listing)
        def refresh(): listing.text=rtl("\n\n".join(self.notes[-10:]) or "هنوز یادداشتی نداری.")
        def save():
            if entry.text.strip():
                self.notes.append(entry.text.strip()); self.save_json(self.notes_path,self.notes); entry.text=""; refresh()
        self.tool_root.add_widget(self.button("ذخیره یادداشت",save)); refresh()

def sp(value):
    from kivy.metrics import sp as scale
    return scale(value)

if __name__ == "__main__":
    try:
        BlackGTFApp().run()
    except Exception:
        details = traceback.format_exc()
        try:
            error_path = os.path.join(os.path.expanduser("~"), "blackgtf-startup-error.txt")
            with open(error_path, "w", encoding="utf-8") as report:
                report.write(details)
        except Exception:
            pass
        Logger.exception("BlackGTF: fatal application error")
