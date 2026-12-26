import tkinter as tk
from tkinter import scrolledtext, messagebox, simpledialog, filedialog
import json
import os
import re
import random
from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

from mini_apps import detect_app, open_app, open_hub

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

MEMORY_FILE = "black_gtf_memory.json"
HISTORY_FILE = "black_gtf_history.json"
SIMILARITY_THRESHOLD = 0.32
SHOW_CONFIDENCE = True

SUSPICIOUS_EXTENSIONS = {
    '.exe', '.bat', '.cmd', '.vbs', '.js', '.scr', '.pif', '.com',
    '.dll', '.sys', '.msi', '.ps1', '.jar', '.wsf'
}

# حافظه با مترادف‌های بیشتر برای فهم بهتر
default_memory = {
    # احوال‌پرسی با روش‌های مختلف
    "سلام": ["سلام! اومدی کد بزنیم یا سیستم چک کنیم؟", "سلام رفیق، آماده‌ام."],
    "درود": ["سلام! اومدی کد بزنیم یا سیستم چک کنیم؟"],
    "سلام خوبی": ["سلام، خوبم. تو چطوری؟"],
    "خوبی": ["خوبم، تا وقتی باگ ندیدم.", "عالی‌ام. تو چطوری؟"],
    "حالت چطوره": ["خوبم، ممنون. تو چطوری؟"],
    "چطوری": ["خوبم. تو چطوری؟"],
    "اسمت چیه": ["من Black GTF ام."],
    "اسم شما چیه": ["من Black GTF ام."],
    "کی هستی": ["من Black GTF هستم، چت‌بات برنامه‌نویسی."],
    "خداحافظ": ["خداحافظ! مواظب فایل‌هات باش.", "بای."],
    "بای": ["خداحافظ!"],
    "ممنون": ["خواهش می‌کنم.", "قابلی نداشت."],
    "مرسی": ["خواهش می‌کنم."],
    "تشکر": ["خواهش می‌کنم."],

    # پایتون - با جملات مختلف
    "متغیر چیه": ["متغیر جایی برای ذخیره داده‌ست.\n\nمثال:\nname = \"Ali\"\nage = 25\nprint(name, age)"],
    "متغیر در پایتون": ["متغیر جایی برای ذخیره داده‌ست.\n\nمثال:\nname = \"Ali\"\nage = 25\nprint(name, age)"],
    "تابع چیه": ["تابع یه بلوک کد قابل استفاده‌مجدد هست.\n\nمثال:\ndef greet(name):\n    return f\"سلام {name}\"\n\nprint(greet(\"علی\"))"],
    "تابع در پایتون": ["تابع یه بلوک کد قابل استفاده‌مجدد هست.\n\nمثال:\ndef greet(name):\n    return f\"سلام {name}\"\n\nprint(greet(\"علی\"))"],
    "حلقه for": ["مثال حلقه for:\n\nfor i in range(5):\n    print(i)"],
    "حلقه فور": ["مثال حلقه for:\n\nfor i in range(5):\n    print(i)"],
    "لیست چیه": ["لیست مجموعه‌ای مرتب و قابل تغییره.\n\nمثال:\nnumbers = [10, 20, 30]\nnumbers.append(40)\nprint(numbers)"],
    "لیست در پایتون": ["لیست مجموعه‌ای مرتب و قابل تغییره.\n\nمثال:\nnumbers = [10, 20, 30]\nnumbers.append(40)\nprint(numbers)"],
    "دیکشنری چیه": ["دیکشنری جفت کلید و مقداره.\n\nمثال:\nperson = {\"name\": \"Ali\", \"age\": 25}\nprint(person[\"name\"])"],
    "دیکشنری در پایتون": ["دیکشنری جفت کلید و مقداره.\n\nمثال:\nperson = {\"name\": \"Ali\", \"age\": 25}\nprint(person[\"name\"])"],
    "کلاس چیه": ["مثال کلاس:\n\nclass Person:\n    def __init__(self, name):\n        self.name = name\n\n    def say_hello(self):\n        print(f\"سلام، من {self.name} هستم\")\n\np = Person(\"علی\")\np.say_hello()"],
    "کلاس در پایتون": ["مثال کلاس:\n\nclass Person:\n    def __init__(self, name):\n        self.name = name\n\n    def say_hello(self):\n        print(f\"سلام، من {self.name} هستم\")\n\np = Person(\"علی\")\np.say_hello()"],

    "کد سنگ کاغذ قیچی": [
"""کد کامل سنگ کاغذ قیچی:

import random

choices = [\"سنگ\", \"کاغذ\", \"قیچی\"]
user = input(\"انتخاب تو (سنگ/کاغذ/قیچی): \")
computer = random.choice(choices)

print(f\"کامپیوتر: {computer}\")

if user == computer:
    print(\"مساوی!\")
elif (user == \"سنگ\" and computer == \"قیچی\") or \\
     (user == \"کاغذ\" and computer == \"سنگ\") or \\
     (user == \"قیچی\" and computer == \"کاغذ\"):
    print(\"تو بردی!\")
else:
    print(\"کامپیوتر برد!\")"""
    ],
    "سنگ کاغذ قیچی": [
"""کد کامل سنگ کاغذ قیچی:

import random

choices = [\"سنگ\", \"کاغذ\", \"قیچی\"]
user = input(\"انتخاب تو (سنگ/کاغذ/قیچی): \")
computer = random.choice(choices)

print(f\"کامپیوتر: {computer}\")

if user == computer:
    print(\"مساوی!\")
elif (user == \"سنگ\" and computer == \"قیچی\") or \\
     (user == \"کاغذ\" and computer == \"سنگ\") or \\
     (user == \"قیچی\" and computer == \"کاغذ\"):
    print(\"تو بردی!\")
else:
    print(\"کامپیوتر برد!\")"""
    ],
    "کد حدس عدد": [
"""کد کامل بازی حدس عدد:

import random

number = random.randint(1, 100)
attempts = 0

print(\"یه عدد بین ۱ تا ۱۰۰ حدس بزن\")

while True:
    guess = int(input(\"حدس تو: \"))
    attempts += 1

    if guess < number:
        print(\"بزرگ‌تر!\")
    elif guess > number:
        print(\"کوچک‌تر!\")
    else:
        print(f\"آفرین! درست بود. تعداد تلاش: {attempts}\")
        break"""
    ],
    "بازی حدس عدد": [
"""کد کامل بازی حدس عدد:

import random

number = random.randint(1, 100)
attempts = 0

print(\"یه عدد بین ۱ تا ۱۰۰ حدس بزن\")

while True:
    guess = int(input(\"حدس تو: \"))
    attempts += 1

    if guess < number:
        print(\"بزرگ‌تر!\")
    elif guess > number:
        print(\"کوچک‌تر!\")
    else:
        print(f\"آفرین! درست بود. تعداد تلاش: {attempts}\")
        break"""
    ],
    "کار با json": [
"""کد کار با JSON:

import json

data = {\"name\": \"Ali\", \"age\": 25}

with open(\"data.json\", \"w\", encoding=\"utf-8\") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

with open(\"data.json\", \"r\", encoding=\"utf-8\") as f:
    loaded = json.load(f)
    print(loaded)"""
    ],
    "json در پایتون": [
"""کد کار با JSON:

import json

data = {\"name\": \"Ali\", \"age\": 25}

with open(\"data.json\", \"w\", encoding=\"utf-8\") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

with open(\"data.json\", \"r\", encoding=\"utf-8\") as f:
    loaded = json.load(f)
    print(loaded)"""
    ],

    "پایتون چیه": ["پایتون یه زبان ساده و قدرتمنده که تو هوش مصنوعی زیاد ازش استفاده می‌شه."],
    "در مورد پایتون بگو": ["پایتون یه زبان ساده و قدرتمنده که تو هوش مصنوعی زیاد ازش استفاده می‌شه."],
    "هوش مصنوعی چیه": ["هوش مصنوعی یعنی ساختن سیستم‌هایی که کارای هوشمندانه انجام بدن."],
    "ai چیه": ["هوش مصنوعی یعنی ساختن سیستم‌هایی که کارای هوشمندانه انجام بدن."],

    # CMD با مترادف
    "دستور dir": ["دستور dir محتویات پوشه فعلی رو نشون می‌ده.\n\nمثال:\ndir\ndir /w\ndir *.txt"],
    "چطور فایل‌ها رو ببینم": ["دستور dir محتویات پوشه فعلی رو نشون می‌ده.\n\nمثال:\ndir\ndir /w"],
    "دستور cd": ["دستور cd برای تغییر پوشه استفاده می‌شه.\n\nمثال:\ncd Desktop\ncd ..\ncd C:\\Users"],
    "عوض کردن پوشه": ["دستور cd برای تغییر پوشه استفاده می‌شه.\n\nمثال:\ncd Desktop\ncd .."],
    "دستور mkdir": ["دستور mkdir یک پوشه جدید می‌سازه.\n\nمثال:\nmkdir NewFolder"],
    "ساخت پوشه": ["دستور mkdir یک پوشه جدید می‌سازه.\n\nمثال:\nmkdir NewFolder"],
    "دستور copy": ["دستور copy برای کپی فایل استفاده می‌شه.\n\nمثال:\ncopy file.txt D:\\Backup\\"],
    "کپی فایل": ["دستور copy برای کپی فایل استفاده می‌شه.\n\nمثال:\ncopy file.txt D:\\Backup\\"],
    "دستور del": ["دستور del فایل رو پاک می‌کنه.\n\nمثال:\ndel file.txt"],
    "پاک کردن فایل": ["دستور del فایل رو پاک می‌کنه.\n\nمثال:\ndel file.txt"],
    "دستور ipconfig": ["دستور ipconfig اطلاعات شبکه و آی‌پی رو نشون می‌ده.\n\nمثال:\nipconfig\nipconfig /all"],
    "آی پی من چنده": ["دستور ipconfig اطلاعات شبکه و آی‌پی رو نشون می‌ده.\n\nمثال:\nipconfig /all"],
    "دستور cls": ["دستور cls صفحه CMD رو پاک می‌کنه."],
    "پاک کردن صفحه cmd": ["دستور cls صفحه CMD رو پاک می‌کنه."],
    "دستور ping": ["دستور ping برای تست ارتباط با یک آدرس استفاده می‌شه.\n\nمثال:\nping google.com"],
    "تست اینترنت": ["دستور ping برای تست ارتباط با یک آدرس استفاده می‌شه.\n\nمثال:\nping google.com"],
}

