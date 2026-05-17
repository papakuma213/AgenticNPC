

from src.model.tool import ToolRegistry

from src.tool.local.basic.get_time import GetTimeTool

from src.tool.unity.perception.perceive_environment import PerceiveEnvironmentTool


tool_manager = ToolRegistry()

tool_manager.register(GetTimeTool())

tool_manager.register(PerceiveEnvironmentTool())





if __name__ == "__main__":
    pass