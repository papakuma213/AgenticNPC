

from src.model.tool import BaseTool, ToolRuntime


class MoveToTargetTool(BaseTool):
    name = "move_to_target"
    description = "移动到某个目标处，该目标必须是已经被感知到的物体。"
    input_schema = {
        "type": "object",
        "properties": {"target_id": {"type": "string", "description": "目标的id"}},
        "required": ["target_id"]
    }
    runtime = ToolRuntime.UNITY

    def execute(self, **kwargs):
        raise RuntimeError("perceive_environment must be executed by Unity client")