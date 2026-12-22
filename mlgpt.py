import json, os, threading, urllib.request, urllib.error, tkinter as tk
from tkinter import ttk, messagebox

APP_DIR = os.path.join(os.getenv("APPDATA") or os.path.expanduser("~"), "mlGPT")
SETTINGS = os.path.join(APP_DIR, "settings.json")
HISTORY = os.path.join(APP_DIR, "history.json")
API_URL = "https://api.openai.com/v1/responses"

def read_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f: return json.load(f)
    except Exception: return default

class App:
    def __init__(self, root):
        self.root = root
        root.title("mlGPT")
        root.geometry("940x700")
        root.minsize(650, 480)
        root.configure(bg="#101218")
        os.makedirs(APP_DIR, exist_ok=True)
        self.settings = read_json(SETTINGS, {"api_key": "", "model": "gpt-4.1-mini"})
        self.history = read_json(HISTORY, [])
        self.busy = False
        self.build_ui()
        self.render_history()

    def build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#101218")
        style.configure("TLabel", background="#101218", foreground="#e8eaf2", font=("Segoe UI", 10))
        style.configure("Head.TLabel", font=("Segoe UI Semibold", 22), foreground="#ffffff")
        style.configure("TButton", padding=9, background="#303747", foreground="#ffffff")
        style.map("TButton", background=[("active", "#46516a")])
        head = ttk.Frame(self.root, padding=(18, 14))
        head.pack(fill="x")
        ttk.Label(head, text="mlGPT", style="Head.TLabel").pack(side="left")
        ttk.Button(head, text="Настройки", command=self.settings_window).pack(side="right")
        ttk.Button(head, text="Новый чат", command=self.new_chat).pack(side="right", padx=8)
        self.chat = tk.Text(self.root, bg="#171b24", fg="#edf0f7", insertbackground="white",
            wrap="word", relief="flat", padx=18, pady=16, font=("Segoe UI", 11), state="disabled")
        self.chat.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        self.chat.tag_configure("user", foreground="#8bb8ff", spacing1=12, spacing3=4)
        self.chat.tag_configure("assistant", foreground="#edf0f7", spacing1=12, spacing3=10)
        bottom = ttk.Frame(self.root, padding=(16, 0, 16, 12))
        bottom.pack(fill="x")
        self.entry = tk.Text(bottom, height=3, bg="#222733", fg="white", insertbackground="white",
            wrap="word", relief="flat", padx=12, pady=10, font=("Segoe UI", 11))
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Control-Return>", lambda e: self.send())
        self.send_btn = ttk.Button(bottom, text="Отправить", command=self.send)
        self.send_btn.pack(side="left", padx=(10, 0))
        ttk.Label(self.root, text="Ctrl+Enter — отправить", foreground="#929bad").pack(anchor="w", padx=20, pady=(0, 8))

    def append(self, role, content):
        self.chat.configure(state="normal")
        tag = "user" if role == "user" else "assistant"
        self.chat.insert("end", ("Ты" if tag == "user" else "mlGPT") + "\n", tag)
        self.chat.insert("end", content.strip() + "\n\n", tag)
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def render_history(self):
        for x in self.history: self.append(x.get("role", "assistant"), x.get("content", ""))

    def save(self):
        with open(SETTINGS, "w", encoding="utf-8") as f: json.dump(self.settings, f, ensure_ascii=False, indent=2)
        with open(HISTORY, "w", encoding="utf-8") as f: json.dump(self.history, f, ensure_ascii=False, indent=2)

    def settings_window(self):
        w = tk.Toplevel(self.root); w.title("Настройки mlGPT"); w.configure(bg="#101218")
        w.resizable(False, False); w.transient(self.root); w.grab_set()
        f = ttk.Frame(w, padding=18); f.pack(fill="both", expand=True)
        ttk.Label(f, text="API-ключ OpenAI").pack(anchor="w")
        key = tk.StringVar(value=self.settings.get("api_key", ""))
        ttk.Entry(f, textvariable=key, width=58, show="•").pack(fill="x", pady=(5, 12))
        ttk.Label(f, text="Модель").pack(anchor="w")
        model = tk.StringVar(value=self.settings.get("model", "gpt-4.1-mini"))
        ttk.Entry(f, textvariable=model, width=58).pack(fill="x", pady=(5, 12))
        ttk.Label(f, text="Ключ хранится локально на компьютере. Не передавай его другим.",
                  wraplength=420).pack(anchor="w", pady=(0, 12))
        def save_settings():
            self.settings.update(api_key=key.get().strip(), model=model.get().strip() or "gpt-4.1-mini")
            self.save(); w.destroy()
            messagebox.showinfo("mlGPT", "Настройки сохранены.")
        ttk.Button(f, text="Сохранить", command=save_settings).pack(anchor="e")

    def new_chat(self):
        self.history = []; self.save()
        self.chat.configure(state="normal"); self.chat.delete("1.0", "end"); self.chat.configure(state="disabled")

    def send(self):
        if self.busy: return
        prompt = self.entry.get("1.0", "end").strip()
        if not prompt: return
        key = self.settings.get("api_key", "")
        if not key:
            messagebox.showinfo("Нужна настройка", "Открой «Настройки» и добавь API-ключ, чтобы включить ответы ИИ.")
            self.settings_window(); return
        self.entry.delete("1.0", "end")
        self.history.append({"role":"user", "content":prompt}); self.append("user", prompt); self.save()
        self.busy = True; self.send_btn.configure(state="disabled", text="Думаю…")
        threading.Thread(target=self.request, args=(prompt, key, self.settings.get("model","gpt-4.1-mini")), daemon=True).start()

    def request(self, prompt, key, model):
        try:
            body = json.dumps({"model":model, "input":prompt}).encode("utf-8")
            req = urllib.request.Request(API_URL, data=body, headers={
                "Authorization":"Bearer "+key, "Content-Type":"application/json"})
            with urllib.request.urlopen(req, timeout=90) as r: data = json.loads(r.read().decode("utf-8"))
            answer = data.get("output_text")
            if not answer:
                parts = []
                for item in data.get("output", []):
                    for c in item.get("content", []):
                        if c.get("type") == "output_text": parts.append(c.get("text",""))
                answer = "\n".join(parts) or "Модель не вернула текстовый ответ."
        except urllib.error.HTTPError as e:
            try: detail = e.read().decode("utf-8")[:1000]
            except Exception: detail = str(e)
            answer = "Ошибка API: " + detail
        except Exception as e: answer = "Не удалось подключиться: " + str(e)
        self.root.after(0, self.finish, answer)

    def finish(self, answer):
        self.history.append({"role":"assistant", "content":answer}); self.append("assistant", answer); self.save()
        self.busy = False; self.send_btn.configure(state="normal", text="Отправить")

if __name__ == "__main__":
    App(tk.Tk()).root.mainloop()
