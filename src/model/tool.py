from enum import Enum
from pydantic import BaseModel
from typing import Literal, ClassVar, Optional, Any, Dict, List, Union
from abc import ABC, abstractmethod
import json

from src.log.logging_config import setup_logger


logger = setup_logger("tool")


class ToolName(str, Enum):
    get_time = "get_time"
    perceive_environment = "perceive_environment"
    move_to_target = "move_to_target"
    interact = "interact"


class ToolRuntime(str, Enum):
    AGENT = "agent"
    UNITY = "unity"


class ToolResult(BaseModel):
    ok: bool
    output: Optional[Any] = None
    error: Optional[Any] = None


class BaseTool(BaseModel, ABC):
    name: ClassVar[str]
    description: ClassVar[str]
    input_schema: ClassVar[Optional[dict]] = None
    runtime: ClassVar[ToolRuntime] = ToolRuntime.AGENT


    def __call__(self, **kwargs) -> Any:
        return self.execute(**kwargs)
    
    @abstractmethod
    def execute(self, **kwargs) -> Any:
        """
        使用给定参数执行工具
        """

    def success_response(self, data: Union[Dict[str, Any], str]) -> ToolResult:
        if isinstance(data, str):
            text = data
        else:
            text = json.dumps(data, indent=2)

        logger.info(f"工具{self.__class__.__name__}调用成功")
        return ToolResult(ok=True, output=text)
    
    def fail_response(self, msg: str) -> ToolResult:
        logger.error(f"工具{self.__class__.__name__}调用失败: {msg}")
        return ToolResult(ok=False, error=msg)

    def to_dict(self) -> Dict:
        """
        将工具转换为可以用于anthropic函数调用的形式
        """

        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema
        }



class ToolRegistry:
    def __init__(self):
        self.tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool):
        logger.info(f"注册工具: {tool.name}")
        self.tools[tool.name] = tool

    def get(self, name: str) -> BaseTool:
        if name not in self.tools:
            logger.error(f"未知工具: {name}")
        return self.tools[name]
    
    def get_toollist(self, names: List[str]):
        return [self.tools[name] for name in names]
    
    def to_dict(self, names: List[str]) -> List[dict]:
        return [self.tools[name].to_dict() for name in names]