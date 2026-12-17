# FuelRoute - Fuel Cost Optimization API

## Project Overview

FuelRoute is a Django-based REST API designed to
calculate travel routes and recommend fuel stops
to minimize refueling costs across the United States.

The API accepts start and end locations and returns
route distance, travel duration, fuel requirements,
recommended fuel stops and estimated refueling cost.

## Features

- Route distance and duration calculation
- Fuel cost optimization
- Recommended fuel stops
- Fuel consumption estimation
- Route geometry coordinates
- REST API with JSON responses
- Automated API testing using Postman

## Technologies Used

- Python
- Django
- Django REST Framework
- Pandas
- NumPy
- SQLite
- Postman
- Git and GitHub

## Vehicle Specifications

- Maximum vehicle range: 500 miles
- Fuel efficiency: 10 miles per gallon
- Fuel tank capacity: 50 gallons

## Installation and Setup

### 1. Create a virtual environment

```bash
python -m venv venv
```

### 2. Activate the virtual environment (Windows)

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply database migrations

```bash
python manage.py migrate
```

### 5. Start the server

```bash
python manage.py runserver
```

## API Endpoint

Method: POST

URL:
http://127.0.0.1:8000/api/v1/optimize/

### Sample Request

```json
{
    "start_location": "New York, New York",
    "end_location": "Dallas, Texas"
}
```

### Sample Results

- API Status: Success
- Route Distance: 1548.8 miles
- Travel Duration: 28.41 hours
- Total Fuel Required: 156.69 gallons
- Total Fuel Purchased: 106.69 gallons
- Estimated Refueling Cost: $331.43
- Number of Fuel Stops: 5

## API Testing

The API was tested using Postman.

Test cases:

1. HTTP status code is 200
2. API status is success
3. Route distance is valid
4. Fuel cost is valid
5. Fuel stop count is correct
6. Fuel balance is correct

Test Results: 6/6 Passed for the sample request.

The exported Postman collection is included
in the project for API testing.

## Author

Vishva P
B.E. Computer Science and Engineering