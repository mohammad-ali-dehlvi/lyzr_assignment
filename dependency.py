import httpx
from config import CALENDLY_ACCESS_TOKEN, CALENDLY_BASE_URL

async def get_calendly_client():
    headers = {
        "Authorization": f"Bearer {CALENDLY_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    async with httpx.AsyncClient(base_url=CALENDLY_BASE_URL, headers=headers) as client:
        yield client