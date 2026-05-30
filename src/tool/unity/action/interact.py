

from src.model.tool import BaseTool, ToolRuntime


class InteractTool(BaseTool):
    name = "interact"
    description = "与某物进行交互，target_id表示交互对象，action_id表示交互动作。"
    input_schema = {
        "type": "object",
        "properties": {
            "target_id": {"type": "string", "description": "目标的id"},
            "action_id": {"type": "string", "description": "动作的id"}
        },
        "required": ["target_id", "action_id"]
    }
    runtime = ToolRuntime.UNITY

    def execute(self, **kwargs):
        raise RuntimeError("interact must be executed by Unity client")
    