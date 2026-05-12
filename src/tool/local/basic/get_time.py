

from datetime import datetime

from src.model.tool import BaseTool, ToolRuntime


class GetTimeTool(BaseTool):
    name = "get_time"
    description = "获取当前时间"
    input_schema = {
        "type": "object",
        "properties": {},
        "required": []
    }
    runtime = ToolRuntime.AGENT

    def execute(self):
        current_time = datetime.now().isoformat()
        return self.success_response(current_time)