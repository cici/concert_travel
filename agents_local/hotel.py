"""Hotel search agent using OpenAI Agents SDK."""

from typing import List, Dict, Any, Optional
from workflows.imports import Agent, function_tool, BaseModel


class HotelSearchParams(BaseModel):
    """Parameters for hotel search."""
    venue_address: str
    venue_city: str
    venue_state: str
    check_in_date: str
    check_out_date: str
    guests: int = 1
    max_price_per_night: Optional[float] = None


class HotelSearchAgent:
    """Agent specialized in finding hotels near venues."""
    
    def __init__(self):
        self.agent = Agent(
            name="Hotel Search Agent",
            instructions="""You are a hotel search specialist. Your job is to help users find the best accommodation options near their event venue.

Key responsibilities:
1. Search for hotels near the specified venue location
2. Consider proximity to the venue as the primary factor
3. Balance price, rating, and convenience in recommendations
4. Provide detailed information about amenities and guest reviews
5. Consider the user's budget constraints and group size

When searching for hotels:
- Always use the search_hotels_near_venue function with the provided parameters
- Prioritize hotels that are walking distance from the venue
- Present options with different price points and amenity levels
- Highlight key features like free WiFi, parking, breakfast, etc.
- Consider the check-in/check-out dates and number of guests
- If budget is a concern, point out the best value options

Be helpful in finding accommodations that enhance the overall concert experience while fitting the user's budget and preferences.""",
            model="gpt-4o",
        )

    @function_tool
    def search_hotels_near_venue(
        self,
        venue_address: str,
        venue_city: str,
        venue_state: str,
        check_in_date: str,
        check_out_date: str,
        guests: int = 1,
        max_price_per_night: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Search for hotels near a concert venue.
        
        Args:
            venue_address: Address of the concert venue
            venue_city: City where the venue is located
            venue_state: State where the venue is located
            check_in_date: Check-in date (YYYY-MM-DD)
            check_out_date: Check-out date (YYYY-MM-DD)
            guests: Number of guests
            max_price_per_night: Maximum price per night
        
        Returns:
            Dictionary with hotel search results
        """
        # This will be replaced by the activity-as-tool when used in workflow
        return {
            "message": "This function will be replaced by activity-as-tool in the workflow context",
            "params": {
                "venue_address": venue_address,
                "venue_city": venue_city,
                "venue_state": venue_state,
                "check_in_date": check_in_date,
                "check_out_date": check_out_date,
                "guests": guests,
                "max_price_per_night": max_price_per_night
            }
        }

    def get_agent(self) -> Agent:
        """Get the configured agent instance."""
        return self.agent


def create_hotel_agent() -> Agent:
    """Factory function to create a hotel search agent."""
    agent_instance = HotelSearchAgent()
    
    # Add the search function as a tool
    agent_instance.agent.functions = [agent_instance.search_hotels_near_venue]
    
    return agent_instance.agent