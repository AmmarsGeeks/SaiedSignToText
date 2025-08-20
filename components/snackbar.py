import tkinter as tk

class Snackbar:
    def __init__(self, parent):
        self.parent = parent
        self.label = tk.Label(parent, bg="#4CAF50", fg="white")
        
    def show(self, text, duration=3000):
        self.label.config(text=text)
        self.label.place(relx=0.5, rely=0.95, anchor='center')
        self.label.after(duration, self.hide)
        
    def hide(self):
        self.label.place_forget()