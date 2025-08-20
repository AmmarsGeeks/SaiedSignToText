import firebase_admin
from firebase_admin import credentials
from datetime import datetime

# Ensure Firebase is initialized
if not firebase_admin._apps:
    cred = credentials.Certificate("/Users/ammarhammouch/Desktop/CODING/AmmarsSolutions/Saied/Saied_ML/SignToText/service-account-file.json")
    firebase_admin.initialize_app(cred)

# Now you can safely use Firestore or Auth
from firebase_admin import firestore

# Your Firestore operations here
db = firestore.client()


def insert(collection_name, fields, custom_id=None):
    try:
        doc_ref = db.collection(collection_name)
        
        if custom_id:
            doc_ref = doc_ref.document(custom_id)
        else:
            doc_ref = doc_ref.document()
            
        id = doc_ref.id
        
        doc_data = {
            **fields,
            'id': id,
            'archived': fields.get('archived', False),
            'createdAt': fields.get('createdAt', datetime.now()),
            'date': fields.get('date', datetime.now())
        }
        
        doc_ref.set(doc_data)
        return doc_data
        
    except Exception as e:
        print(f"Error inserting document: {str(e)}")
        raise e