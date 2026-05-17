

from src.model.tool import BaseTool, ToolRuntime


class PerceiveEnvironmentTool(BaseTool):
    name = "perceive_environment"
    description = "感知周围环境"
    input_schema = {
        "type": "object",
        "properties": {},
        "required": []
    }
    runtime = ToolRuntime.UNITY

    def execute(self, **kwargs):
        raise RuntimeError("perceive_environment must be executed by Unity client")