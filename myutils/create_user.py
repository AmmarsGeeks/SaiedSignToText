from firebase_admin import auth
from .insert import insert

def create_user(fields, user_auth):
    if not user_auth.uid:
        raise Exception('User Auth not found!')
    
    filtered_values = {k: v for k, v in fields.items() if v is not None}
    
    try:
        created_user = insert(
            collection_name='Users',
            fields=filtered_values,
            custom_id=user_auth.uid
        )
        
        if not created_user:
            raise Exception('User not created!')
            
        return created_user
        
    except Exception as e:
        print(f"Error creating user: {str(e)}")
        raise e