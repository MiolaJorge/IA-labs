"""DBA on-call crew: monitor -> tuner -> reviewer. Read-only; the output is a change ticket.

Usage: python crew.py AdventureWorks2022
Env:   OPENAI_API_KEY (or another LLM supported by CrewAI), SQL_CONN (read-only login)
"""
import sys
from pathlib import Path

import yaml
from crewai import Agent, Crew, Process, Task

from tools import get_plan, run_diagnostic

CFG = Path(__file__).parent / "config"
agents_cfg = yaml.safe_load((CFG / "agents.yaml").read_text(encoding="utf-8"))
tasks_cfg = yaml.safe_load((CFG / "tasks.yaml").read_text(encoding="utf-8"))

TOOLS = {"monitor": [run_diagnostic], "tuner": [get_plan], "reviewer": []}

agents = {name: Agent(**cfg, tools=TOOLS[name], allow_delegation=False, verbose=True)
          for name, cfg in agents_cfg.items()}

tasks = []
for name, cfg in tasks_cfg.items():
    cfg = dict(cfg)
    agent = agents[cfg.pop("agent")]
    tasks.append(Task(**cfg, agent=agent, context=tasks[-1:] or None))

crew = Crew(agents=list(agents.values()), tasks=tasks, process=Process.sequential, verbose=True)

if __name__ == "__main__":
    db = sys.argv[1] if len(sys.argv) > 1 else "AdventureWorks2022"
    result = crew.kickoff(inputs={"database": db})
    Path("change_ticket.md").write_text(str(result), encoding="utf-8")
    print("\nChange ticket written to change_ticket.md")
