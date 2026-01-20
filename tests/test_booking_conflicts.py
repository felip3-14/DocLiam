from datetime import datetime, timedelta
from fastapi import HTTPException
from app.models import Appointment, AppointmentStatus
from app.services.booking import check_conflicts


def test_conflict_prevention(client, db, doctor, patient1, patient2):
    """Test that overlapping appointments raise HTTPException 409."""
    # Create first appointment
    start1 = datetime.utcnow() + timedelta(days=1)
    end1 = start1 + timedelta(hours=1)
    
    appointment1_data = {
        "doctor_id": doctor.id,
        "patient_id": patient1.id,
        "start_time": start1.isoformat(),
        "end_time": end1.isoformat()
    }
    
    response1 = client.post("/appointments", json=appointment1_data)
    assert response1.status_code == 201
    appointment1_id = response1.json()["id"]
    
    # Try to create overlapping appointment
    start2 = start1 + timedelta(minutes=30)  # Overlaps
    end2 = end1 + timedelta(minutes=30)
    
    appointment2_data = {
        "doctor_id": doctor.id,
        "patient_id": patient2.id,
        "start_time": start2.isoformat(),
        "end_time": end2.isoformat()
    }
    
    response2 = client.post("/appointments", json=appointment2_data)
    assert response2.status_code == 409
    assert "conflicts" in response2.json()["detail"].lower()
    
    # Verify first appointment still exists in list
    response3 = client.get("/appointments")
    assert response3.status_code == 200
    appointments = response3.json()
    assert any(apt["id"] == appointment1_id for apt in appointments)


def test_no_conflict_different_doctors(client, db, doctor, patient1, patient2):
    """Test that appointments with different doctors don't conflict."""
    # Create second doctor
    from app.models import Doctor
    doctor2 = Doctor(name="Dr. Test 2", specialty="Neurology")
    db.add(doctor2)
    db.commit()
    db.refresh(doctor2)
    
    start = datetime.utcnow() + timedelta(days=1)
    end = start + timedelta(hours=1)
    
    # Create appointment with doctor 1
    appointment1_data = {
        "doctor_id": doctor.id,
        "patient_id": patient1.id,
        "start_time": start.isoformat(),
        "end_time": end.isoformat()
    }
    response1 = client.post("/appointments", json=appointment1_data)
    assert response1.status_code == 201
    
    # Create overlapping appointment with doctor 2 (should work)
    appointment2_data = {
        "doctor_id": doctor2.id,
        "patient_id": patient2.id,
        "start_time": start.isoformat(),
        "end_time": end.isoformat()
    }
    response2 = client.post("/appointments", json=appointment2_data)
    assert response2.status_code == 201


def test_end_time_before_start_time(client, db, doctor, patient1):
    """Test that end_time before start_time raises 400."""
    start = datetime.utcnow() + timedelta(days=1)
    end = start - timedelta(hours=1)  # End before start
    
    appointment_data = {
        "doctor_id": doctor.id,
        "patient_id": patient1.id,
        "start_time": start.isoformat(),
        "end_time": end.isoformat()
    }
    
    response = client.post("/appointments", json=appointment_data)
    assert response.status_code == 400
