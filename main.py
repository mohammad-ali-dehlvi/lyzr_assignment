from datetime import datetime, timedelta, timezone
from typing import List
import httpx
from fastapi import FastAPI, Depends, HTTPException, Query
from config import CALENDLY_BASE_URL, TIME_ZONE
from dependency import get_calendly_client
from main_types import AppointmentType, AvailabilitySlot, AvailableTimeRange, BookingPaidRequest, BookingRequest, BookingResponse, EventTypeCollection
from utils import get_appointment_details, get_appointment_types, get_current_user_uri

app = FastAPI(title="Medical Appointment Schedule")

    
@app.get("/api/calendly/availability", response_model=AvailabilitySlot)
async def get_calendly_availability(
    appointment_type: AppointmentType = Query(description="Appoint type"),
    client: httpx.AsyncClient =Depends(get_calendly_client), 
    date: str = Query(description="Date of the appointment (format YYYY-MM-DD)"), 
    ):
    try:
        appointment_details = await get_appointment_details(client, appointment_type)

        if not appointment_details:
            raise HTTPException(status_code=500, detail=f"{appointment_type.value} is not valid")
        
        parse_date = datetime.strptime(date, "%Y-%m-%d")

        start_date = parse_date.isoformat()
        end_date = (parse_date.replace(day=parse_date.day + 1)).isoformat()

        params = {
            "event_type": f"{CALENDLY_BASE_URL}/event_types/{appointment_details.uid}",
            "start_time": start_date,
            "end_time": end_date
        }

        response = await client.get("/event_type_available_times", params=params)

        if response.status_code != 200:
            raise HTTPException(
                status_code=response.status_code,
                detail=f"Calendly API error: {response.text}"
            )
        
        availability_data = response.json()
        available_slots: List[AvailableTimeRange] = []
        
        for slot in availability_data["collection"]:
            start_time=datetime.fromisoformat(slot["start_time"].replace('Z', '+00:00'))
            end_time=start_time + timedelta(minutes=appointment_details.duration)
            available_slots.append(
                AvailableTimeRange(
                    start_time=start_time.isoformat(timespec="seconds"),
                    end_time=end_time.isoformat(timespec="seconds")
                )
            )
        
        return AvailabilitySlot(
            date=date,
            available_slots=available_slots
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
    

@app.post("/api/calendly/book", response_model=BookingResponse)
async def book_slot(request: BookingRequest, client: httpx.AsyncClient=Depends(get_calendly_client)):
    try:
        appointment_type = request.appointment_type
        appointment_details: EventTypeCollection = await get_appointment_details(client, appointment_type)

        if not appointment_details:
            raise HTTPException(status_code=500, detail=f"{appointment_type.value} is not valid")

        payload = {
            "max_event_count": 1,
            "owner": f"{CALENDLY_BASE_URL}/event_types/{appointment_details.uid}",
            "owner_type": "EventType"
        }

        response = await client.post("/scheduling_links", json=payload)

        print(response.json())

        data = response.json()

        booking_url = f"{data["resource"]["booking_url"]}?name={request.patient_data.name}&email={request.patient_data.email}"

        return BookingResponse(booking_url=booking_url)
    except Exception as e:
        print(str(e))
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")


@app.post("/api/calendly/book/paid", description="This will work only for paid calendly members")
async def book_slot(request: BookingPaidRequest, client: httpx.AsyncClient=Depends(get_calendly_client)):
    try:
        appointment_type = request.appointment_type
        appointment_details: EventTypeCollection = await get_appointment_details(client, appointment_type)

        if not appointment_details:
            raise HTTPException(status_code=500, detail=f"{appointment_type.value} is not valid")


        payload = {
            "event_type": f"{CALENDLY_BASE_URL}/event_types/{appointment_details.uid}",
            "start_time": request.start_time.replace(tzinfo=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "invitee": {
                "name": request.patient_data.name,
                "email": request.patient_data.email,
                "timezone": TIME_ZONE
            }
        }

        response = await client.post("/invitees", json=payload)
        # INFO: API is incomplete due to lack of paid version of calendly
        return response.json()
    except Exception as e:
        print(str(e))
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
