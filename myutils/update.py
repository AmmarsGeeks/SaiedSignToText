from datetime import datetime
from firebase_admin import firestore
import firebase_admin

app = firebase_admin.get_app()  # Get the default app

db = firestore.client(app)

def update(collection_name, doc_id, new_values, merge=True):
    try:
        doc_ref = db.collection(collection_name).document(doc_id)
        
        update_data = {
            **new_values,
            'updatedAt': datetime.now()
        }
        
        if merge:
            doc_ref.update(update_data)
        else:
            doc_ref.set(update_data, merge=merge)
            
        return True
        
    except Exception as e:
        print(f"Error updating document: {str(e)}")
        raise e