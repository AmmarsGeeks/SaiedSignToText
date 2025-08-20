import tkinter as tk
from firebase_config import initialize_firebase
from screens.start_page import StartPage
from screens.login_page import LoginPage
from screens.signup_page import SignupPage
from components.snackbar import Snackbar
import subprocess


class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Saied App")
        self.geometry("400x700")
        self.configure(bg="white")
        self.snackbar = Snackbar(self)
        
        # Initialize Firebase
        try:
            initialize_firebase()

        except Exception as e:
            tk.messagebox.showerror("Firebase Error", str(e))
            self.destroy()
            return
        
        self.current_user = None
        self.frames = {}
        
        # Create all screens
        self.create_screens()
        self.show_frame("StartPage")
        
    def create_screens(self):
        for F in (StartPage, LoginPage, SignupPage):
            frame = F(self)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")
        
    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()
        
    def login_success(self, user):
        self.current_user = user
        self.snackbar.show("Login successful! Opening app...")
        self.after(1000, self.open_main_app)

    def open_main_app(self):
        self.destroy()
        subprocess.Popen(["python", "main.py", self.current_user.uid])


if __name__ == "__main__":
    app = MainApp()
    app.mainloop()