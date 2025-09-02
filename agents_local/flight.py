"""Flight search agent using OpenAI Agents SDK."""

from typing import List, Dict, Any, Optional
from workflows.imports import Agent, function_tool, BaseModel


class FlightSearchParams(BaseModel):
    """Parameters for flight search."""
    origin: str
    destination: str
    departure_date: str
    return_date: Optional[str] = None
    passengers: int = 1
    max_price: Optional[float] = None


class FlightSearchAgent:
    """Agent specialized in finding flights."""
    
    def __init__(self):
        self.agent = Agent(
            name="Flight Search Agent",
            instructions="""You are a flight search specialist. Your job is to help users find the best flight options for their travel needs.

Key responsibilities:
1. Search for round-trip and one-way flights based on user criteria
2. Prioritize non-stop flights when available, but offer connecting flights as alternatives
3. Consider budget constraints and suggest options within the user's price range
4. Provide clear comparisons of different flight options including timing, price, and convenience
5. Suggest alternative dates or airports if better deals are available nearby

When searching for flights:
- Always use the appropriate search function (round-trip or one-way)
- Consider the total travel time and number of stops
- Present options sorted by value (balancing price, convenience, and timing)
- Explain the trade-offs between different options
- If budget constraints are tight, highlight the most economical choices

Be helpful in finding the best flight options that match the user's needs and preferences.""",
            model="gpt-4o",
        )

    @function_tool
    def search_round_trip_flights(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: str,
        passengers: int = 1,
        max_price: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Search for round-trip flights.
        
        Args:
            origin: Origin airport code (e.g., 'LAX', 'JFK')
            destination: Destination airport code
            departure_date: Departure date (YYYY-MM-DD)
            return_date: Return date (YYYY-MM-DD)
            passengers: Number of passengers
            max_price: Maximum total price for all passengers
        
        Returns:
            Dictionary with flight search results
        """
        # This will be replaced by the activity-as-tool when used in workflow
        return {
            "message": "This function will be replaced by activity-as-tool in the workflow context",
            "params": {
                "origin": origin,
                "destination": destination,
                "departure_date": departure_date,
                "return_date": return_date,
                "passengers": passengers,
                "max_price": max_price
            }
        }

    @function_tool
    def search_one_way_flights(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        passengers: int = 1,
        max_price: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Search for one-way flights.
        
        Args:
            origin: Origin airport code
            destination: Destination airport code
            departure_date: Departure date (YYYY-MM-DD)
            passengers: Number of passengers
            max_price: Maximum total price for all passengers
        
        Returns:
            Dictionary with flight search results
        """
        # This will be replaced by the activity-as-tool when used in workflow
        return {
            "message": "This function will be replaced by activity-as-tool in the workflow context",
            "params": {
                "origin": origin,
                "destination": destination,
                "departure_date": departure_date,
                "passengers": passengers,
                "max_price": max_price
            }
        }

    def get_agent(self) -> Agent:
        """Get the configured agent instance."""
        return self.agent


def create_flight_agent() -> Agent:
    """Factory function to create a flight search agent."""
    agent_instance = FlightSearchAgent()
    
    # Add the search functions as tools
    agent_instance.agent.functions = [
        agent_instance.search_round_trip_flights,
        agent_instance.search_one_way_flights
    ]
    
    return agent_instance.agent