def normalize_persian(text: str) -> str:
    if not text:
        return ""
    text = text.strip().lower()

    # یکسان‌سازی حروف
    text = text.replace("ي", "ی").replace("ك", "ک")
    text = text.replace("ۀ", "ه").replace("ة", "ه")
    text = text.replace("ؤ", "و").replace("إ", "ا").replace("أ", "ا").replace("آ", "ا")
    text = text.replace("ء", "")

    # حذف اعراب
    text = re.sub(r'[\u064B-\u065F\u0670]', '', text)

    # حذف علائم
    text = re.sub(r'[^\w\s\u0600-\u06FF]', ' ', text)

    # حذف حروف اضافه رایج برای تمرکز روی کلمات اصلی
    stop_words = {"رو", "را", "به", "از", "در", "با", "که", "این", "اون", "یه", "یک", "هم", "دیگه", "چی", "چیست"}
    words = text.split()
    words = [w for w in words if w not in stop_words and len(w) > 1]
    text = " ".join(words)

    text = re.sub(r'\s+', ' ', text).strip()
    return text

def load_memory():
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for k, v in data.items():
                    if isinstance(v, str):
                        data[k] = [v]
                return data
        except Exception:
            return default_memory.copy()
    return default_memory.copy()

def save_memory(memory):
    with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_history(history):
    with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

