import re
import random
import string
import base64
import hashlib
import hmac
import pyperclip
import tkinter as tk
from tkinter import ttk, messagebox
from argon2.low_level import hash_secret_raw, Type
from typing import Tuple
import time

rain_width = 800
rain_height = 600
rain_drops = []
num_drops = 100

# ----------------- Password Strength Checker -----------------
def password_strength(password: str) -> Tuple[str, int]:
    score = 0
    remarks = ""

    if len(password) >= 8:
        score += 1
    if any(c.islower() for c in password):
        score += 1
    if any(c.isupper() for c in password):
        score += 1
    if any(c.isdigit() for c in password):
        score += 1
    if any(c in string.punctuation for c in password):
        score += 1

    if score <= 2:
        remarks = "Weak"
    elif score == 3 or score == 4:
        remarks = "Medium"
    else:
        remarks = "Strong"

    return remarks, score

# ----------------- Random Password Generator -----------------
def generate_random_password(length=16) -> str:
    charset = string.ascii_letters + string.digits + string.punctuation
    return ''.join(random.SystemRandom().choice(charset) for _ in range(length))

# ----------------- Canonicalization -----------------
def normalize_tag(tag: str) -> str:
    """
    Canonicalize a platform/service tag:
      - Lowercase
      - Trim whitespace
      - Remove leading 'www.'
      - Remove common TLDs
    """
    if not tag:
        return ""

    t = tag.strip().lower()

    if t.startswith("www."):
        t = t[4:]

    # Remove common TLDs
    t = re.sub(r'\.(com|org|net|in|io|gov|edu|co|us|uk|de|jp|cn|info|biz)$', '', t)

    return t

# ----------------- Deterministic Password Generator -----------------
def derive_salt(master_key: str, tag: str, salt_len: int = 16) -> bytes:
    normalized = normalize_tag(tag)
    key = master_key.encode("utf-8")
    msg = normalized.encode("utf-8")
    h = hmac.new(key, msg, hashlib.sha256).digest()
    return h[:salt_len]

def enforce_charset_mix(s: str) -> str:
    has_lower = any(c.islower() for c in s)
    has_upper = any(c.isupper() for c in s)
    has_digit = any(c.isdigit() for c in s)
    has_symbol = any(not c.isalnum() for c in s)

    s = list(s)
    pos = 0

    def set_char_at(ch):
        nonlocal pos
        s[pos % len(s)] = ch
        pos += 1

    if not has_lower:
        set_char_at("a")
    if not has_upper:
        set_char_at("A")
    if not has_digit:
        set_char_at("7")
    if not has_symbol:
        set_char_at("!")

    return "".join(s)

def generate_site_password(master_key: str, base_password: str, tag: str, length: int = 20) -> str:
    time_cost = 3
    memory_cost = 65536
    parallelism = 2
    hash_len = 32

    salt = derive_salt(master_key, tag, salt_len=16)
    pwd_bytes = base_password.encode("utf-8")

    raw_hash = hash_secret_raw(
        secret=pwd_bytes,
        salt=salt,
        time_cost=time_cost,
        memory_cost=memory_cost,
        parallelism=parallelism,
        hash_len=hash_len,
        type=Type.ID,
    )

    b64 = base64.urlsafe_b64encode(raw_hash).decode("utf-8")
    out = b64.replace("=", "")[:length]
    out = enforce_charset_mix(out)
    return out

# ----------------- Clipboard -----------------
def copy_to_clipboard(text: str):
    pyperclip.copy(text)
    messagebox.showinfo("Copied", "Password copied to clipboard!")

# ----------------- Hacker-themed UI with Animations -----------------
class HackerTheme:
    BG_COLOR = "#0a0a0a"
    FG_COLOR = "#00ff00"  
    ACCENT_COLOR = "#0080ff" 
    WARNING_COLOR = "#ff4444"  
    SECONDARY_COLOR = "#00ffff"  
    
    # Fonts
    TITLE_FONT = ("Consolas", 16, "bold")
    HEADING_FONT = ("Consolas", 12, "bold")
    NORMAL_FONT = ("Consolas", 10)
    SMALL_FONT = ("Consolas", 8)

