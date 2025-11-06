# Assignment

## Setup `.env` file
* Create a `.env` file in root folder
* Create 3 variables in the files and save them
  ```
  CALENDLY_ACCESS_TOKEN=<YOUR-CALENDLY-ACCESS-TOKEN>
  CALENDLY_BASE_URL=https://api.calendly.com
  TIME_ZONE=Asia/Kolkata
  ```

## Installation Instructions
* Python 3+ version is required
* Take a pull from the main branch of this GitHub repo
* Create a virtual environment using the command
  ```
  python -m venv env
  ```
* Activate the virtual environment using the command (This command is for Windows PowerShell)
  ```
  ./env/Scripts/activate
  ```
* Install dependencies from `requirements.txt` using the command
  ```
  pip install -r requirements.txt
  ```
## Running the server
* To start the development server
  ```
  uvicorn main:app --reload --port 8000
  ```
## Testing
### Postman
CURLs for the APIs
* This API will return the available slots
  ```
  curl -X 'GET' \
    'http://127.0.0.1:8000/api/calendly/availability?appointment_type=Specialist%20Consultation&date=2025-11-07' \
    -H 'accept: application/json'
  ```
* This API will return the redirect URL to book an appointment
  ```
  curl -X 'POST' \
    'http://127.0.0.1:8000/api/calendly/book' \
    -H 'accept: application/json' \
    -H 'Content-Type: application/json' \
    -d '{
    "appointment_type": "Specialist Consultation",
    "patient_data": {
      "name": "Test user",
      "email": "test@gmail.com"
    }
  }'
  ```
### (Optional) Docs mode to test the APIs
Navigate to the docs webpage on Google Chrome
  ```
  http://localhost:8000/docs
  ```
* All the APIs are available there
* Expand the APIs tab
* Click on `Try it out`
* After filling the request body, click the `Execute` button

## Note
In free versions of Calendly, only one event(appointment) can be active at a time. Also `invitee` feature is reserved for the paid users, that's why the `booking` API will return a redirect link instead of directly inviting the user
