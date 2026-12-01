# generate_example_dataset.py
# Generates an example dataset for the purpose of this project with specfic random variables.
import random
import csv
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42) # This makes the data reproducible.
""" 
- Generate 1500 appointments over a 6-month period.
- 6 fictional providers
- Four services
- new and returning clients
- completed, canceled , and no-show appointments
- realistic variations in fees and payments
- A few intentionally messy records to practice cleaning.

Goal Datasets:
- Raw Data (Appointments with realistic inconsistencies and errors that need to be cleaned)
- Clean Data (A validated dataset ready for analysis, reporting, and dashboards.)
"""


providers = [
    {"provider_id": "P001", "provider_name": "Provider 1", "specialty": "Anxiety"},
    {"provider_id": "P002", "provider_name": "Provider 2", "specialty": "Couples Therapy"},
    {"provider_id": "P003", "provider_name": "Provider 3", "specialty": "General Therapy"},
    {"provider_id": "P004", "provider_name": "Provider 4", "specialty": "Family Therapy"},
    {"provider_id": "P005", "provider_name": "Provider 5", "specialty": "Anxiety"},
    {"provider_id": "P006", "provider_name": "Provider 6", "specialty": "General Therapy"},
]

services = [
    {"service_type": "Individual Therapy", "standard_fee": 150, "standard_duration": 60},
    {"service_type": "Couples Therapy", "standard_fee": 200, "standard_duration": 60},
    {"service_type": "Family Therapy", "standard_fee": 180, "standard_duration": 60},
    {"service_type": "Consultation", "standard_fee": 75, "standard_duration": 30},
]


# Create a pool of fictional clients
clients = [f"C{number:05d}" for number in range(1, 301)]

# Appointment status options and probalilities
statuses = ["Completed", "canceled", "No-Show"]
status_weights = [0.82, 0.12, 0.06]

# Payment status options
payment_statuses = ["Paid", "Unpaid", "Partial"]
payment_weights = [0.85, 0.10, 0.05]

# Reporting period: Janurary through June 2026
start_date = datetime(2026, 1, 1)
end_date = datetime(2026, 6, 30)

# Calculate the number of days in our reporting period
date_range_days = (end_date - start_date).days

appointments = []


# Generate 1500 appoint records
for number in range(1, 1501):
    
    # Generate a random appointment date
    appointment_date = start_date + timedelta(
        days=random.randint(0, date_range_days)
    )
    
    # Select a random client
    client_id = random.choice(clients)
    
    # Select a random provider
    provider = random.choice(providers)
    
    # Select a random service
    service = random.choice(services)
    
    # Select appointment status based on our probabilities
    appointment_status = random.choices(
        statuses,
        weights=status_weights,
        k=1
    )[0]
    
    # Select payment status
    payment_status = random.choices(
        payment_statuses,
        weights=payment_weights,
        k=1
    )[0]
    
    
    # Determine appointment fee
    appointment_fee = service["standard_fee"]
    
    # Determine payment amount
    if payment_status == "Paid":
        payment_amount = appointment_fee
    elif payment_status == "Partial":
        payment_amount = round(appointment_fee * random.uniform(0.25, 0.75), 2)
    else:
        payment_amount = 0
    
    # Canceled and no-show appointments may have no payment
    if appointment_status != "Completed":
        payment_amount = 0
    
    # Create the appointment record
    appointment = {
        "appointment_id": f"A{number:05d}",
        "appointment_date": appointment_date.strftime("%Y-%m-%d"),
        "client_id": client_id,
        "provider_id": provider["provider_id"],
        "service_type": service["service_type"],
        "appointment_status": appointment_status,
        "appointment_duration": service["standard_duration"],
        "appointment_fee": appointment_fee,
        "payment_status": payment_status,
        "payment_amount": payment_amount,
    }
    
    appointments.append(appointment)

print(f"Generated {len(appointments)} appointments.")
###




# Find the root project folder
project_folder = Path(__file__).resolve().parent.parent

# Create the raw data folder
raw_data_folder = project_folder / "data" / "raw"
raw_data_folder.mkdir(parents=True, exist_ok=True)

# Function to save a list of dictionaries to a CSV file
def save_csv(filename, data):

    file_path = raw_data_folder / filename

    with open(file_path, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=data[0].keys()
        )

        writer.writeheader()
        writer.writerows(data)

    print(f"Saved: {file_path}")


# Save the reference datasets
save_csv("providers.csv", providers)
save_csv("services.csv", services)

# Create a separate copy of appointments for raw data manipulation
raw_appointments = [appointment.copy() for appointment in appointments]

# Introduce intentional data quality issues

# 1. Duplicate an appointment
raw_appointments.append(raw_appointments[100].copy())

# 2. Missing provider ID
raw_appointments[25]["provider_id"] = ""

# 3. Inconsistent appointment status
raw_appointments[50]["appointment_status"] = "completed"

# 4. Inconsistent date format
raw_appointments[75]["appointment_date"] = "01/15/2026"

# 5. Missing payment amount
raw_appointments[100]["payment_amount"] = ""

# Save the raw appointment dataset
save_csv("appointments.csv", raw_appointments)

print("\nData generation complete!")