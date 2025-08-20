import tkinter as tk
from PIL import Image, ImageTk
from arabic_reshaper import reshape
from bidi.algorithm import get_display

class StartPage(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="white")
        self.parent = parent
        self.create_widgets()
        
    def create_widgets(self):
        # Arabic text handling
        title_text = get_display(reshape("Welcome To Saied"))
        subtitle_text = get_display(reshape("Making Sign Language Communication Easier"))
        
        # Title and Subtitle
        tk.Label(self, text=title_text, font=("Helvetica", 24), bg="white").pack(pady=20)
        tk.Label(self, text=subtitle_text, font=("Helvetica", 14), bg="white").pack(pady=10)
        
        # Logo
        self.load_logo()
        
        # Buttons
        btn_frame = tk.Frame(self, bg="white")
        btn_frame.pack(pady=30)
        
        tk.Button(btn_frame, text="Create New Account", width=20,
                command=lambda: self.parent.show_frame("SignupPage")).pack(pady=10)
        tk.Button(btn_frame, text="Login", width=20,
                command=lambda: self.parent.show_frame("LoginPage")).pack(pady=10)
    
    def load_logo(self):
        try:
            img = Image.open("assets/logo.png").resize((200, 200))
            self.logo = ImageTk.PhotoImage(img)
            tk.Label(self, image=self.logo, bg="white").pack(pady=20)
        except FileNotFoundError:
            pass