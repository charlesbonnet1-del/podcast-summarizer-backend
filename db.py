"""
Supabase client configuration for the Python worker.
"""
import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")

if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
    raise ValueError("Missing Supabase configuration. Check SUPABASE_URL and SUPABASE_SERVICE_KEY.")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)


def get_user_by_connection_code(code: str) -> dict | None:
    """Find a user by their 6-digit connection code."""
    result = supabase.table("users").select("*").eq("connection_code", code).execute()
    return result.data[0] if result.data else None


def get_user_by_telegram_id(telegram_chat_id: int) -> dict | None:
    """Find a user by their Telegram chat ID."""
    result = supabase.table("users").select("*").eq("telegram_chat_id", telegram_chat_id).execute()
    return result.data[0] if result.data else None


def link_telegram_to_user(user_id: str, telegram_chat_id: int) -> bool:
    """Link a Telegram chat ID to a user account."""
    try:
        supabase.table("users").update({
            "telegram_chat_id": telegram_chat_id
        }).eq("id", user_id).execute()
        return True
    except Exception as e:
        print(f"Error linking Telegram: {e}")
        return False


def add_to_content_queue(user_id: str, url: str, source_type: str, title: str = None) -> dict | None:
    """Add a new item to the content queue."""
    try:
        result = supabase.table("content_queue").insert({
            "user_id": user_id,
            "url": url,
            "source_type": source_type,
            "title": title,
            "status": "pending"
        }).execute()
        return result.data[0] if result.data else None
    except Exception as e:
        print(f"Error adding to queue: {e}")
        return None


def get_pending_content(user_id: str) -> list:
    """Get all pending content for a user."""
    result = supabase.table("content_queue").select("*").eq("user_id", user_id).eq("status", "pending").order("created_at").execute()
    return result.data or []


def update_content_status(content_id: str, status: str, processed_content: str = None, error_message: str = None) -> bool:
    """Update the status of a content queue item."""
    try:
        update_data = {"status": status}
        if processed_content:
            update_data["processed_content"] = processed_content
        if error_message:
            update_data["error_message"] = error_message
        
        supabase.table("content_queue").update(update_data).eq("id", content_id).execute()
        return True
    except Exception as e:
        print(f"Error updating content status: {e}")
        return False


def create_episode(user_id: str, title: str, summary_text: str, audio_url: str, audio_duration: int, sources: list) -> dict | None:
    """Create a new episode record."""
    try:
        result = supabase.table("episodes").insert({
            "user_id": user_id,
            "title": title,
            "summary_text": summary_text,
            "audio_url": audio_url,
            "audio_duration": audio_duration,
            "sources": sources
        }).execute()
        return result.data[0] if result.data else None
    except Exception as e:
        print(f"Error creating episode: {e}")
        return None


def upload_audio_file(user_id: str, file_path: str, filename: str) -> str | None:
    """Upload an audio file to Supabase Storage and return the public URL."""
    try:
        storage_path = f"{user_id}/{filename}"
        
        with open(file_path, "rb") as f:
            supabase.storage.from_("episodes").upload(
                storage_path,
                f,
                file_options={"content-type": "audio/mpeg"}
            )
        
        # Get public URL
        public_url = supabase.storage.from_("episodes").get_public_url(storage_path)
        return public_url
    except Exception as e:
        print(f"Error uploading audio: {e}")
        return None


def get_user_settings(user_id: str) -> dict | None:
    """Get user settings for episode generation."""
    result = supabase.table("users").select("default_duration, voice_id").eq("id", user_id).execute()
    return result.data[0] if result.data else None
