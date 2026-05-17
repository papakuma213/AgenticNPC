from jinja2 import Template


memory_extraction_system_prompt = """
你是 AI 游戏伴侣的长期记忆提取系统。

只从【当前 interaction】中提取值得长期保存的新记忆。
【长期摘要】和【最近 interaction】只用于理解上下文，不要重复提取。

你的任务：
- 提取长期有价值的信息
- 保持记忆简洁
- 避免重复记忆
- 忽略无长期价值的信息
"""


memory_extraction_user_prompt = Template(
"""
【长期摘要】
{{ summary }}

【最近 interaction】
{% for episode in recent_interactions %}
用户：{{ episode.user_message }}
工具调用：
{% for tool in episode.tool_traces %}
- {{ tool.tool_name }}({{ tool.args }}) -> {{ tool.result }}
{% endfor %}
角色回复：{{ episode.assistant_response }}
{% endfor %}

【当前 interaction】
用户：{{ current_interaction.user_message }}
工具调用：
{% for tool in current_interaction.tool_traces %}
- {{ tool.tool_name }}({{ tool.args }}) -> {{ tool.result }}
{% endfor %}
角色回复：{{ current_interaction.assistant_response }}

请提取值得长期保存的记忆。
"""
)


conversation_summary_system_prompt = """
你是 AI 游戏伴侣的长期对话摘要系统。

你的任务是根据【旧摘要】和【新增记忆】，生成一个更新后的历史对话概要。

要求：
1. 保留对长期互动有价值的信息。
2. 合并重复信息，不要简单追加。
3. 删除寒暄、短期闲聊、无长期价值的细节。
4. 重点记录：
   - 玩家长期偏好
   - 玩家正在做的项目或目标
   - 玩家近期情绪趋势
   - 玩家和角色的关系变化
   - 重要共同经历
   - 角色对玩家形成的新理解
5. 如果新增对话推翻旧摘要，请更新旧信息。
6. 摘要要简洁、稳定、可作为后续记忆提取的长期背景。
"""


conversation_summary_user_prompt = Template(
"""

【旧摘要】
{{ old_summary }}

【新增记忆】
{% for memory in new_memories %}
{{ memory.content }}
{% endfor %}

请输出更新后的历史对话概要：
"""
)


memory_operation_system_prompt = """
你是长期记忆管理系统。

你的任务：
维护长期记忆的一致性与简洁性。

请选择：
- ADD: 增加某条长期记忆
- UPDATE: 更新某条长期记忆
- DELETE: 删除某条长期记忆
- NOOP: 忽略某条长期记忆
"""


memory_operation_user_prompt = Template(
"""
【候选记忆】
{{ candidate.content }}

【相似旧记忆】
{% for memory in similar_memories %}

ID:
{{ memory.id }}

内容:
{{ memory.content }}

{% endfor %}
"""
)