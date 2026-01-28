from models import Token, Priority, TokenStatus, Slot
from storage import storage
from typing import Optional, Tuple, List

class TokenAllocationEngine:
    
    def allocate_token(self, token: Token) -> Tuple[bool, str, Optional[Token]]:
        """
        Main allocation logic
        Returns: (success, message, displaced_token)
        """
        slot = storage.get_slot(token.slot_id)
        
        if not slot:
            return False, "Slot not found", None
        
        # Check current capacity
        allocated_tokens = storage.get_tokens_by_slot(token.slot_id)
        
        # CASE 1: Slot has space
        if len(allocated_tokens) < slot.max_capacity:
            storage.add_token(token)
            self._reorder_slot(token.slot_id)
            return True, "Token allocated successfully", None
        
        # CASE 2: Slot is full - check if we can displace
        if token.priority in [Priority.EMERGENCY, Priority.PAID]:
            displaced_token = self._find_displaceable_token(allocated_tokens, token.priority)
            
            if displaced_token:
                # Remove displaced token from current slot
                storage.remove_token_from_slot(displaced_token.token_id)
                
                # Try to move to next slot or waitlist
                next_slot = self._find_next_available_slot(token.doctor_id, token.slot_id)
                
                if next_slot:
                    displaced_token.slot_id = next_slot.slot_id
                    storage.add_token(displaced_token)
                    message = f"Token allocated. Displaced {displaced_token.token_id} to next slot"
                else:
                    storage.add_to_waitlist(displaced_token)
                    message = f"Token allocated. Displaced {displaced_token.token_id} to waitlist"
                
                # Add new token
                storage.add_token(token)
                self._reorder_slot(token.slot_id)
                
                return True, message, displaced_token
        
        # CASE 3: Cannot allocate - add to waitlist
        storage.add_to_waitlist(token)
        return True, "Slot full. Added to waitlist", None
    
    def _find_displaceable_token(self, allocated_tokens: List[Token], 
                                  new_priority: Priority) -> Optional[Token]:
        """Find lowest priority token that can be displaced"""
        # Sort by priority (highest value = lowest priority)
        sorted_tokens = sorted(allocated_tokens, 
                              key=lambda t: t.get_priority_value(), 
                              reverse=True)
        
        for token in sorted_tokens:
            # Can only displace lower priority tokens
            if token.get_priority_value() > Priority[new_priority].get_priority_value():
                return token
        
        return None
    
    def _find_next_available_slot(self, doctor_id: str, current_slot_id: str) -> Optional[Slot]:
        """Find next available slot for the same doctor"""
        slots = storage.get_slots_by_doctor(doctor_id)
        
        # Sort by start time
        slots.sort(key=lambda s: s.start_time)
        
        # Find current slot index
        current_index = next((i for i, s in enumerate(slots) if s.slot_id == current_slot_id), -1)
        
        # Check subsequent slots
        for slot in slots[current_index + 1:]:
            allocated = storage.get_tokens_by_slot(slot.slot_id)
            if len(allocated) < slot.max_capacity:
                return slot
        
        return None
    
    def _reorder_slot(self, slot_id: str):
        """Reorder tokens in a slot by priority and creation time"""
        tokens = storage.get_tokens_by_slot(slot_id)
        
        # Sort by priority first, then by creation time
        sorted_tokens = sorted(tokens, 
                              key=lambda t: (t.get_priority_value(), t.created_at))
        
        # Assign positions
        for position, token in enumerate(sorted_tokens, start=1):
            token.position = position
    
    def cancel_token(self, token_id: str) -> Tuple[bool, str]:
        """Cancel a token and try to promote from waitlist"""
        token = storage.get_token(token_id)
        
        if not token:
            return False, "Token not found"
        
        if token.status != TokenStatus.ALLOCATED:
            return False, f"Token is {token.status}, cannot cancel"
        
        # Mark as cancelled
        storage.update_token_status(token_id, TokenStatus.CANCELLED)
        
        # Try to promote from waitlist
        promoted = self._promote_from_waitlist(token.slot_id)
        
        if promoted:
            return True, f"Token cancelled. Promoted {promoted.token_id} from waitlist"
        
        return True, "Token cancelled successfully"
    
    def mark_no_show(self, token_id: str) -> Tuple[bool, str]:
        """Mark token as no-show and promote from waitlist"""
        token = storage.get_token(token_id)
        
        if not token:
            return False, "Token not found"
        
        storage.update_token_status(token_id, TokenStatus.NO_SHOW)
        
        promoted = self._promote_from_waitlist(token.slot_id)
        
        if promoted:
            return True, f"Marked no-show. Promoted {promoted.token_id} from waitlist"
        
        return True, "Marked as no-show"
    
    def _promote_from_waitlist(self, slot_id: str) -> Optional[Token]:
        """Promote highest priority token from waitlist to given slot"""
        waitlist = storage.get_waitlist()
        
        if not waitlist:
            return None
        
        # Get highest priority token from waitlist
        token = waitlist[0]
        
        # Try to allocate to the freed slot
        slot = storage.get_slot(slot_id)
        allocated_tokens = storage.get_tokens_by_slot(slot_id)
        
        if len(allocated_tokens) < slot.max_capacity:
            storage.remove_from_waitlist(token.token_id)
            token.slot_id = slot_id
            token.status = TokenStatus.ALLOCATED
            storage.add_token(token)
            self._reorder_slot(slot_id)
            return token
        
        return None
    
    def handle_emergency(self, token: Token) -> Tuple[bool, str, Optional[Token]]:
        """Special handling for emergency tokens"""
        token.priority = Priority.EMERGENCY
        return self.allocate_token(token)

# Global engine instance
engine = TokenAllocationEngine()