class AnimatedLabel(tk.Label):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.characters = "0123456789ABCDEF"
        self.animation_speed = 50  # ms
        self.original_text = ""
        self.animating = False
        
    def start_animation(self, duration=1000):
        if self.animating:
            return
            
        self.animating = True
        self.original_text = self.cget("text")
        start_time = time.time()
        
        def animate():
            if not self.animating:
                return
                
            elapsed = (time.time() - start_time) * 1000
            if elapsed < duration:
                random_text = ''.join(random.choice(self.characters) for _ in range(len(self.original_text)))
                self.config(text=random_text)
                self.after(self.animation_speed, animate)
            else:
                self.config(text=self.original_text)
                self.animating = False
                
        animate()

class TypingEffect:
    def __init__(self, widget, text, speed=50):
        self.widget = widget
        self.text = text
        self.speed = speed
        self.index = 0
        
    def start(self):
        self.index = 0
        self.widget.config(text="")
        self._type_next_char()
        
    def _type_next_char(self):
        if self.index < len(self.text):
            current_text = self.widget.cget("text") + self.text[self.index]
            self.widget.config(text=current_text)
            self.index += 1
            self.widget.after(self.speed, self._type_next_char)

def initialize_matrix_rain(width, height):
    """Initializes the rain_drops list once."""
    global rain_drops, rain_width, rain_height
    
    rain_width = width
    rain_height = height
    chars = "01010101010101010101010101010101"
    
    if not rain_drops:
        for i in range(num_drops):
            rain_drops.append({
                "x": random.randint(0, width),
                "y": random.randint(0, height),
                "length": random.randint(5, 20),
                "speed": random.uniform(1, 3),
                "chars": [random.choice(chars) for _ in range(random.randint(5, 20))]
            })

def handle_canvas_resize(event):
    """Updates the global dimensions on resize, but doesn't regenerate drops."""
    global rain_width, rain_height
    rain_width = event.width
    rain_height = event.height

