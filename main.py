from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from models import Doctor, Slot, Token, Priority, TokenStatus
from storage import storage
from engine import engine
import uuid

app = FastAPI(title="OPD Token Allocation Engine", version="1.0.0")

# Request Models
class TokenRequest(BaseModel):
    patient_name: str
    priority: Priority
    doctor_id: str
    slot_id: str

class EmergencyRequest(BaseModel):
    patient_name: str
    doctor_id: str
    slot_id: str

class DoctorCreate(BaseModel):
    doctor_id: str
    name: str
    specialization: str

class SlotCreate(BaseModel):
    slot_id: str
    doctor_id: str
    start_time: str
    end_time: str
    max_capacity: int

# Root endpoint
@app.get("/")
def health_check():
    return {
        "status": "OPD Token Engine Running",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "tokens": "/tokens",
            "slots": "/slots",
            "doctors": "/doctors"
        }
    }

@app.get("/health")
def detailed_health():
    return {
        "status": "healthy",
        "doctors": len(storage.get_all_doctors()),
        "slots": len(storage.get_all_slots()),
        "tokens": len(storage.get_all_tokens()),
        "waitlist": len(storage.get_waitlist())
    }

# Setup endpoints (for simulation)
@app.post("/setup/doctors")
def setup_doctors(doctors: List[DoctorCreate]):
    """Setup doctors (for simulation)"""
    for doc_data in doctors:
        doctor = Doctor(doc_data.doctor_id, doc_data.name, doc_data.specialization)
        storage.add_doctor(doctor)
    return {"message": f"Added {len(doctors)} doctors", "count": len(storage.get_all_doctors())}

@app.post("/setup/slots")
def setup_slots(slots: List[SlotCreate]):
    """Setup slots (for simulation)"""
    for slot_data in slots:
        slot = Slot(
            slot_data.slot_id,
            slot_data.doctor_id,
            slot_data.start_time,
            slot_data.end_time,
            slot_data.max_capacity
        )
        storage.add_slot(slot)
    return {"message": f"Added {len(slots)} slots", "count": len(storage.get_all_slots())}

@app.post("/setup/reset")
def reset_storage():
    """Reset all data (for simulation)"""
    storage.doctors = {}
    storage.slots = {}
    storage.tokens = {}
    storage.waitlist = []
    return {"message": "Storage reset complete"}

# Doctor endpoints
@app.get("/doctors")
def get_all_doctors():
    doctors = storage.get_all_doctors()
    return {"doctors": [d.to_dict() for d in doctors]}

@app.get("/doctors/{doctor_id}")
def get_doctor(doctor_id: str):
    doctor = storage.get_doctor(doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return {"doctor": doctor.to_dict()}

# Slot endpoints
@app.get("/slots")
def get_all_slots():
    slots = storage.get_all_slots()
    return {"slots": [s.to_dict() for s in slots]}

@app.get("/slots/{slot_id}")
def get_slot_status(slot_id: str):
    slot = storage.get_slot(slot_id)
    if not slot:
        raise HTTPException(status_code=404, detail="Slot not found")
    
    tokens = storage.get_tokens_by_slot(slot_id)
    
    return {
        "slot": slot.to_dict(),
        "tokens": [t.to_dict() for t in tokens],
        "waitlist": [t.to_dict() for t in storage.get_waitlist()]
    }

@app.get("/doctors/{doctor_id}/slots")
def get_doctor_slots(doctor_id: str):
    doctor = storage.get_doctor(doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    slots = storage.get_slots_by_doctor(doctor_id)
    return {"doctor": doctor.to_dict(), "slots": [s.to_dict() for s in slots]}

# Token endpoints
@app.post("/tokens")
def create_token(request: TokenRequest):
    # Validate doctor exists
    doctor = storage.get_doctor(request.doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    # Validate slot exists
    slot = storage.get_slot(request.slot_id)
    if not slot:
        raise HTTPException(status_code=404, detail="Slot not found")
    
    # Create token
    token = Token(
        token_id=f"T{str(uuid.uuid4())[:8].upper()}",
        patient_name=request.patient_name,
        priority=request.priority,
        doctor_id=request.doctor_id,
        slot_id=request.slot_id
    )
    
    # Allocate token
    success, message, displaced = engine.allocate_token(token)
    
    response = {
        "success": success,
        "message": message,
        "token": token.to_dict()
    }
    
    if displaced:
        response["displaced_token"] = displaced.to_dict()
    
    return response

@app.post("/tokens/emergency")
def create_emergency_token(request: EmergencyRequest):
    # Validate doctor exists
    doctor = storage.get_doctor(request.doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    # Validate slot exists
    slot = storage.get_slot(request.slot_id)
    if not slot:
        raise HTTPException(status_code=404, detail="Slot not found")
    
    # Create emergency token
    token = Token(
        token_id=f"E{str(uuid.uuid4())[:8].upper()}",
        patient_name=request.patient_name,
        priority=Priority.EMERGENCY,
        doctor_id=request.doctor_id,
        slot_id=request.slot_id
    )
    
    # Handle emergency
    success, message, displaced = engine.handle_emergency(token)
    
    response = {
        "success": success,
        "message": message,
        "token": token.to_dict()
    }
    
    if displaced:
        response["displaced_token"] = displaced.to_dict()
    
    return response

@app.post("/tokens/{token_id}/cancel")
def cancel_token(token_id: str):
    success, message = engine.cancel_token(token_id)
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"success": True, "message": message}

@app.post("/tokens/{token_id}/no-show")
def mark_no_show(token_id: str):
    success, message = engine.mark_no_show(token_id)
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"success": True, "message": message}

@app.get("/tokens/{token_id}")
def get_token(token_id: str):
    token = storage.get_token(token_id)
    if not token:
        raise HTTPException(status_code=404, detail="Token not found")
    
    return {"token": token.to_dict()}

@app.get("/waitlist")
def get_waitlist():
    waitlist = storage.get_waitlist()
    return {
        "waitlist": [t.to_dict() for t in waitlist],
        "count": len(waitlist)
    }

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)