def get_best_response(user_input: str, memory: dict):
    if not memory:
        return None, 0.0, []

    normalized_input = normalize_persian(user_input)
    if not normalized_input:
        return None, 0.0, []

    questions = list(memory.keys())
    normalized_questions = [normalize_persian(q) for q in questions]

    try:
        # ترکیب دو روش برای فهم بهتر
        vectorizer_char = TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 4))
        vectorizer_word = TfidfVectorizer(analyzer='word', ngram_range=(1, 2))

        vectors_char = vectorizer_char.fit_transform(normalized_questions + [normalized_input])
        vectors_word = vectorizer_word.fit_transform(normalized_questions + [normalized_input])

        sim_char = cosine_similarity(vectors_char[-1], vectors_char[:-1]).flatten()
        sim_word = cosine_similarity(vectors_word[-1], vectors_word[:-1]).flatten()

        # میانگین وزن‌دار
        similarities = (sim_char * 0.55) + (sim_word * 0.45)

        best_idx = int(np.argmax(similarities))
        best_score = float(similarities[best_idx])

        # پیشنهادهای نزدیک
        top_indices = similarities.argsort()[-4:][::-1]
        suggestions = [questions[i] for i in top_indices if similarities[i] > 0.18 and i != best_idx][:3]

        if best_score < SIMILARITY_THRESHOLD:
            return None, best_score, suggestions

        return random.choice(memory[questions[best_idx]]), best_score, suggestions
    except Exception:
        return None, 0.0, []