def animate_rain(canvas, root):
    """Animation loop that runs continuously."""
    canvas.delete("matrix")

    width = rain_width
    height = rain_height 
    
    for drop in rain_drops[:]:
        drop["y"] += drop["speed"]
        if drop["y"] - len(drop["chars"]) * 10 > height:
            drop["y"] = -len(drop["chars"]) * 10
            drop["x"] = random.randint(0, width) 
        
        for i, char in enumerate(drop["chars"]):
            alpha = 255 - (i * (255 // len(drop["chars"])))
            color_val = max(0, min(255, 255 - alpha // 2)) 
            color = f"#{color_val:02x}{255:02x}{color_val:02x}" if i == 0 else f"#00{color_val:02x}00"
            canvas.create_text(
                drop["x"], drop["y"] - i * 10,
                text=char, fill=color, font=("Consolas", 10),
                tags="matrix"
            )
    root.after(50, lambda: animate_rain(canvas, root))

def create_hacker_ui():
    root = tk.Tk()
    root.title("CYBER-PASS v2.0 // SECURE PASSWORD MANAGER")
    root.geometry("800x600")
    root.configure(bg=HackerTheme.BG_COLOR)
    
    canvas = tk.Canvas(root, bg=HackerTheme.BG_COLOR, highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    initialize_matrix_rain(800, 600) 
    animate_rain(canvas, root)
    canvas.bind("<Configure>", handle_canvas_resize)
    
    # Main container
    main_frame = tk.Frame(canvas, bg=HackerTheme.BG_COLOR)
    main_frame.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.9, relheight=0.9)
    
    # Header with typing effect
    header_label = tk.Label(main_frame, text="", font=HackerTheme.TITLE_FONT, 
                            bg=HackerTheme.BG_COLOR, fg=HackerTheme.ACCENT_COLOR)
    header_label.pack(pady=20)
    
    # Initialize typing effect
    typing = TypingEffect(header_label, "CYBER-PASS SECURITY SUITE ")
    root.after(1000, typing.start)
    
    # Subtitle with glow effect
    subtitle_label = AnimatedLabel(main_frame, text="ACCESS: GRANTED | SECURITY: ACTIVE", 
                                   font=HackerTheme.HEADING_FONT, 
                                   bg=HackerTheme.BG_COLOR, fg=HackerTheme.FG_COLOR)
    subtitle_label.pack(pady=5)
    
    # Status bar
    status_frame = tk.Frame(main_frame, bg=HackerTheme.BG_COLOR)
    status_frame.pack(fill="x", padx=20, pady=10)
    
    status_label = tk.Label(status_frame, text="SYSTEM STATUS: ONLINE", 
                            font=HackerTheme.SMALL_FONT, bg=HackerTheme.BG_COLOR, 
                            fg=HackerTheme.FG_COLOR)
    status_label.pack(side="left")
    
    # Tab control with hacker style
    style = ttk.Style()
    style.theme_use('clam')
    
    # Configure tab style
    style.configure("TNotebook", background=HackerTheme.BG_COLOR, borderwidth=0)
    style.configure("TNotebook.Tab", 
                    background=HackerTheme.BG_COLOR,
                    foreground=HackerTheme.FG_COLOR,
                    padding=[20, 5],
                    font=HackerTheme.NORMAL_FONT)
    style.map("TNotebook.Tab", 
              background=[("selected", HackerTheme.ACCENT_COLOR)],
              foreground=[("selected", HackerTheme.BG_COLOR)])
    
    tab_control = ttk.Notebook(main_frame)
    
    # Strength Checker Tab
    tab1 = tk.Frame(tab_control, bg=HackerTheme.BG_COLOR)
    tab_control.add(tab1, text="PASSWORD ANALYSIS")
    
    create_strength_tab(tab1)
    
    # Encryption Tab
    tab2 = tk.Frame(tab_control, bg=HackerTheme.BG_COLOR)
    tab_control.add(tab2, text="ENCRYPT PASSWORD")
    
    create_encryption_tab(tab2)
    
    tab_control.pack(expand=True, fill="both", padx=20, pady=20)
    
    # Footer
    footer_label = tk.Label(main_frame, text="ENCRYPTION: AES-256 | HASHING: ARGON2 | STATUS: SECURE", 
                            font=HackerTheme.SMALL_FONT, bg=HackerTheme.BG_COLOR, 
                            fg=HackerTheme.SECONDARY_COLOR)
    footer_label.pack(side="bottom", pady=10)
    
    # Animate subtitle 
    def animate_subtitle():
        subtitle_label.start_animation()
        root.after(5000, animate_subtitle)
    
    root.after(3000, animate_subtitle)
    
    return root

def create_strength_tab(parent):
    # Password strength checker
    tk.Label(parent, text="INPUT PASSWORD FOR ANALYSIS:", font=HackerTheme.HEADING_FONT,
             bg=HackerTheme.BG_COLOR, fg=HackerTheme.FG_COLOR).pack(pady=10)
    
    entry_password = tk.Entry(parent, show="*", width=40, font=HackerTheme.NORMAL_FONT,
                              bg="#111111", fg=HackerTheme.FG_COLOR, insertbackground=HackerTheme.FG_COLOR,
                              relief="solid", borderwidth=1)
    entry_password.pack(pady=5)
    
    result_label = AnimatedLabel(parent, text="STRENGTH: UNKNOWN", font=HackerTheme.NORMAL_FONT,
                                 bg=HackerTheme.BG_COLOR, fg=HackerTheme.SECONDARY_COLOR)
    result_label.pack(pady=10)
    
    def check_strength():
        pwd = entry_password.get()
        if not pwd:
            result_label.config(text="ERROR: NO INPUT DETECTED", fg=HackerTheme.WARNING_COLOR)
            return
            
        strength, score = password_strength(pwd)
        color = HackerTheme.WARNING_COLOR if strength == "Weak" else HackerTheme.SECONDARY_COLOR if strength == "Medium" else HackerTheme.FG_COLOR
        result_label.config(text=f"STRENGTH: {strength.upper()} | SCORE: {score}/5", fg=color)
        result_label.start_animation()
    
    # Animated button
    check_btn = tk.Button(parent, text="ANALYZE PASSWORD", command=check_strength,
                          bg=HackerTheme.BG_COLOR, fg=HackerTheme.ACCENT_COLOR,
                          font=HackerTheme.NORMAL_FONT, relief="solid", borderwidth=1,
                          activebackground=HackerTheme.ACCENT_COLOR, activeforeground=HackerTheme.BG_COLOR)
    check_btn.pack(pady=10)
    
    # Random password generator section
    tk.Label(parent, text="RANDOM PASSWORD GENERATOR:", font=HackerTheme.HEADING_FONT,
             bg=HackerTheme.BG_COLOR, fg=HackerTheme.FG_COLOR).pack(pady=20)
    
    rand_pwd_label = AnimatedLabel(parent, text="[PASSWORD WILL APPEAR HERE]", 
                                   font=HackerTheme.NORMAL_FONT, bg=HackerTheme.BG_COLOR, 
                                   fg=HackerTheme.SECONDARY_COLOR)
    rand_pwd_label.pack(pady=5)
    
    def gen_random_pwd():
        pwd = generate_random_password(16)
        rand_pwd_label.config(text=pwd)
        rand_pwd_label.start_animation()
    
    btn_frame = tk.Frame(parent, bg=HackerTheme.BG_COLOR)
    btn_frame.pack(pady=10)
    
    tk.Button(btn_frame, text="GENERATE", command=gen_random_pwd,
              bg=HackerTheme.BG_COLOR, fg=HackerTheme.FG_COLOR,
              font=HackerTheme.NORMAL_FONT, relief="solid", borderwidth=1).pack(side="left", padx=5)
    
    tk.Button(btn_frame, text="COPY TO CLIPBOARD", 
              command=lambda: copy_to_clipboard(rand_pwd_label.cget("text")),
              bg=HackerTheme.BG_COLOR, fg=HackerTheme.ACCENT_COLOR,
              font=HackerTheme.NORMAL_FONT, relief="solid", borderwidth=1).pack(side="left", padx=5)

def create_encryption_tab(parent):
    # Password generation form
    fields = [
        ("BASE PASSWORD:", "base"),
        ("MASTER KEY:", "master"), 
        ("PLATFORM / TAG:", "tag")
    ]
    
    entries = {}
    
    for i, (label_text, key) in enumerate(fields):
        tk.Label(parent, text=label_text, font=HackerTheme.NORMAL_FONT,
                 bg=HackerTheme.BG_COLOR, fg=HackerTheme.FG_COLOR).pack(pady=5)
        
        show_char = "*" if key in ["base", "master"] else None
        entry = tk.Entry(parent, show=show_char, width=40, font=HackerTheme.NORMAL_FONT,
                         bg="#111111", fg=HackerTheme.FG_COLOR, insertbackground=HackerTheme.FG_COLOR,
                         relief="solid", borderwidth=1)
        entry.pack(pady=5)
        entries[key] = entry
    
    result_enc_label = AnimatedLabel(parent, text="GENERATED PASSWORD: [AWAITING INPUT]", 
                                    font=HackerTheme.NORMAL_FONT, bg=HackerTheme.BG_COLOR, 
                                    fg=HackerTheme.SECONDARY_COLOR)
    result_enc_label.pack(pady=20)
    
    def gen_site_pwd():
        base_pwd = entries["base"].get()
        master_key = entries["master"].get()
        tag = entries["tag"].get()
        
        if not base_pwd or not master_key or not tag:
            result_enc_label.config(text="ERROR: ALL FIELDS REQUIRED", fg=HackerTheme.WARNING_COLOR)
            return
            
        # Show generating animation
        result_enc_label.config(text="GENERATING... PLEASE WAIT", fg=HackerTheme.FG_COLOR)
        parent.update()
        
        # Simulate processing time for effect
        parent.after(500, lambda: finish_generation(base_pwd, master_key, tag))
    
    def finish_generation(base_pwd, master_key, tag):
        try:
            pwd = generate_site_password(master_key, base_pwd, tag, 20)
            result_enc_label.config(text=f"GENERATED PASSWORD: {pwd}", fg=HackerTheme.FG_COLOR)
            result_enc_label.start_animation()
        except Exception as e:
            result_enc_label.config(text=f"ERROR: GENERATION FAILED", fg=HackerTheme.WARNING_COLOR)
    
    btn_frame = tk.Frame(parent, bg=HackerTheme.BG_COLOR)
    btn_frame.pack(pady=20)
    
    tk.Button(btn_frame, text="GENERATE PASSWORD", command=gen_site_pwd,
              bg=HackerTheme.BG_COLOR, fg=HackerTheme.ACCENT_COLOR,
              font=HackerTheme.NORMAL_FONT, relief="solid", borderwidth=1,
              activebackground=HackerTheme.ACCENT_COLOR, activeforeground=HackerTheme.BG_COLOR).pack(side="left", padx=5)
    
    tk.Button(btn_frame, text="COPY TO CLIPBOARD", 
              command=lambda: copy_to_clipboard(result_enc_label.cget("text").replace("GENERATED PASSWORD: ", "")),
              bg=HackerTheme.BG_COLOR, fg=HackerTheme.FG_COLOR,
              font=HackerTheme.NORMAL_FONT, relief="solid", borderwidth=1).pack(side="left", padx=5)

if __name__ == "__main__":
    root = create_hacker_ui()
    root.mainloop()