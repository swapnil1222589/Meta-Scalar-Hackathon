# import gradio as gr
# from typing import Dict, Any, Tuple
# import logging
# import json
# import os
# import sys

# # Force unbuffered output for HF Spaces
# os.environ['PYTHONUNBUFFERED'] = '1'
# try:
#     if hasattr(sys.stdout, 'reconfigure'):
#         sys.stdout.reconfigure(line_buffering=True)
# except:
#     pass  # Continue if reconfigure unavailable

# # Configure logging to be immediately visible
# logging.basicConfig(
#     level=logging.DEBUG,
#     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
#     stream=sys.stdout,
#     force=True
# )
# logger = logging.getLogger(__name__)
# logger.info("="*60)
# logger.info("EMAIL TRIAGE APP STARTING")
# logger.info("="*60)

# # Import dependencies
# logger.info("Importing modules...")
# try:
#     from env import EmailEnv
#     from models import Action
#     from baseline import run_baseline
#     from tasks import TASKS, get_action_schema
#     from grader import grade_task
#     logger.info("✓ All modules imported")
# except Exception as e:
#     logger.error(f"IMPORT ERROR: {e}", exc_info=True)
#     raise
# logger.info("✓ All modules imported")

# # Initialize global state
# logger.info("Initializing environment...")
# env = EmailEnv()
# current_task_info = None
# logger.info("✓ Environment ready")

# # JSON serialization helper
# def _safe_json_dumps(obj: Any) -> str:
#     """Safely serialize object to JSON string"""
#     try:
#         if isinstance(obj, str):
#             return obj
#         if hasattr(obj, "model_dump"):
#             obj = obj.model_dump()
#         return json.dumps(obj, indent=2, default=str)
#     except Exception as e:
#         logger.error(f"JSON serialization error: {e}")
#         return json.dumps({"error": str(e)}, indent=2)

# def reset_env() -> Tuple[str, str, str]:
#     """Reset environment and return initial observation"""
#     global current_task_info
#     try:
#         observation = env.reset()
#         current_task_info = env.current_task
#         obs_dict = observation.model_dump() if hasattr(observation, "model_dump") else (observation if isinstance(observation, dict) else {})
#         task_id = current_task_info.get("id", "None") if isinstance(current_task_info, dict) else "None"
#         return (
#             _safe_json_dumps(obs_dict),
#             _safe_json_dumps({"task_id": task_id, "status": "ready"}),
#             "Ready"
#         )
#     except Exception as e:
#         logger.error(f"Reset error: {e}", exc_info=True)
#         return (_safe_json_dumps({"error": str(e)}), _safe_json_dumps({"error": str(e)}), "Error")

# def step_env(action_type: str, response_text: str = "") -> Tuple[str, str, str]:
#     """Execute one step in the environment"""
#     global current_task_info
    
#     if current_task_info is None:
#         return (_safe_json_dumps({"error": "Call reset first"}), _safe_json_dumps({}), "Error")
    
#     if not action_type or not action_type.strip():
#         return (_safe_json_dumps({"error": "Action type required"}), _safe_json_dumps({}), "Error")
    
#     try:
#         action = Action(action_type=action_type, response_text=response_text or "")
#         obs, reward, done, info = env.step(action)
#         obs_dict = obs.model_dump() if hasattr(obs, "model_dump") else (obs if isinstance(obs, dict) else {})
        
#         reward_value = float(getattr(reward, "value", 0))
#         task_id = str(getattr(reward, "task_id", "unknown"))
#         reasoning = str(getattr(reward, "reasoning", ""))
        
#         result = {
#             "observation": obs_dict,
#             "reward": reward_value,
#             "task_id": task_id,
#             "reasoning": reasoning,
#             "done": bool(done),
#             "info": info if isinstance(info, dict) else {}
#         }
        
#         status = f"✓ Step executed\nReward: {reward_value}\nDone: {done}"
#         return (
#             _safe_json_dumps(result),
#             _safe_json_dumps(result.get("info", {})),
#             status
#         )
#     except Exception as e:
#         logger.error(f"Step error: {e}", exc_info=True)
#         return (_safe_json_dumps({"error": str(e)}), _safe_json_dumps({}), f"✗ Error: {str(e)}")

# def get_state() -> str:
#     """Get current environment state"""
#     try:
#         state = env.state()
#         return _safe_json_dumps(state)
#     except Exception as e:
#         logger.error(f"State error: {e}", exc_info=True)
#         return _safe_json_dumps({"error": str(e)})

# def get_tasks_list() -> str:
#     """Get all tasks with action schema"""
#     try:
#         tasks_info = {
#             "num_tasks": len(TASKS),
#             "action_schema": get_action_schema(),
#             "tasks": TASKS
#         }
#         return _safe_json_dumps(tasks_info)
#     except Exception as e:
#         logger.error(f"Tasks list error: {e}", exc_info=True)
#         return _safe_json_dumps({"error": str(e)})

# def grade_action(task_id: str, action_type: str, response_text: str = "") -> Tuple[str, str]:
#     """Grade an action for a task"""
#     if not task_id or not task_id.strip():
#         return (_safe_json_dumps({"error": "Task ID required"}), "✗ Task ID required")
    
#     if not action_type or not action_type.strip():
#         return (_safe_json_dumps({"error": "Action type required"}), "✗ Action type required")
    
#     try:
#         task = None
#         for t in TASKS:
#             if isinstance(t, dict) and t.get("id") == task_id:
#                 task = t
#                 break
        
#         if not task:
#             return (_safe_json_dumps({"error": f"Task not found: {task_id}"}), f"✗ Task not found: {task_id}")
        
