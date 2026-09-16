from typing import Dict, List, Optional
from orka_agents.base import BaseAgent, AgentRole
from orka_agents.planner import PlannerAgent
from orka_agents.coder import CoderAgent
from orka_agents.qa import QAAgent

class AgentRegistry:
    """
    Central repository tracking active agent capabilities, registered plugins,
    and role mappings across the ORKA platform.
    """

    def __init__(self):
        self._registry: Dict[str, BaseAgent] = {}
        self._role_map: Dict[AgentRole, List[BaseAgent]] = {role: [] for role in AgentRole}
        self.register_default_team()

    def register_agent(self, agent: BaseAgent) -> None:
        self._registry[agent.agent_id] = agent
        if agent not in self._role_map[agent.role]:
            self._role_map[agent.role].append(agent)

    def get_agent(self, agent_id: str) -> Optional[BaseAgent]:
        return self._registry.get(agent_id)

    def get_agents_by_role(self, role: AgentRole) -> List[BaseAgent]:
        return self._role_map.get(role, [])

    def register_default_team(self) -> None:
        self.register_agent(PlannerAgent())
        self.register_agent(CoderAgent())
        self.register_agent(QAAgent())
