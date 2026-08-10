import os

from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
from .tools import WebSearchTool
# If you want to run a snippet of code before or after the crew starts,
# you can use the @before_kickoff and @after_kickoff decorators
# https://docs.crewai.com/concepts/crews#example-crew-class-with-decorators

@CrewBase
class LatestAiDevelopment():
    """LatestAiDevelopment crew"""

    agents: List[BaseAgent]
    tasks: List[Task]

    def __init__(self):
        # Toggle between a local Ollama model and Claude via LLM_PROVIDER in .env
        # ("local" or "claude"). Local requires Ollama running with the model
        # pulled, e.g. `ollama pull gemma3:4b`.
        provider = os.getenv("LLM_PROVIDER", "local").strip().lower()

        if provider == "claude":
            self.llm = LLM(model=os.getenv("CLAUDE_MODEL", "claude-haiku-4-5-20251001"))
            self.report_filename = os.getenv("CLAUDE_REPORT", "haiku4.5.txt")
        else:
            # Prefer ollama_chat/ over ollama/. LiteLLM's ollama completion
            # path (ollama_pt) crashes with IndexError after tool turns when
            # the message list ends on an assistant message — common in
            # CrewAI's ReAct loop. The chat API accepts message history
            # directly and avoids that prompt template.
            model = os.getenv("OLLAMA_MODEL", "ollama_chat/llama3.2")
            if model.startswith("ollama/") and not model.startswith("ollama_chat/"):
                model = "ollama_chat/" + model[len("ollama/"):]

            self.llm = LLM(
                model=model,
                base_url=os.getenv("OLLAMA_API_BASE", "http://localhost:11434"),
                # Ollama defaults to a small context window (often 2048-4096
                # tokens) that easily gets overrun by tool/search results,
                # causing the model to lose track and fall back on stale
                # training data. Raise it so real search context survives.
                num_ctx=int(os.getenv("OLLAMA_NUM_CTX", "16384")),
                # Without an explicit cap, the model sometimes cuts a long
                # multi-section report short with a lazy "continue in the
                # same format" placeholder instead of writing everything out.
                max_tokens=int(os.getenv("OLLAMA_MAX_TOKENS", "8192")),
            )
            self.report_filename = os.getenv("OLLAMA_REPORT", "llama3.2.txt")

        self.web_search_tool = WebSearchTool()

    # Learn more about YAML configuration files here:
    # Agents: https://docs.crewai.com/concepts/agents#yaml-configuration-recommended
    # Tasks: https://docs.crewai.com/concepts/tasks#yaml-configuration-recommended
    
    # If you would like to add tools to your agents, you can learn more about it here:
    # https://docs.crewai.com/concepts/agents#agent-tools
    @agent
    def researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['researcher'], # type: ignore[index]
            llm=self.llm,
            tools=[self.web_search_tool],
            verbose=True
        )

    @agent
    def reporting_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config['reporting_analyst'], # type: ignore[index]
            llm=self.llm,
            verbose=True
        )

    # To learn more about structured task outputs,
    # task dependencies, and task callbacks, check out the documentation:
    # https://docs.crewai.com/concepts/tasks#overview-of-a-task
    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_task'], # type: ignore[index]
        )

    @task
    def reporting_task(self) -> Task:
        return Task(
            config=self.tasks_config['reporting_task'], # type: ignore[index]
            output_file=self.report_filename
        )

    @crew
    def crew(self) -> Crew:
        """Creates the LatestAiDevelopment crew"""
        # To learn how to add knowledge sources to your crew, check out the documentation:
        # https://docs.crewai.com/concepts/knowledge#what-is-knowledge

        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
            # process=Process.hierarchical, # In case you wanna use that instead https://docs.crewai.com/how-to/Hierarchical/
        )
