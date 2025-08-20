import tkinter as tk
from tkinter import messagebox
from firebase_admin import auth
from firebase_admin.exceptions import FirebaseError
from myutils.create_user import create_user
from datetime import datetime
from PIL import Image, ImageTk

class SignupPage(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="white")
        self.parent = parent
        self.create_widgets()
        
    def create_widgets(self):
        # Logo at the top
        try:
            img = Image.open("assets/logo.png").resize((150, 150))
            self.logo = ImageTk.PhotoImage(img)
            logo_label = tk.Label(self, image=self.logo, bg="white")
            logo_label.pack(pady=10, anchor='center')
        except FileNotFoundError:
            pass
        
        # Title
        tk.Label(self, text="Sign Up", font=("Helvetica", 20), bg="white").pack(pady=10)
        
        # Form Frame
        form_frame = tk.Frame(self, bg="white")
        form_frame.pack(pady=10)
        
        self.fields = {
            "Full Name": tk.StringVar(),
            "Phone Number": tk.StringVar(),
            "Email": tk.StringVar(),
            "Password": tk.StringVar(),
            "Confirm Password": tk.StringVar()
        }
        
        # Create form fields with labels
        row = 0
        for label, var in self.fields.items():
            lbl = tk.Label(form_frame, text=label, bg="white", anchor='w')
            lbl.grid(row=row, column=0, sticky='ew', padx=10, pady=5)
            
            show = "*" if "Password" in label else None
            entry = tk.Entry(form_frame, textvariable=var, show=show, width=25)
            entry.grid(row=row, column=1, padx=10, pady=5)
            row += 1
        
        # Buttons
        btn_frame = tk.Frame(self, bg="white")
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Create Account", command=self.signup).pack(side='left', padx=10)
        tk.Button(btn_frame, text="Back", command=lambda: self.parent.show_frame("StartPage")).pack(side='left', padx=10)
        
    def signup(self):
        email = self.fields["Email"].get()
        password = self.fields["Password"].get()
        confirm_password = self.fields["Confirm Password"].get()
        
        if password != confirm_password:
            messagebox.showerror("Error", "Passwords don't match")
            return
            
        try:
            # Create auth user
            user = auth.create_user(
                email=email,
                password=password,
                display_name=self.fields["Full Name"].get()
            )
            
            # Create user document in Firestore
            user_data = {
                'full_name': self.fields["Full Name"].get(),
                'phone': self.fields["Phone Number"].get(),
                'email': email,
                'createdAt': datetime.now()
            }
            
            create_user(user_data, user)
            
            # Show success message
            # self.show_success("Account created successfully!")
            self.parent.snackbar.show("Your account was successfully created")
            self.parent.show_frame("StartPage")
            
        except FirebaseError as e:
            messagebox.showerror("Signup Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {str(e)}")
            
    def show_success(self, message):
        success_label = tk.Label(self, text=message, fg="green", bg="white")
        success_label.pack(pady=10)
        self.after(3000, success_label.destroy)