

from src.model.tool import ToolRegistry

from src.tool.local.basic.get_time import GetTimeTool

from src.tool.unity.perception.perceive_environment import PerceiveEnvironmentTool
from src.tool.unity.action.move_to_target import MoveToTargetTool
from src.tool.unity.action.interact import InteractTool


tool_manager = ToolRegistry()

#local tools
tool_manager.register(GetTimeTool())

#unity perception tools
tool_manager.register(PerceiveEnvironmentTool())

#unity action tools
tool_manager.register(MoveToTargetTool())
tool_manager.register(InteractTool())





if __name__ == "__main__":
    pass