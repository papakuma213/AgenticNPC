

from src.model.tool import ToolRegistry

from src.tool.local.basic.get_time import GetTimeTool


tool_manager = ToolRegistry()

tool_manager.register(GetTimeTool())





if __name__ == "__main__":
    pass