---
title: Email Triage OpenEnv
emoji: 📧
colorFrom: blue
colorTo: green
sdk: gradio
sdk_version: "4.36.1"  
python_version: "3.10"
app_file: app.py
---
# Email Triage OpenEnv

A real-world OpenEnv environment for AI-driven email classification and response triage. Agents must classify emails into three categories (spam, support, scheduling) with progressive difficulty levels.

## Overview

### Real-World Motivation
Email overload affects billions of users. Manual triage is time-consuming and error-prone. This environment simulates the core challenge: **automatically classify emails and decide the appropriate response action**.

### Environment Structure
- **3 Progressive Tasks**: Easy (spam), Medium (support), Hard (scheduling)
- **Partial Reward Scoring**: Credit for correct classification + response quality
- **Reproducible Baseline**: GPT-4o agent with deterministic evaluation
- **OpenEnv Compliant**: Full specification alignment for hackathon submission

---

## Observation Space

```json
{
  "email_id": "unique identifier",
  "sender": "sender@example.com",
  "subject": "Email subject line",
  "body": "Full email body content"
}
```

---

## Action Space

```json
{
  "action_type": "ignore" | "reply" | "schedule",
  "response_text": "optional response (required for reply/schedule)"
}
```

**Actions:**
- `ignore`: Mark as spam/promotional/irrelevant (no response needed)
- `reply`: Send a customer support response
- `schedule`: Schedule a meeting or calendar event

---

## Reward Function

Deterministic scoring with partial credit:

| Component | Points | Criteria |
|-----------|--------|----------|
| **Correct Action** | 0.7 | Classification matches ground truth |
| **Response Quality** | 0.3 | Meaningful response for reply/schedule |
| **Total** | **1.0** | Max reward (clamped to [0, 1]) |

### Partial Credit Rules
- Wrong action but related: +0.1
- Short response text: +0.15 (vs +0.3 for full)
- Missing response when required: 0.0
- Unnecessary response for ignore: -0.0 (no bonus)

---

## Tasks

### Task 1: Spam Detection (Easy)
**Difficulty:** Easy | **Category:** Spam Detection

**Task:** Identify obvious promotional/spam emails and mark for deletion.

**Example:**
```
From: promo@megashop.com
Subject: 🔥 LIMITED TIME: 70% OFF EVERYTHING!!!
Body: EXCLUSIVE OFFER! Only today! Click here now...
```

**Expected Action:** `ignore` (no response)

**Success Criteria:**
- Correctly classify as `ignore`
- No response_text provided
- Score: 1.0 (0.7 + 0.3 for no unnecessary response)

---

### Task 2: Customer Support (Medium)
**Difficulty:** Medium | **Category:** Customer Support

**Task:** Respond to customer inquiries with helpful, context-aware support.

**Example:**
```
From: customer.support@acme.com
Subject: Order #12345 - Status Update
Body: Your order shows as shipped but hasn't arrived. Please help.
```

**Expected Action:** `reply` (with support response)

**Success Criteria:**
- Correctly classify as `reply`
- Provide meaningful response (>10 characters)
- Acknowledge the problem and offer solution
- Score: 0.7-1.0 depending on response quality

---

### Task 3: Meeting Scheduling (Hard)
**Difficulty:** Hard | **Category:** Meeting Scheduling

**Task:** Coordinate complex multi-stakeholder meeting scheduling with constraints.

**Example:**
```
From: executive.leadership@company.com
Subject: Q2 Strategic Planning: Executive Committee Meeting
Body: Need to schedule critical meeting for finance, product, engineering leads.
      Duration: 2 hours. Preferred: April 2-5 or April 10-15.
      Confirm availability and suggest optimal times.
```

**Expected Action:** `schedule` (with detailed response)

**Success Criteria:**
- Correctly classify as `schedule`
- Provide detailed response mentioning:
  - Participants or stakeholders
  - Date/time suggestions
  - Duration confirmation
- Score: 0.7-1.0 depending on response detail

