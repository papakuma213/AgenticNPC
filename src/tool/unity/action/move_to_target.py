

from src.model.tool import BaseTool, ToolRuntime


class MoveToTargetTool(BaseTool):
    name = "move_to_target"
    description = "移动到某个目标处，请确保该目标存在。"
    input_schema = {
        "type": "object",
        "properties": {"target_id": {"type": "string", "description": "目标的id"}},
        "required": ["target_id"]
    }
    runtime = ToolRuntime.UNITY

    def execute(self, **kwargs):
        raise RuntimeError("perceive_environment must be executed by Unity client")