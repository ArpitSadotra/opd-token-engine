from models import Doctor, Slot, Token, TokenStatus
from typing import List, Optional

class Storage:
    def __init__(self):
        self.doctors = {}
        self.slots = {}
        self.tokens = {}
        self.waitlist = []
    
    # Doctor operations
    def add_doctor(self, doctor: Doctor):
        self.doctors[doctor.doctor_id] = doctor
    
    def get_doctor(self, doctor_id: str) -> Optional[Doctor]:
        return self.doctors.get(doctor_id)
    
    def get_all_doctors(self) -> List[Doctor]:
        return list(self.doctors.values())
    
    # Slot operations
    def add_slot(self, slot: Slot):
        self.slots[slot.slot_id] = slot
    
    def get_slot(self, slot_id: str) -> Optional[Slot]:
        return self.slots.get(slot_id)
    
    def get_slots_by_doctor(self, doctor_id: str) -> List[Slot]:
        return [slot for slot in self.slots.values() if slot.doctor_id == doctor_id]
    
    def get_all_slots(self) -> List[Slot]:
        return list(self.slots.values())
    
    # Token operations
    def add_token(self, token: Token):
        self.tokens[token.token_id] = token
        slot = self.get_slot(token.slot_id)
        if slot:
            slot.current_count += 1
    
    def get_token(self, token_id: str) -> Optional[Token]:
        return self.tokens.get(token_id)
    
    def get_tokens_by_slot(self, slot_id: str) -> List[Token]:
        return [token for token in self.tokens.values() 
                if token.slot_id == slot_id and token.status == TokenStatus.ALLOCATED]
    
    def get_all_tokens(self) -> List[Token]:
        return list(self.tokens.values())
    
    def update_token_status(self, token_id: str, status: TokenStatus):
        token = self.get_token(token_id)
        if token:
            old_status = token.status
            token.status = status
            
            # Update slot count
            if old_status == TokenStatus.ALLOCATED and status != TokenStatus.ALLOCATED:
                slot = self.get_slot(token.slot_id)
                if slot:
                    slot.current_count -= 1
    
    def remove_token_from_slot(self, token_id: str):
        token = self.get_token(token_id)
        if token and token.status == TokenStatus.ALLOCATED:
            slot = self.get_slot(token.slot_id)
            if slot:
                slot.current_count -= 1
    
    # Waitlist operations
    def add_to_waitlist(self, token: Token):
        token.status = TokenStatus.WAITLISTED
        self.waitlist.append(token)
        self.tokens[token.token_id] = token
    
    def get_waitlist(self) -> List[Token]:
        return sorted(self.waitlist, key=lambda t: (t.get_priority_value(), t.created_at))
    
    def remove_from_waitlist(self, token_id: str):
        self.waitlist = [t for t in self.waitlist if t.token_id != token_id]

# Global storage instance
storage = Storage()