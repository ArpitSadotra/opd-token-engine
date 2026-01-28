import requests
import json
from time import sleep

BASE_URL = "http://127.0.0.1:8000"

def print_response(title, response):
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status: {response.status_code}")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)

def setup_opd_day():
    """Setup 3 doctors with slots via API"""
    print("\n🏥 SETTING UP OPD DAY SIMULATION")
    print("="*60)
    
    try:
        # Reset storage first
        print("Resetting storage...")
        response = requests.post(f"{BASE_URL}/setup/reset")
        if response.status_code != 200:
            print(f"❌ Failed to reset storage: {response.text}")
            return False
        print("✓ Storage reset")
        
        # Setup doctors
        print("Adding doctors...")
        doctors_data = [
            {"doctor_id": "D1", "name": "Dr. Sharma", "specialization": "Cardiology"},
            {"doctor_id": "D2", "name": "Dr. Patel", "specialization": "Orthopedics"},
            {"doctor_id": "D3", "name": "Dr. Kumar", "specialization": "General Medicine"}
        ]
        
        response = requests.post(f"{BASE_URL}/setup/doctors", json=doctors_data)
        if response.status_code != 200:
            print(f"❌ Failed to setup doctors: {response.text}")
            return False
        print(f"✓ Added {len(doctors_data)} doctors")
        
        # Setup slots
        print("Adding slots...")
        slots_data = [
            # Dr. Sharma (D1)
            {"slot_id": "S1", "doctor_id": "D1", "start_time": "09:00", "end_time": "10:00", "max_capacity": 5},
            {"slot_id": "S2", "doctor_id": "D1", "start_time": "10:00", "end_time": "11:00", "max_capacity": 5},
            {"slot_id": "S3", "doctor_id": "D1", "start_time": "11:00", "end_time": "12:00", "max_capacity": 5},
            
            # Dr. Patel (D2)
            {"slot_id": "S4", "doctor_id": "D2", "start_time": "10:00", "end_time": "11:00", "max_capacity": 4},
            {"slot_id": "S5", "doctor_id": "D2", "start_time": "11:00", "end_time": "12:00", "max_capacity": 4},
            {"slot_id": "S6", "doctor_id": "D2", "start_time": "12:00", "end_time": "13:00", "max_capacity": 4},
            
            # Dr. Kumar (D3)
            {"slot_id": "S7", "doctor_id": "D3", "start_time": "11:00", "end_time": "12:00", "max_capacity": 6},
            {"slot_id": "S8", "doctor_id": "D3", "start_time": "12:00", "end_time": "13:00", "max_capacity": 6},
            {"slot_id": "S9", "doctor_id": "D3", "start_time": "13:00", "end_time": "14:00", "max_capacity": 6}
        ]
        
        response = requests.post(f"{BASE_URL}/setup/slots", json=slots_data)
        if response.status_code != 200:
            print(f"❌ Failed to setup slots: {response.text}")
            return False
        print(f"✓ Added {len(slots_data)} slots")
        
        # Verify setup
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            health = response.json()
            print(f"\n✅ OPD setup complete!")
            print(f"   Doctors: {health['doctors']}")
            print(f"   Slots: {health['slots']}")
            
            if health['doctors'] == 0 or health['slots'] == 0:
                print("\n❌ WARNING: Setup did not persist!")
                return False
            
            return True
        
        return False
        
    except Exception as e:
        print(f"❌ Setup failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def simulate_opd_day():
    """Simulate a complete OPD day with various scenarios"""
    
    if not setup_opd_day():
        print("\n❌ Cannot proceed without setup. Exiting...")
        return
    
    sleep(1)
    
    print("\n📋 SCENARIO 1: Online Bookings (Morning)")
    print("-" * 60)
    
    # Online bookings
    bookings = [
        {"patient_name": "Amit Kumar", "priority": "ONLINE", "doctor_id": "D1", "slot_id": "S1"},
        {"patient_name": "Priya Sharma", "priority": "ONLINE", "doctor_id": "D1", "slot_id": "S1"},
        {"patient_name": "Rahul Singh", "priority": "ONLINE", "doctor_id": "D2", "slot_id": "S4"},
        {"patient_name": "Sneha Reddy", "priority": "FOLLOWUP", "doctor_id": "D3", "slot_id": "S7"}
    ]
    
    for booking in bookings:
        try:
            response = requests.post(f"{BASE_URL}/tokens", json=booking)
            result = response.json()
            if response.status_code == 200:
                msg = result.get('message', 'Success')
                token_id = result.get('token', {}).get('token_id', 'N/A')
                print(f"✓ {booking['patient_name']}: {token_id} - {msg}")
            else:
                print(f"✗ Failed: {booking['patient_name']} - {result}")
        except Exception as e:
            print(f"✗ Error booking {booking['patient_name']}: {str(e)}")
        sleep(0.5)
    
    print("\n👥 SCENARIO 2: Walk-in Patients")
    print("-" * 60)
    
    walkins = [
        {"patient_name": "Rajesh Verma", "priority": "WALKIN", "doctor_id": "D1", "slot_id": "S1"},
        {"patient_name": "Anjali Nair", "priority": "WALKIN", "doctor_id": "D1", "slot_id": "S1"}
    ]
    
    for walkin in walkins:
        try:
            response = requests.post(f"{BASE_URL}/tokens", json=walkin)
            result = response.json()
            if response.status_code == 200:
                msg = result.get('message', 'Success')
                token_id = result.get('token', {}).get('token_id', 'N/A')
                print(f"✓ {walkin['patient_name']}: {token_id} - {msg}")
            else:
                print(f"✗ Failed: {walkin['patient_name']}")
        except Exception as e:
            print(f"✗ Error: {str(e)}")
        sleep(0.5)
    
    print("\n💰 SCENARIO 3: Paid Priority Patient (Slot Full)")
    print("-" * 60)
    
    paid = {"patient_name": "VIP Patient", "priority": "PAID", "doctor_id": "D1", "slot_id": "S1"}
    try:
        response = requests.post(f"{BASE_URL}/tokens", json=paid)
        print_response("Paid Priority Token", response)
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    sleep(1)
    
    print("\n🚨 SCENARIO 4: Emergency Patient")
    print("-" * 60)
    
    emergency = {"patient_name": "Emergency Case", "doctor_id": "D1", "slot_id": "S1"}
    try:
        response = requests.post(f"{BASE_URL}/tokens/emergency", json=emergency)
        print_response("Emergency Token", response)
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    sleep(1)
    
    print("\n📊 SCENARIO 5: Check Slot Status (Dr. Sharma 9-10)")
    print("-" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/slots/S1")
        if response.status_code == 200:
            slot_data = response.json()
            slot = slot_data.get('slot', {})
            tokens = slot_data.get('tokens', [])
            print(f"Slot: {slot.get('start_time')}-{slot.get('end_time')}")
            print(f"Capacity: {slot.get('current_count')}/{slot.get('max_capacity')}")
            print(f"Tokens: {len(tokens)}")
            for token in tokens:
                print(f"  - {token['token_id']}: {token['patient_name']} ({token['priority']}) [Pos: {token.get('position', 'N/A')}]")
        else:
            print(f"✗ Failed: {response.json()}")
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    sleep(1)
    
    print("\n❌ SCENARIO 6: Cancellation")
    print("-" * 60)
    
    try:
        # Get first token to cancel
        response = requests.get(f"{BASE_URL}/slots/S1")
        if response.status_code == 200:
            tokens = response.json().get('tokens', [])
            if tokens:
                token_to_cancel = tokens[0]['token_id']
                print(f"Cancelling token: {token_to_cancel}")
                response = requests.post(f"{BASE_URL}/tokens/{token_to_cancel}/cancel")
                print_response("Token Cancellation", response)
            else:
                print("No tokens to cancel")
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    sleep(1)
    
    print("\n⏰ SCENARIO 7: No-Show")
    print("-" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/slots/S1")
        if response.status_code == 200:
            tokens = response.json().get('tokens', [])
            if len(tokens) >= 1:
                token_no_show = tokens[0]['token_id']
                print(f"Marking no-show: {token_no_show}")
                response = requests.post(f"{BASE_URL}/tokens/{token_no_show}/no-show")
                print_response("Mark No-Show", response)
            else:
                print("Not enough tokens for no-show demo")
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    sleep(1)
    
    print("\n📋 SCENARIO 8: Check Waitlist")
    print("-" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/waitlist")
        if response.status_code == 200:
            waitlist_data = response.json()
            waitlist = waitlist_data.get('waitlist', [])
            print(f"Waitlist count: {waitlist_data.get('count', 0)}")
            for token in waitlist:
                print(f"  - {token['token_id']}: {token['patient_name']} ({token['priority']})")
        else:
            print(f"✗ Failed: {response.json()}")
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    sleep(1)
    
    print("\n📊 FINAL STATUS: All Doctors")
    print("-" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/doctors")
        if response.status_code == 200:
            doctors = response.json().get('doctors', [])
            
            for doctor in doctors:
                response = requests.get(f"{BASE_URL}/doctors/{doctor['doctor_id']}/slots")
                if response.status_code == 200:
                    print(f"\n{doctor['name']} ({doctor['specialization']}):")
                    slots = response.json().get('slots', [])
                    for slot in slots:
                        print(f"  {slot['start_time']}-{slot['end_time']}: {slot['current_count']}/{slot['max_capacity']} patients")
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    
    print("\n" + "="*60)
    print("🎉 OPD DAY SIMULATION COMPLETE!")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("\nFinal Statistics:")
            print(json.dumps(response.json(), indent=2))
    except Exception as e:
        print(f"✗ Error: {str(e)}")

if __name__ == "__main__":
    print("🏥 OPD TOKEN ALLOCATION ENGINE - SIMULATION")
    print("="*60)
    print("\n⚠️  IMPORTANT: The server must be running in another terminal!")
    print("Server command: uvicorn main:app --reload")
    print("\nThis simulation will set up test data and run scenarios.")
    input("\nPress Enter to start simulation...")
    
    try:
        simulate_opd_day()
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to server!")
        print("Please start the server first in another terminal:")
        print("   uvicorn main:app --reload")
    except KeyboardInterrupt:
        print("\n\n⚠️  Simulation interrupted by user")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()