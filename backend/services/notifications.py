import os
import firebase_admin
from firebase_admin import credentials, messaging
from db.database import get_supabase_client

FIREBASE_CRED_PATH = os.getenv("FIREBASE_CREDENTIALS_PATH", "./service-account.json")

def initialize_firebase():
    """
    Initializes the Firebase Admin SDK if not already initialized.
    """
    if not firebase_admin._apps:
        try:
            cred = credentials.Certificate(FIREBASE_CRED_PATH)
            firebase_admin.initialize_app(cred)
        except Exception as e:
            print(f"Error initializing Firebase Admin SDK: {e}")

def send_push_notification(user_id: str, title: str, body: str):
    """
    Sends a push notification to a user using Firebase Cloud Messaging.
    """
    initialize_firebase()
    
    # 1. Fetch user FCM token from Supabase
    supabase = get_supabase_client()
    try:
        res = supabase.table("users").select("fcm_token").eq("id", user_id).execute()
        if not res.data or len(res.data) == 0:
            print(f"No user found for {user_id}")
            return
            
        user_fcm_token = res.data[0].get("fcm_token")
        if not user_fcm_token:
            print(f"No FCM token registered for user {user_id}")
            return
            
        print(f"Attempting to send notification to {user_id}: {title} - {body}")
        
        message = messaging.Message(
            notification=messaging.Notification(
                title=title,
                body=body
            ),
            token=user_fcm_token
        )
        response = messaging.send(message)
        print(f"Successfully sent push notification: {response}")
        return response
    except Exception as e:
        print(f"Error sending push notification: {e}")
