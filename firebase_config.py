import firebase_admin
from firebase_admin import credentials
from firebase_admin import firestore

# Initialize Firebase
def initialize_firebase():
    try:
        # Check if the default app is already initialized
        if not firebase_admin._apps:
            cred = credentials.Certificate("service-account-file.json")
            return firebase_admin.initialize_app(cred)
        else:
            print("Firebase is already initialized.")
    except (ValueError, FileNotFoundError) as e:
        raise Exception(f"Failed to initialize Firebase: {str(e)}")