def format_size(size_bytes):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"

class BlackGTFApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Black GTF | فهم بهتر مکالمه")
        self.root.geometry("820x860")
        self.root.configure(bg="#0f0f0f")
        self.root.minsize(620, 660)

        self.memory = load_memory()
        self.history = load_history()
        self.create_menu()

        header = tk.Frame(root, bg="#1a1a1a", height=52)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        tk.Label(header, text="Black GTF", font=("Tahoma", 13, "bold"),
                 bg="#1a1a1a", fg="#00e5ff").pack(side=tk.LEFT, padx=16, pady=12)
        tk.Label(header, text="فهم مکالمه بهبود یافته", font=("Tahoma", 9),
                 bg="#1a1a1a", fg="#777").pack(side=tk.LEFT, pady=14)

        chat_frame = tk.Frame(root, bg="#0f0f0f")
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(8, 4))

        self.chat_area = scrolledtext.ScrolledText(
            chat_frame, wrap=tk.WORD, font=("Tahoma", 11),
            bg="#161616", fg="#e0e0e0", insertbackground="#00e5ff",
            relief=tk.FLAT, padx=14, pady=12,
            highlightthickness=1, highlightbackground="#2a2a2a"
        )
        self.chat_area.pack(fill=tk.BOTH, expand=True)

        self.chat_area.tag_config("user", foreground="#82b1ff")
        self.chat_area.tag_config("bot", foreground="#69f0ae")
        self.chat_area.tag_config("system", foreground="#ffd54f")
        self.chat_area.tag_config("info", foreground="#78909c")
        self.chat_area.tag_config("warning", foreground="#ff8a65")

        self.chat_area.insert(tk.END, "Black GTF: سلام! فهم مکالمه‌م بهتر شده.\n", "bot")
        self.chat_area.insert(tk.END, "سعی کن طبیعی حرف بزنی، بهتر متوجه می‌شم.\n\n", "info")

        if not PSUTIL_AVAILABLE or not PIL_AVAILABLE:
            missing = []
            if not PSUTIL_AVAILABLE: missing.append("psutil")
            if not PIL_AVAILABLE: missing.append("pillow")
            self.chat_area.insert(tk.END, f"برای امکانات کامل:\npip install {' '.join(missing)}\n\n", "warning")

        bottom = tk.Frame(root, bg="#0f0f0f")
        bottom.pack(fill=tk.X, padx=12, pady=(4, 14))

        entry_container = tk.Frame(bottom, bg="#1e1e1e", highlightbackground="#333", highlightthickness=1)
        entry_container.pack(fill=tk.X)

        self.user_entry = tk.Entry(
            entry_container, font=("Tahoma", 12),
            bg="#1e1e1e", fg="#ffffff", insertbackground="#00e5ff",
            relief=tk.FLAT, borderwidth=0
        )
        self.user_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=11, padx=(14, 8))
        self.user_entry.bind("<Return>", self.send_message)
        self.user_entry.focus()

        send_btn = tk.Button(
            entry_container, text="ارسال", command=self.send_message,
            bg="#00bcd4", fg="#000", font=("Tahoma", 10, "bold"),
            relief=tk.FLAT, padx=22, cursor="hand2",
            activebackground="#00e5ff"
        )
        send_btn.pack(side=tk.RIGHT, padx=(0, 6), pady=5)

        self.root.protocol("WM_DELETE_WINDOW", self.save_and_close)

    def create_menu(self):
        menubar = tk.Menu(self.root, bg="#1e1e1e", fg="white", activebackground="#333")

        apps_menu = tk.Menu(menubar, tearoff=0, bg="#1e1e1e", fg="white")
        apps_menu.add_command(label="مرکز بازی‌ها و ابزارها", command=lambda: open_hub(self.root))
        apps_menu.add_command(label="ساخت بازی با توضیح متنی", command=lambda: open_app(self.root, "builder"))
        apps_menu.add_separator()
        apps_menu.add_command(label="سنگ، کاغذ، قیچی", command=lambda: open_app(self.root, "rps"))
        apps_menu.add_command(label="حدس عدد", command=lambda: open_app(self.root, "guess"))
        apps_menu.add_command(label="تاس چهار نفره", command=lambda: open_app(self.root, "dice"))
        apps_menu.add_command(label="حافظه", command=lambda: open_app(self.root, "memory"))
        apps_menu.add_command(label="جفت‌پیدا کن", command=lambda: open_app(self.root, "pairs"))
        apps_menu.add_separator()
        apps_menu.add_command(label="ماشین حساب", command=lambda: open_app(self.root, "calculator"))
        apps_menu.add_command(label="فهرست کارها", command=lambda: open_app(self.root, "todo"))
        apps_menu.add_command(label="تولید رمز", command=lambda: open_app(self.root, "password"))
        apps_menu.add_command(label="تبدیل واحد", command=lambda: open_app(self.root, "converter"))
        apps_menu.add_command(label="کرونومتر", command=lambda: open_app(self.root, "stopwatch"))
        apps_menu.add_command(label="دفترچه یادداشت", command=lambda: open_app(self.root, "notes"))
        menubar.add_cascade(label="بازی‌ها و ابزارها", menu=apps_menu)

        memory_menu = tk.Menu(menubar, tearoff=0, bg="#1e1e1e", fg="white")
        memory_menu.add_command(label="نمایش دانش", command=self.show_memory)
        memory_menu.add_command(label="جستجو در حافظه", command=self.search_memory)
        memory_menu.add_separator()
        memory_menu.add_command(label="حذف یک مورد", command=self.delete_item)
        memory_menu.add_command(label="پاک کردن کل حافظه", command=self.clear_memory)
        menubar.add_cascade(label="حافظه", menu=memory_menu)

        system_menu = tk.Menu(menubar, tearoff=0, bg="#1e1e1e", fg="white")
        system_menu.add_command(label="وضعیت حافظه (رم)", command=self.show_ram)
        system_menu.add_separator()
        system_menu.add_command(label="لیست فایل‌های یک پوشه", command=self.list_folder)
        system_menu.add_command(label="اطلاعات یک فایل", command=self.file_info)
        system_menu.add_command(label="اسکن ساده پوشه", command=self.simple_scan)
        menubar.add_cascade(label="ابزار سیستم", menu=system_menu)

        image_menu = tk.Menu(menubar, tearoff=0, bg="#1e1e1e", fg="white")
        image_menu.add_command(label="باز کردن و نمایش تصویر", command=self.open_image)
        menubar.add_cascade(label="تصویر", menu=image_menu)

        history_menu = tk.Menu(menubar, tearoff=0, bg="#1e1e1e", fg="white")
        history_menu.add_command(label="نمایش تاریخچه", command=self.show_history)
        history_menu.add_command(label="پاک کردن تاریخچه", command=self.clear_history)
        menubar.add_cascade(label="تاریخچه", menu=history_menu)

        help_menu = tk.Menu(menubar, tearoff=0, bg="#1e1e1e", fg="white")
        help_menu.add_command(label="راهنما", command=self.show_help)
        menubar.add_cascade(label="کمک", menu=help_menu)

        self.root.config(menu=menubar)

    def show_ram(self):
        if not messagebox.askyesno("تأیید", "اجازه می‌دهی وضعیت رم خوانده شود؟"):
            return
        if not PSUTIL_AVAILABLE:
            messagebox.showwarning("خطا", "psutil نصب نیست.\npip install psutil")
            return
        mem = psutil.virtual_memory()
        text = (f"وضعیت رم:\n\nکل: {format_size(mem.total)}\n"
                f"استفاده‌شده: {format_size(mem.used)} ({mem.percent}%)\n"
                f"آزاد: {format_size(mem.available)}")
        self.add_message(text, "bot")
        messagebox.showinfo("رم", text)

    def list_folder(self):
        if not messagebox.askyesno("تأیید", "اجازه می‌دهی محتویات پوشه لیست شود؟"):
            return
        folder = filedialog.askdirectory(title="پوشه را انتخاب کن")
        if not folder:
            return
        try:
            items = os.listdir(folder)
            lines = [f"محتویات:\n{folder}\n"]
            for name in sorted(items)[:100]:
                path = os.path.join(folder, name)
                if os.path.isdir(path):
                    lines.append(f"📁 {name}")
                else:
                    lines.append(f"📄 {name} ({format_size(os.path.getsize(path))})")
            if len(items) > 100:
                lines.append(f"\n... و {len(items)-100} مورد دیگر")
            self.add_message("\n".join(lines), "bot")
        except Exception as e:
            messagebox.showerror("خطا", str(e))

    def file_info(self):
        if not messagebox.askyesno("تأیید", "اجازه می‌دهی اطلاعات فایل خوانده شود؟"):
            return
        path = filedialog.askopenfilename(title="فایل را انتخاب کن")
        if not path:
            return
        try:
            stat = os.stat(path)
            info = (f"اطلاعات فایل:\n\nمسیر: {path}\nحجم: {format_size(stat.st_size)}\n"
                    f"تاریخ ایجاد: {datetime.fromtimestamp(stat.st_ctime)}\n"
                    f"آخرین تغییر: {datetime.fromtimestamp(stat.st_mtime)}")
            self.add_message(info, "bot")
            messagebox.showinfo("اطلاعات فایل", info)
        except Exception as e:
            messagebox.showerror("خطا", str(e))

    def simple_scan(self):
        if not messagebox.askyesno("تأیید", "اجازه می‌دهی پوشه اسکن شود؟\n(آنتی‌ویروس واقعی نیست)"):
            return
        folder = filedialog.askdirectory(title="پوشه برای اسکن")
        if not folder:
            return
        suspicious = []
        total = 0
        try:
            for root, dirs, files in os.walk(folder):
                for name in files:
                    total += 1
                    ext = os.path.splitext(name)[1].lower()
                    if ext in SUSPICIOUS_EXTENSIONS:
                        full = os.path.join(root, name)
                        suspicious.append(f"{name} ({format_size(os.path.getsize(full))})\n   {full}")
                    if total > 4000:
                        break
                if total > 4000:
                    break
            if not suspicious:
                msg = f"اسکن تمام شد.\nتعداد فایل: {total}\nهیچ فایل مشکوکی پیدا نشد."
            else:
                msg = f"اسکن تمام شد.\nتعداد فایل: {total}\n\nموارد مشکوک:\n\n" + "\n\n".join(suspicious[:25])
                if len(suspicious) > 25:
                    msg += f"\n\n... و {len(suspicious)-25} مورد دیگر"
            self.add_message(msg, "bot")
            messagebox.showinfo("نتیجه اسکن", msg)
        except Exception as e:
            messagebox.showerror("خطا", str(e))

    def open_image(self):
        if not messagebox.askyesno("تأیید", "اجازه می‌دهی تصویر باز شود؟"):
            return
        if not PIL_AVAILABLE:
            messagebox.showwarning("خطا", "pillow نصب نیست.\npip install pillow")
            return
        path = filedialog.askopenfilename(
            title="تصویر را انتخاب کن",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.gif *.webp")]
        )
        if not path:
            return
        try:
            img = Image.open(path)
            info = (f"اطلاعات تصویر:\n\nمسیر: {path}\nفرمت: {img.format}\n"
                    f"ابعاد: {img.width} × {img.height}\nحالت رنگ: {img.mode}\n"
                    f"حجم: {format_size(os.path.getsize(path))}")
            self.add_message(info, "bot")

            win = tk.Toplevel(self.root)
            win.title("نمایش تصویر")
            win.configure(bg="#1a1a1a")
            img.thumbnail((900, 700), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            label = tk.Label(win, image=photo, bg="#1a1a1a")
            label.image = photo
            label.pack(padx=10, pady=10)
            tk.Label(win, text=info, bg="#1a1a1a", fg="#ccc", font=("Tahoma", 9), justify="left").pack(pady=(0, 10))
        except Exception as e:
            messagebox.showerror("خطا", str(e))

    def show_memory(self):
        if not self.memory:
            messagebox.showinfo("حافظه", "حافظه خالیه.")
            return
        win = tk.Toplevel(self.root)
        win.title("دانش فعلی")
        win.geometry("520x460")
        win.configure(bg="#1a1a1a")
        text = scrolledtext.ScrolledText(win, font=("Tahoma", 10), bg="#161616", fg="#ddd", padx=10, pady=10)
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text.insert(tk.END, f"تعداد موضوعات: {len(self.memory)}\n\n")
        for i, q in enumerate(self.memory.keys(), 1):
            text.insert(tk.END, f"{i}. {q}\n")
        text.config(state=tk.DISABLED)

    def search_memory(self):
        query = simpledialog.askstring("جستجو", "چی رو می‌خوای پیدا کنی؟")
        if not query:
            return
        norm_q = normalize_persian(query)
        results = [q for q in self.memory if norm_q in normalize_persian(q)]
        if not results:
            messagebox.showinfo("نتیجه", "چیزی پیدا نشد.")
            return
        messagebox.showinfo("نتایج", "\n".join(f"• {q}" for q in results[:25]))

    def delete_item(self):
        key = simpledialog.askstring("حذف", "کدوم سوال حذف بشه؟")
        if not key:
            return
        norm_key = normalize_persian(key)
        found = next((q for q in self.memory if normalize_persian(q) == norm_key), None)
        if found:
            del self.memory[found]
            save_memory(self.memory)
            messagebox.showinfo("حذف شد", f"«{found}» حذف شد.")
        else:
            messagebox.showwarning("پیدا نشد", "چنین موردی نیست.")

    def clear_memory(self):
        if messagebox.askyesno("تأیید", "کل حافظه پاک بشه؟"):
            self.memory = {}
            save_memory(self.memory)
            self.add_message("حافظه پاک شد.", "system")

    def show_history(self):
        if not self.history:
            messagebox.showinfo("تاریخچه", "تاریخچه‌ای نیست.")
            return
        win = tk.Toplevel(self.root)
        win.title("تاریخچه")
        win.geometry("520x400")
        win.configure(bg="#1a1a1a")
        text = scrolledtext.ScrolledText(win, font=("Tahoma", 10), bg="#161616", fg="#ddd", padx=10, pady=10)
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        for item in self.history[-40:]:
            role = "شما" if item["role"] == "user" else "Black GTF"
            text.insert(tk.END, f"[{item['time']}] {role}:\n{item['text']}\n\n")
        text.config(state=tk.DISABLED)

    def clear_history(self):
        if messagebox.askyesno("تأیید", "تاریخچه پاک بشه؟"):
            self.history = []
            save_history(self.history)

    def show_help(self):
        messagebox.showinfo("راهنما",
            "فهم مکالمه بهتر شده.\n"
            "سعی کن طبیعی حرف بزنی.\n\n"
            "منوها:\n"
            "• حافظه\n• ابزار سیستم\n• تصویر\n• تاریخچه\n\n"
            "یاد دادن:\nیادبگیر سوال=جواب")

    def add_message(self, text, tag="bot"):
        self.chat_area.insert(tk.END, text + "\n", tag)
        self.chat_area.see(tk.END)

    def send_message(self, event=None):
        user_text = self.user_entry.get().strip()
        if not user_text:
            return
        self.user_entry.delete(0, tk.END)
        self.add_message(f"شما: {user_text}", "user")

        self.history.append({
            "role": "user", "text": user_text,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

        if normalize_persian(user_text) in ["خروج", "exit", "bye", "خداحافظ"]:
            self.save_and_close()
            return

        if user_text.startswith("یادبگیر ") or user_text.startswith("یاد بگیر "):
            content = user_text.split(" ", 1)[1] if " " in user_text else ""
            if "=" not in content:
                self.add_message("فرمت: یادبگیر سوال=جواب", "system")
                return
            try:
                q, a = map(str.strip, content.split("=", 1))
                if not q or not a:
                    raise ValueError
                norm_q = normalize_persian(q)
                existing = next((k for k in self.memory if normalize_persian(k) == norm_q), None)
                if existing:
                    if a not in self.memory[existing]:
                        self.memory[existing].append(a)
                        self.add_message("اضافه شد.", "system")
                    else:
                        self.add_message("از قبل وجود داشت.", "system")
                else:
                    self.memory[q] = [a]
                    self.add_message(f"یاد گرفتم: {q}", "system")
                save_memory(self.memory)
            except Exception:
                self.add_message("فرمت اشتباهه.", "system")
            return

        app_key = detect_app(user_text)
        if app_key:
            open_app(self.root, app_key)
            app_titles = {
                "hub": "مرکز بازی‌ها و ابزارها", "rps": "سنگ، کاغذ، قیچی",
                "guess": "حدس عدد", "dice": "تاس چهار نفره", "memory": "بازی حافظه",
                "pairs": "جفت‌پیدا کن", "calculator": "ماشین حساب", "todo": "فهرست کارها",
                "password": "تولید رمز عبور", "converter": "تبدیل واحد",
                "stopwatch": "کرونومتر", "notes": "دفترچه یادداشت"
            }
            confirmation = f"درخواستت رو فهمیدم؛ {app_titles.get(app_key, 'برنامه')} باز شد."
            self.add_message(f"Black GTF: {confirmation}", "bot")
            self.history.append({"role": "bot", "text": confirmation, "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
            save_history(self.history)
            return

        response, score, suggestions = get_best_response(user_text, self.memory)

        if response:
            conf = f"  ({score*100:.0f}%)" if SHOW_CONFIDENCE else ""
            self.add_message(f"Black GTF: {response}{conf}", "bot")
            self.history.append({"role": "bot", "text": response, "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
        else:
            msg = "اینو دقیق متوجه نشدم."
            if suggestions:
                msg += "\n\nشاید منظورت یکی از اینا بوده:\n" + "\n".join(f"• {s}" for s in suggestions)
            msg += "\n\nاگر می‌خوای یادم بدی:\nیادبگیر سوال=جواب"
            self.add_message(msg, "bot")
            self.history.append({"role": "bot", "text": "نمی‌دانم", "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})

        save_history(self.history)

    def save_and_close(self):
        save_memory(self.memory)
        save_history(self.history)
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = BlackGTFApp(root)
    root.mainloop()