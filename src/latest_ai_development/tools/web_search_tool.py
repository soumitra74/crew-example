import os

from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
import requests


class WebSearchInput(BaseModel):
    """Input schema for WebSearchTool."""
    query: str = Field(..., description="The search query to find news articles and sources.")


class WebSearchTool(BaseTool):
    name: str = "Web Search Tool"
    description: str = (
        "A tool to search for recent news articles, research papers, and official announcements "
        "related to AI developments. Use this to find credible source links for news items. "
        "Provide a specific search query about the AI topic you're researching."
    )
    args_schema: Type[BaseModel] = WebSearchInput

    def _run(self, query: str) -> str:
        """
        Search the live web via the Tavily API and return a formatted list
        of real sources (title, URL, and a short summary) for the query.
        """
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            return "Error: TAVILY_API_KEY is not set in the environment."

        try:
            response = requests.post(
                "https://api.tavily.com/search",
                json={
                    "api_key": api_key,
                    "query": query,
                    "search_depth": "advanced",
                    "max_results": 5,
                },
                timeout=20,
            )
            response.raise_for_status()
            results = response.json().get("results", [])

            if not results:
                return f"No recent sources found for '{query}'. Please try a different search term."

            formatted = [f"Found the following sources for '{query}':\n"]
            for i, item in enumerate(results, 1):
                title = item.get("title", "Untitled")
                url = item.get("url", "")
                content = (item.get("content") or "").strip()
                summary = f"{content[:300]}..." if len(content) > 300 else content
                formatted.append(f"{i}. {title}\n   URL: {url}\n   Summary: {summary}\n")

            return "\n".join(formatted)

        except requests.exceptions.RequestException as e:
            return f"Error searching for sources: {str(e)}"
