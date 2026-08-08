from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
import requests
from bs4 import BeautifulSoup
import re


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
        Search for recent news articles and sources related to the query.
        Returns a formatted list of sources with links.
        """
        try:
            # For demonstration purposes, we'll return a structured response
            # In a real implementation, you would integrate with a search API
            # like Google Custom Search, Bing Search, or DuckDuckGo
            
            # This is a placeholder implementation
            # You would need to add actual search API integration here
            
            search_results = self._mock_search_results(query)
            
            if search_results:
                return f"Found the following sources for '{query}':\n\n{search_results}"
            else:
                return f"No recent sources found for '{query}'. Please try a different search term."
                
        except Exception as e:
            return f"Error searching for sources: {str(e)}"
    
    def _mock_search_results(self, query: str) -> str:
        """
        Mock search results for demonstration.
        In a real implementation, replace this with actual API calls.
        """
        # This is a placeholder - you would integrate with real search APIs
        mock_sources = {
            "AI news": [
                "https://www.technologyreview.com/2024/01/15/ai-breakthroughs/",
                "https://www.nature.com/articles/s41586-024-ai-advances",
                "https://www.science.org/doi/10.1126/science.ai-developments"
            ],
            "machine learning": [
                "https://arxiv.org/abs/2024.01234",
                "https://www.researchgate.net/publication/ai-ml-advances",
                "https://www.techcrunch.com/2024/01/ml-breakthroughs/"
            ],
            "deep learning": [
                "https://www.nature.com/articles/s41586-024-deep-learning",
                "https://arxiv.org/abs/2024.05678",
                "https://www.sciencedaily.com/releases/2024/deep-learning/"
            ],
            "natural language processing": [
                "https://www.aclweb.org/anthology/2024.nlp-advances",
                "https://www.researchgate.net/publication/nlp-breakthroughs",
                "https://www.technologyreview.com/2024/01/nlp-developments/"
            ],
            "quantum computing": [
                "https://www.nature.com/articles/s41586-024-quantum-ai",
                "https://arxiv.org/abs/2024.quantum-ai",
                "https://www.science.org/doi/10.1126/science.quantum-computing"
            ]
        }
        
        # Find the best matching category
        best_match = None
        for category in mock_sources.keys():
            if category.lower() in query.lower():
                best_match = category
                break
        
        if best_match:
            sources = mock_sources[best_match]
            result = f"Recent sources for {best_match}:\n"
            for i, source in enumerate(sources, 1):
                result += f"{i}. {source}\n"
            return result
        else:
            return "No specific sources found. Consider searching for: AI news, machine learning, deep learning, natural language processing, or quantum computing."
