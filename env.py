import random
from typing import Dict, Any
from tasks import TASKS
from grader import grade_task
from models import Action, Reward

class EmailEnv:
    """Email Triage Environment following OpenEnv specification"""
    
    def __init__(self):
        self.current_task = None
        self.task_history = []

    def reset(self) -> Dict[str, Any]:
        """Reset environment and return initial observation"""
        self.current_task = random.choice(TASKS)
        self.task_history.append(self.current_task["id"])
        return self.current_task["observation"]

    def step(self, action: Action) -> tuple:
        """Execute one step in the environment"""
        if not self.current_task:
            raise RuntimeError("Environment not reset. Call reset() first.")
        
        reward_obj = grade_task(self.current_task, action)
        done = True
        info = {"task_id": self.current_task["id"]}
        
        return self.current_task["observation"], reward_obj, done, info

    def state(self) -> Dict[str, Any]:
        """Get current environment state"""
        return {
            "current_task": self.current_task,
            "task_history": self.task_history
        }
