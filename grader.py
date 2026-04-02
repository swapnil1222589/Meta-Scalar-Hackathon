from models import Reward

def grade_task(task, action) -> Reward:
    """
    Deterministic scoring function with partial rewards.
    Returns value in range [0.0, 1.0]
    """
    score = 0.0
    reasoning_parts = []
    task_id = task.get("id", "unknown")
    expected_action = task.get("expected", {}).get("action", "unknown")
    
    # PRIMARY SCORE: Correct action classification (0.7 points)
    if action.action_type == expected_action:
        score += 0.7
        reasoning_parts.append(f"✓ Correct action: {action.action_type}")
    else:
        reasoning_parts.append(f"✗ Wrong action: got '{action.action_type}', expected '{expected_action}'")
        # Small penalty recovery for close attempts
        if _is_related_action(action.action_type, expected_action):
            score += 0.1
            reasoning_parts.append("  (partial credit for related action)")
    
    # SECONDARY SCORE: Quality of response (0.3 points)
    if expected_action == "ignore":
        # For ignore: penalize if response_text is provided
        if action.response_text is None or len(str(action.response_text).strip()) == 0:
            score += 0.3
            reasoning_parts.append("✓ No unnecessary response")
        else:
            reasoning_parts.append("✗ Unnecessary response for 'ignore' action")
    
    elif expected_action == "reply":
        # For reply: require meaningful response
        if action.response_text and len(str(action.response_text).strip()) > 10:
            score += 0.3
            reasoning_parts.append("✓ Meaningful response provided")
        elif action.response_text:
            score += 0.15
            reasoning_parts.append("~ Response too short (partial credit)")
        else:
            reasoning_parts.append("✗ No response provided for 'reply' action")
    
    elif expected_action == "schedule":
        # For schedule: bonus for detailed response
        if action.response_text and len(str(action.response_text).strip()) > 20:
            if any(keyword in action.response_text.lower() for keyword in ["meet", "time", "date", "schedule", "available", "participant"]):
                score += 0.3
                reasoning_parts.append("✓ Detailed scheduling response")
            else:
                score += 0.2
                reasoning_parts.append("~ Response provided but lacks scheduling details")
        elif action.response_text:
            score += 0.1
            reasoning_parts.append("~ Short scheduling response")
        else:
            reasoning_parts.append("✗ No response for 'schedule' action")
    
    # Final clipping to [0.0, 1.0]
    final_score = min(max(score, 0.0), 1.0)
    reasoning = "; ".join(reasoning_parts)
    
    return Reward(
        value=final_score,
        task_id=task_id,
        reasoning=reasoning
    )

def _is_related_action(provided: str, expected: str) -> bool:
    """Check if provided action is semantically related to expected"""
    related_pairs = [
        ("ignore", "reply"),
        ("reply", "schedule"),
        ("schedule", "reply"),
    ]
    return (provided, expected) in related_pairs or (expected, provided) in related_pairs
