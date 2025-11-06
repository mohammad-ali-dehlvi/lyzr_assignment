

from typing import List
from fastapi import HTTPException
import httpx

from main_types import AppointmentType, EventTypeCollection


async def get_current_user_uri(client: httpx.AsyncClient) -> str:
    """Get the current user's URI"""
    response = await client.get("/users/me")
    if response.status_code != 200:
        raise HTTPException(status_code=500, detail="Failed to get user info")
    
    user_data = response.json()
    return user_data["resource"]["uri"]

async def get_appointment_types(client: httpx.AsyncClient) -> List[EventTypeCollection]:
    try:
        user_uri = await get_current_user_uri(client)
        response = await client.get("/event_types", params={"user": user_uri})
        
        if response.status_code != 200:
            raise HTTPException(
                status_code=response.status_code,
                detail=f"Calendly API error: {response.text}"
            )
        
        event_types = response.json()
        simplified_events = []
        
        for event in event_types["collection"]:
            simplified_events.append(EventTypeCollection(
                uid=event["uri"].split("/")[-1],
                uri=event["uri"],
                name=event["name"],
                duration=event["duration"],
                description=event.get("description", ""),
                scheduling_url=event["scheduling_url"]
            ))
        
        return simplified_events
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
    
async def get_appointment_details(client: httpx.AsyncClient, appointment_type: AppointmentType) -> EventTypeCollection | None:

    appointments = await get_appointment_types(client)

    for item in appointments:
        if item.name == appointment_type.value:
            return item

    return None