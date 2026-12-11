
from supabase import create_client
from app.core.config import SUPABASE_URL, SUPABASE_SECRET_KEY

if not SUPABASE_URL or not SUPABASE_SECRET_KEY:
    raise ValueError("Supabase credentials are missing!")

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_SECRET_KEY
)

print("Supabase backend client initialized!")
