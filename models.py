from enum import Enum
from datetime import datetime
from typing import Optional

class Priority(str, Enum):
    EMERGENCY = "EMERGENCY"
    PAID = "PAID"
    FOLLOWUP = "FOLLOWUP"
    ONLINE = "ONLINE"
    WALKIN = "WALKIN"

class TokenStatus(str, Enum):
    ALLOCATED = "ALLOCATED"
    CANCELLED = "CANCELLED"
    NO_SHOW = "NO_SHOW"
    COMPLETED = "COMPLETED"
    WAITLISTED = "WAITLISTED"

class Doctor:
    def __init__(self, doctor_id: str, name: str, specialization: str):
        self.doctor_id = doctor_id
        self.name = name
        self.specialization = specialization
    
    def to_dict(self):
        return {
            "doctor_id": self.doctor_id,
            "name": self.name,
            "specialization": self.specialization
        }

class Slot:
    def __init__(self, slot_id: str, doctor_id: str, start_time: str, end_time: str, max_capacity: int):
        self.slot_id = slot_id
        self.doctor_id = doctor_id
        self.start_time = start_time
        self.end_time = end_time
        self.max_capacity = max_capacity
        self.current_count = 0
    
    def to_dict(self):
        return {
            "slot_id": self.slot_id,
            "doctor_id": self.doctor_id,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "max_capacity": self.max_capacity,
            "current_count": self.current_count,
            "available": self.max_capacity - self.current_count
        }

class Token:
    def __init__(self, token_id: str, patient_name: str, priority: Priority, 
                 doctor_id: str, slot_id: str):
        self.token_id = token_id
        self.patient_name = patient_name
        self.priority = priority
        self.doctor_id = doctor_id
        self.slot_id = slot_id
        self.status = TokenStatus.ALLOCATED
        self.created_at = datetime.now()
        self.position = None
    
    def to_dict(self):
        return {
            "token_id": self.token_id,
            "patient_name": self.patient_name,
            "priority": self.priority,
            "doctor_id": self.doctor_id,
            "slot_id": self.slot_id,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "position": self.position
        }
    
    def get_priority_value(self):
        priority_map = {
            Priority.EMERGENCY: 1,
            Priority.PAID: 2,
            Priority.FOLLOWUP: 3,
            Priority.ONLINE: 4,
            Priority.WALKIN: 5
        }
        return priority_map.get(self.priority, 99)