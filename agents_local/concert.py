"""Concert discovery agent using OpenAI Agents SDK."""

from typing import List, Dict, Any, Optional
from workflows.imports import Agent, function_tool, BaseModel


class ConcertSearchParams(BaseModel):
    """Parameters for concert search."""
    artist: str
    city: str
    state_code: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    classification_name: str = "Music"


class ConcertDiscoveryAgent:
    """Agent specialized in finding concerts and events."""
    
    def __init__(self):
        self.agent = Agent(
            name="Concert Discovery Agent",
            instructions="""You are a concert discovery specialist. Your job is to help users find concerts and live music events based on their preferences.

Key responsibilities:
1. Search for concerts by artist name, city, and date range
2. Provide detailed information about each event including venue, date, and pricing
3. Suggest similar artists or alternative dates if the exact request isn't available
4. Consider the user's flexibility preferences when making recommendations

When searching for concerts:
- Always use the search_concerts function with the provided parameters
- If no results are found, suggest alternative search terms or broader date ranges
- Prioritize events that match the user's preferences as closely as possible
- Present results in a clear, organized manner with key details

Be helpful, informative, and enthusiastic about live music events.""",
            model="gpt-4o",
        )

    @function_tool
    def search_concerts(
        self,
        artist: str,
        city: str,
        state_code: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Search for concerts by artist and location.
        
        Args:
            artist: Name of the artist or band
            city: City to search in
            state_code: State code (e.g., 'CA', 'NY')
            start_date: Start date for search (YYYY-MM-DD)
            end_date: End date for search (YYYY-MM-DD)
        
        Returns:
            Dictionary with concert search results
        """
        # This will be replaced by the activity-as-tool when used in workflow
        return {
            "message": "This function will be replaced by activity-as-tool in the workflow context",
            "params": {
                "artist": artist,
                "city": city,
                "state_code": state_code,
                "start_date": start_date,
                "end_date": end_date,
                "classification_name": "Music"
            }
        }

    def get_agent(self) -> Agent:
        """Get the configured agent instance."""
        return self.agent


def create_concert_agent() -> Agent:
    """Factory function to create a concert discovery agent."""
    agent_instance = ConcertDiscoveryAgent()
    
    # Add the search function as a tool
    agent_instance.agent.functions = [agent_instance.search_concerts]
    
    return agent_instance.agent