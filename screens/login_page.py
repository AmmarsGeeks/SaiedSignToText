import tkinter as tk
import requests
from firebase_admin import auth

class LoginPage(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="white")
        self.parent = parent
        self.create_widgets()
        
    def create_widgets(self):
        tk.Label(self, text="Login", font=("Helvetica", 20), bg="white").pack(pady=20)
        
        self.email = tk.StringVar()
        self.password = tk.StringVar()
        
        self.create_form_field("Email:", self.email)
        self.create_form_field("Password:", self.password, show="*")
        
        tk.Button(self, text="Login", command=self.login).pack(pady=20)
        tk.Button(self, text="Back", command=lambda: self.parent.show_frame("StartPage")).pack()
    
    def create_form_field(self, label, variable, show=None):
        tk.Label(self, text=label, bg="white").pack()
        entry = tk.Entry(self, textvariable=variable, show=show)
        entry.pack(pady=5)
        return entry
    
    def login(self):
        email = self.email.get().strip()
        password = self.password.get().strip()

        if not email or not password:
            self.parent.snackbar.show("Please enter both email and password")
            return
        
        try:
            API_KEY = "AIzaSyCfGE8wrbYav2bzdAEtkwqT5zUPx4HdM64"
            url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={API_KEY}"
            response = requests.post(url, json={
                "email": email,
                "password": password,
                "returnSecureToken": True
            })

            result = response.json()
            if 'error' in result:
                error_message = result['error']['message'].replace('_', ' ').capitalize()
                self.parent.snackbar.show(f"Login failed: {error_message}")
            else:
                # Optional: You could store idToken = result['idToken'] if needed
                user = auth.get_user_by_email(email)
                self.parent.snackbar.show("Login successful!")
                self.parent.login_success(user)

        except Exception as e:
            self.parent.snackbar.show(f"Unexpected error: {str(e)}")
