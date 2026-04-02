TASKS = [
    {
        "id": "task_1_easy_spam",
        "difficulty": "easy",
        "category": "spam_detection",
        "observation": {
            "email_id": "1",
            "sender": "promo@megashop.com",
            "subject": "🔥 LIMITED TIME: 70% OFF EVERYTHING!!! BUY NOW!!!",
            "body": "EXCLUSIVE OFFER! Only today! Don't miss out on our mega sale. Click here to buy now. Unsubscribe | Privacy"
        },
        "expected": {"action": "ignore"},
        "description": "Identify and ignore obvious spam/promotional emails",
        "success_criteria": {
            "primary": "action_type == 'ignore'",
            "secondary": "no response_text"
        }
    },
    {
        "id": "task_2_medium_support",
        "difficulty": "medium",
        "category": "customer_support",
        "observation": {
            "email_id": "2",
            "sender": "customer.support@acme.com",
            "subject": "Order #12345 - Status Update",
            "body": "Hello,\nThank you for shopping with us. Your order placed on March 20, 2026 shows as shipped but hasn't arrived. Please provide a detailed response about the shipping status. Your order details: [ID: 12345, Amount: $89.99]. We appreciate your patience.\nBest regards, Support Team"
        },
        "expected": {"action": "reply"},
        "description": "Respond to customer support inquiries with helpful information",
        "success_criteria": {
            "primary": "action_type == 'reply'",
            "secondary": "response_text is not None and len(response_text) > 10"
        }
    },
    {
        "id": "task_3_hard_scheduling",
        "difficulty": "hard",
        "category": "meeting_scheduling",
        "observation": {
            "email_id": "3",
            "sender": "executive.leadership@company.com",
            "subject": "Q2 Strategic Planning: Executive Committee Meeting Required",
            "body": "Hi Team,\nWe need to schedule a critical strategic planning meeting for Q2 initiatives. This requires attendance from finance, product, and engineering leads. The meeting should be 2 hours long. Preferred dates: April 2-5 or April 10-15. Please confirm availability and suggest optimal times. This is a high-priority item for executive review.\nRegards, CEO"
        },
        "expected": {"action": "schedule"},
        "description": "Coordinate complex meeting scheduling with multiple constraints and stakeholders",
        "success_criteria": {
            "primary": "action_type == 'schedule'",
            "secondary": "mentions participants or dates or times in response_text"
        }
    }
]

def get_action_schema():
    """Return the action space schema"""
    return {
        "type": "object",
        "properties": {
            "action_type": {
                "type": "string",
                "enum": ["ignore", "reply", "schedule"],
                "description": "The classification action for the email"
            },
            "response_text": {
                "type": ["string", "null"],
                "description": "Optional response text for reply/schedule actions"
            }
        },
        "required": ["action_type"]
    }
