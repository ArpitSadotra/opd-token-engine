# OPD Token Allocation Engine

A FastAPI-based token allocation system for hospital OPD with elastic capacity management.

## Features

- Multi-doctor slot management
- Priority-based token allocation (Emergency > Paid > Follow-up > Online > Walk-in)
- Dynamic reallocation on capacity changes
- Cancellation and no-show handling
- Emergency insertion with displacement
- Waitlist management

## Setup

1. Create virtual environment:
```bash
python -m venv venv
```

2. Activate:
```bash
# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install fastapi uvicorn
```

4. Run server:
```bash
uvicorn main:app --reload
```

5. Access API docs:
```
http://127.0.0.1:8000/docs
```

## API Endpoints

### Health
- `GET /` - Health check
- `GET /health` - Detailed health

### Doctors
- `GET /doctors` - List all doctors
- `GET /doctors/{doctor_id}` - Get doctor details
- `GET /doctors/{doctor_id}/slots` - Get doctor's slots

### Slots
- `GET /slots` - List all slots
- `GET /slots/{slot_id}` - Get slot status with tokens

### Tokens
- `POST /tokens` - Create token
- `POST /tokens/emergency` - Create emergency token
- `GET /tokens/{token_id}` - Get token details
- `POST /tokens/{token_id}/cancel` - Cancel token
- `POST /tokens/{token_id}/no-show` - Mark no-show

### Waitlist
- `GET /waitlist` - View current waitlist

## Run Simulation
```bash
python simulation.py
```

## Algorithm Logic

### Priority Order
1. EMERGENCY (highest)
2. PAID
3. FOLLOWUP
4. ONLINE
5. WALKIN (lowest)

### Allocation Rules
1. If slot has space → allocate directly
2. If slot full + high priority → displace lower priority to next slot/waitlist
3. If cannot displace → add to waitlist

### Edge Cases Handled
- Slot overflow → waitlist
- Cancellation → promote from waitlist
- No-show → promote from waitlist
- Emergency → immediate displacement
- Concurrent bookings → position ordering

## Trade-offs

- **In-memory storage**: Fast, simple for assignment. Can be replaced with DB.
- **No concurrency locks**: Acceptable for simulation. Would add in production.
- **Simple slot finding**: Linear search. Could optimize with indexes.

## Author
Backend Intern Assignment