#         action = Action(action_type=action_type, response_text=response_text or "")
#         reward = grade_task(task, action)
        
#         reward_value = float(getattr(reward, "value", 0))
#         reasoning = str(getattr(reward, "reasoning", ""))
        
#         result = {
#             "task_id": task_id,
#             "score": reward_value,
#             "reasoning": reasoning,
#             "expected_action": task.get("expected", {}).get("action", "N/A"),
#             "action_provided": action_type
#         }
        
#         return (_safe_json_dumps(result), f"✓ Grading complete\nScore: {reward_value}")
#     except Exception as e:
#         logger.error(f"Grading error: {e}", exc_info=True)
#         return (_safe_json_dumps({"error": str(e)}), f"✗ Grading error: {str(e)}")

# def run_baseline_eval() -> Tuple[str, str]:
#     """Run baseline agent evaluation"""
#     try:
#         scores, details = run_baseline()
#         scores_dict = scores if isinstance(scores, dict) else {}
#         result = {
#             "baseline_score": float(scores_dict.get("average", 0)),
#             "scores_by_task": scores_dict,
#             "model": "openai-gpt-4o",
#             "num_tasks": 3,
#             "status": "success",
#             "details": details if isinstance(details, (str, dict, list)) else str(details)
#         }
#         return (_safe_json_dumps(result), "✓ Baseline evaluated successfully")
#     except Exception as e:
#         logger.error(f"Baseline error: {e}", exc_info=True)
#         return (_safe_json_dumps({"error": str(e), "hint": "Check OPENAI_API_KEY"}), f"✗ Baseline error: {str(e)}")

# # Build Gradio Interface for HF Spaces
# logger.info("Building Gradio interface...")

# demo = gr.Blocks(title="Email Triage OpenEnv")

# with demo:
#     gr.Markdown("# 📧 Email Triage OpenEnv")
#     gr.Markdown("OpenEnv-compliant email triage environment for AI email classification")
    
#     with gr.Tabs():
#         # Environment Tab
#         with gr.Tab("Environment"):
#             with gr.Row():
#                 reset_btn = gr.Button("🔄 Reset", size="lg")
#                 status = gr.Textbox(label="Status", interactive=False)
            
#             observation = gr.Textbox(label="Observation", lines=6, interactive=False)
#             task_info = gr.Textbox(label="Task Info", interactive=False)
            
#             reset_btn.click(
#                 fn=reset_env,
#                 outputs=[observation, task_info, status]
#             )
        
#         # Step Tab
#         with gr.Tab("Step"):
#             action_type = gr.Dropdown(
#                 choices=["forward", "reply", "delete", "archive", "mark_read"],
#                 label="Action Type"
#             )
#             response_text = gr.Textbox(label="Response Text (optional)", lines=3)
            
#             step_btn = gr.Button("▶️ Execute Step", size="lg")
#             step_status = gr.Textbox(label="Status", interactive=False)
            
#             with gr.Row():
#                 step_obs = gr.Textbox(label="Observation", lines=5, interactive=False)
#                 step_info = gr.Textbox(label="Info", lines=5, interactive=False)
            
#             step_btn.click(
#                 fn=step_env,
#                 inputs=[action_type, response_text],
#                 outputs=[step_obs, step_info, step_status]
#             )
        
#         # State Tab
#         with gr.Tab("State"):
#             state_display = gr.Textbox(label="Current State", lines=10, interactive=False)
#             state_btn = gr.Button("📊 Get State")
#             state_btn.click(fn=get_state, outputs=state_display)
        
#         # Tasks Tab
#         with gr.Tab("Tasks"):
#             tasks_display = gr.Textbox(label="All Tasks", lines=12, interactive=False)
#             tasks_btn = gr.Button("📋 Get Tasks")
#             tasks_btn.click(fn=get_tasks_list, outputs=tasks_display)
        
#         # Grading Tab
#         with gr.Tab("Grading"):
#             grade_task_id = gr.Textbox(label="Task ID")
#             grade_action_type = gr.Dropdown(
#                 choices=["forward", "reply", "delete", "archive", "mark_read"],
#                 label="Action Type"
#             )
#             grade_response = gr.Textbox(label="Response Text (optional)", lines=3)
            
#             grade_btn = gr.Button("✓ Grade Action", size="lg")
#             grade_status = gr.Textbox(label="Status", interactive=False)
#             grade_result = gr.Textbox(label="Result", lines=8, interactive=False)
            
#             grade_btn.click(
#                 fn=grade_action,
#                 inputs=[grade_task_id, grade_action_type, grade_response],
#                 outputs=[grade_result, grade_status]
#             )
        
#         # Baseline Tab
#         with gr.Tab("Baseline"):
#             baseline_btn = gr.Button("🚀 Run Baseline Evaluation", size="lg")
#             baseline_status = gr.Textbox(label="Status", interactive=False)
#             baseline_result = gr.Textbox(label="Results", lines=10, interactive=False)
            
#             baseline_btn.click(
#                 fn=run_baseline_eval,
#                 outputs=[baseline_result, baseline_status]
#             )

# logger.info("✓ Gradio interface built")
# logger.info("="*60)
# logger.info("LAUNCHING GRADIO SERVER")
# logger.info("="*60)

# try:
#     demo.launch()
# except KeyboardInterrupt:
#     logger.info("Server shutdown")
# except Exception as e:
#     logger.error(f"Launch failed: {e}", exc_info=True)
#     raise


import gradio as gr

def hello():
    return "Working ✅"

demo = gr.Interface(fn=hello, inputs=None, outputs="text")

if __name__ == "__main__":
    demo.launch()