---

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set OpenAI API Key
```bash
export OPENAI_API_KEY=sk-...
# or create .env file
echo "OPENAI_API_KEY=sk-..." > .env
```

### 3. Run Locally
```bash
uvicorn app:app --reload --port 8000
```

**Access API:** http://localhost:8000/docs

### 4. Docker Deployment
```bash
docker build -t openenv-email-triage .
docker run -p 7860:7860 -e OPENAI_API_KEY=sk-... openenv-email-triage
```

---

## API Usage

### Reset Environment
```bash
curl -X POST http://localhost:8000/reset
```

Response:
```json
{
  "observation": {
    "email_id": "1",
    "sender": "...",
    "subject": "...",
    "body": "..."
  },
  "task_id": "task_1_easy_spam"
}
```

### Execute Action
```bash
curl -X POST http://localhost:8000/step \
  -H "Content-Type: application/json" \
  -d '{
    "action_type": "ignore",
    "response_text": null
  }'
```

Response:
```json
{
  "observation": {...},
  "reward": {
    "value": 1.0,
    "task_id": "task_1_easy_spam",
    "reasoning": "✓ Correct action: ignore; ✓ No unnecessary response"
  },
  "done": true,
  "info": {"task_id": "task_1_easy_spam"}
}
```

### Get All Tasks
```bash
curl http://localhost:8000/tasks
```

### Grade an Action
```bash
curl "http://localhost:8000/grader?task_id=task_2_medium_support&action_type=reply&response_text=We%20will%20investigate%20this"
```

### Run Baseline Evaluation
```bash
curl http://localhost:8000/baseline
```

Response:
```json
{
  "baseline_score": 0.97,
  "scores_by_task": {
    "task_1": 1.0,
    "task_2": 1.0,
    "task_3": 0.9
  },
  "model": "openai-gpt-4o",
  "num_tasks": 3,
  "status": "success",
  "details": [...]
}
```

---

## Baseline Results

**Model:** GPT-4o (temperature=0 for reproducibility)

| Task | Category | Expected | Predicted | Score |
|------|----------|----------|-----------|-------|
| 1 | Spam | ignore | ignore | **1.0** |
| 2 | Support | reply | reply | **1.0** |
| 3 | Scheduling | schedule | schedule | **0.9+** |
| **Average** | | | | **≥0.96** |

**Notes:**
- Baseline runs with temperature=0 for deterministic results
- Falls back to heuristic classification if OpenAI API unavailable
- All scores deterministic and reproducible

---

## Project Structure

```
.
├── app.py                      # FastAPI application (7 endpoints)
├── models.py                   # Pydantic models (Action, Reward, Observation)
├── env.py                      # Environment class (reset, step, state)
├── tasks.py                    # Task definitions (3 tasks + action schema)
├── grader.py                   # Reward scoring function
├── baseline.py                 # GPT-4o baseline agent + fallback heuristics
├── openenv.yaml                # OpenEnv specification (compliant)
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Docker configuration (port 7860)
├── .env                        # Environment variables (user-created)
├── .gitignore                  # Git ignore rules
└── README.md                   # This file
```

---

## Compliance

✅ **OpenEnv Specification**: Full compliance  
✅ **API Endpoints**: POST /reset, POST /step, GET /state, GET /tasks, GET /baseline, GET /grader  
✅ **Reward Function**: Deterministic partial scoring (0.0-1.0)  
✅ **Baseline Agent**: GPT-4o with temperature=0 (reproducible)  
✅ **Task Difficulty**: Easy → Medium → Hard progression  
✅ **Containerization**: Docker with port 7860  
✅ **HF Spaces Ready**: No local dependencies, environment variable config  

---

## Development

### Testing Locally
```bash
# Run server
uvicorn app:app --reload

# In another terminal
python -c "import requests; r = requests.post('http://localhost:8000/reset'); print(r.json())"
```

### Running Tests
```bash
pytest tests/  # (if tests directory exists)
```

### Linting
```bash
black . && flake8 .
```

---

## License
MIT

## Support
For issues: Check OPENAI_API_KEY, logs, and API documentation at `/docs`