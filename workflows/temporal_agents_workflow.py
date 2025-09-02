"""Proper Temporal workflow with OpenAI Agents SDK integration."""

from dataclasses import dataclass
from datetime import timedelta
from typing import List, Dict, Any, Optional

import temporalio.workflow as workflow
from temporalio.common import RetryPolicy
from temporalio.contrib.openai_agents import temporal_openai_agents

# Import activities
from activities.mcp_client import call_ticketmaster_mcp, call_google_flights_mcp
from activities.hotels import search_hotels_near_venue


@dataclass
class TravelRequest:
    """User's travel request parameters."""
    artist: str
    city: str
    state_code: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    budget: Optional[float] = None
    origin_airport: Optional[str] = None
    guests: int = 1
    flexibility: bool = True


@dataclass
class ConcertSelection:
    """Selected concert details."""
    event_id: str
    name: str
    date: str
    venue_name: str
    venue_address: str
    venue_city: str
    venue_state: str
    price_range: Optional[Dict[str, Any]] = None


@dataclass
class TravelPlanResult:
    """Complete travel plan result."""
    concert: Optional[ConcertSelection] = None
    flights: List[Dict[str, Any]] = None
    hotels: List[Dict[str, Any]] = None
    total_estimated_cost: Optional[float] = None
    status: str = "in_progress"
    error: Optional[str] = None


@workflow.defn
class TemporalAgentsConcertWorkflow:
    """Concert travel workflow using Temporal OpenAI Agents integration."""
    
    def __init__(self) -> None:
        self.travel_request: Optional[TravelRequest] = None
        self.selected_concert: Optional[ConcertSelection] = None
        self.available_concerts: List[Dict[str, Any]] = []
        self.flight_options: List[Dict[str, Any]] = []
        self.hotel_options: List[Dict[str, Any]] = []
        self.end_workflow = False
        
        # Activity timeout
        self.activity_timeout = timedelta(minutes=2)

    @workflow.run
    async def run(self, request: TravelRequest) -> TravelPlanResult:
        """Main workflow entry point."""
        self.travel_request = request
        
        # Wait for workflow to end or continue as new
        await workflow.wait_condition(
            lambda: self.end_workflow or (
                workflow.info().is_continue_as_new_suggested() and 
                workflow.all_handlers_finished()
            )
        )
        
        if self.end_workflow:
            return self._create_final_result()
        
        # Continue as new if needed
        workflow.continue_as_new(request)

    @workflow.update
    async def search_concerts_with_agent(self) -> Dict[str, Any]:
        """Search for concerts using an AI agent."""
        if not self.travel_request:
            return {"error": "No travel request provided"}
        
        try:
            # Create concert search agent with activities as tools
            concert_agent = temporal_openai_agents.Agent(
                name="Concert Discovery Agent",
                instructions=f"""You are a concert discovery specialist. Help the user find concerts for {self.travel_request.artist} in {self.travel_request.city}.

Your task:
1. Search for concerts by the specified artist in the given city
2. If dates are provided, filter within that range
3. Present the results clearly with venue details and pricing
4. If no results are found, suggest alternatives or broader searches

Use the search_concerts tool to find events.""",
                tools=[
                    temporal_openai_agents.function_tool(
                        call_ticketmaster_mcp,
                        start_to_close_timeout=self.activity_timeout
                    )
                ]
            )
            
            # Create the search query
            search_query = f"Find concerts for {self.travel_request.artist} in {self.travel_request.city}"
            if self.travel_request.start_date:
                search_query += f" between {self.travel_request.start_date}"
                if self.travel_request.end_date:
                    search_query += f" and {self.travel_request.end_date}"
            
            # Run the agent
            runner = temporal_openai_agents.get_default_agent_runner()
            result = await runner.run(
                concert_agent,
                input=search_query
            )
            
            # For now, also call the activity directly to get structured results
            # In a real implementation, the agent would parse and return structured data
            direct_result = await workflow.execute_activity(
                call_ticketmaster_mcp,
                search_type="event",
                keyword=self.travel_request.artist,
                city=self.travel_request.city,
                state_code=self.travel_request.state_code,
                start_date=self.travel_request.start_date,
                end_date=self.travel_request.end_date,
                classification_name="Music",
                activity_options=workflow.ActivityOptions(
                    start_to_close_timeout=self.activity_timeout,
                    retry_policy=RetryPolicy(maximum_attempts=3)
                ),
            )
            
            if direct_result.get("success"):
                self.available_concerts = direct_result.get("events", [])
                return {
                    "success": True,
                    "concerts": self.available_concerts,
                    "message": f"Found {len(self.available_concerts)} concerts",
                    "agent_response": result.final_output if hasattr(result, 'final_output') else str(result)
                }
            else:
                return {
                    "success": False,
                    "error": direct_result.get("error", "Failed to search concerts")
                }
                
        except Exception as e:
            workflow.logger.error(f"Error in agent concert search: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    @workflow.update
    async def select_concert(self, event_id: str) -> Dict[str, Any]:
        """Select a specific concert from the search results."""
        try:
            # Find the selected concert
            selected_event = None
            for concert in self.available_concerts:
                if concert.get("id") == event_id:
                    selected_event = concert
                    break
            
            if not selected_event:
                return {
                    "success": False,
                    "error": "Concert not found in available options"
                }
            
            # Create concert selection
            venue = selected_event.get("venue", {})
            self.selected_concert = ConcertSelection(
                event_id=event_id,
                name=selected_event.get("name", ""),
                date=selected_event.get("date", ""),
                venue_name=venue.get("name", ""),
                venue_address=venue.get("address", ""),
                venue_city=venue.get("city", ""),
                venue_state=venue.get("state", ""),
                price_range=selected_event.get("price_ranges", [{}])[0] if selected_event.get("price_ranges") else None
            )
            
            return {
                "success": True,
                "selected_concert": {
                    "id": self.selected_concert.event_id,
                    "name": self.selected_concert.name,
                    "date": self.selected_concert.date,
                    "venue": {
                        "name": self.selected_concert.venue_name,
                        "address": self.selected_concert.venue_address,
                        "city": self.selected_concert.venue_city,
                        "state": self.selected_concert.venue_state
                    }
                },
                "message": "Concert selected successfully"
            }
            
        except Exception as e:
            workflow.logger.error(f"Error selecting concert: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    @workflow.update
    async def search_travel_with_agents(self) -> Dict[str, Any]:
        """Search for travel options using AI agents."""
        if not self.selected_concert:
            return {
                "success": False,
                "error": "No concert selected"
            }
        
        if not self.travel_request.origin_airport:
            return {
                "success": False,
                "error": "Origin airport not specified"
            }
        
        try:
            # Create travel planning agent
            travel_agent = temporal_openai_agents.Agent(
                name="Travel Planning Agent",
                instructions=f"""You are a travel planning specialist. Help find the best travel options for a concert trip.

Concert Details:
- Event: {self.selected_concert.name}
- Date: {self.selected_concert.date}
- Venue: {self.selected_concert.venue_name}
- Location: {self.selected_concert.venue_city}, {self.selected_concert.venue_state}

Travel Requirements:
- Origin: {self.travel_request.origin_airport}
- Guests: {self.travel_request.guests}
- Budget: ${self.travel_request.budget if self.travel_request.budget else 'Not specified'}

Your task:
1. Search for flights from origin to the concert destination
2. Find hotels near the venue
3. Consider the budget and group size
4. Present options with clear pricing and recommendations

Use the available tools to search for flights and hotels.""",
                tools=[
                    temporal_openai_agents.function_tool(
                        call_google_flights_mcp,
                        start_to_close_timeout=self.activity_timeout
                    ),
                    temporal_openai_agents.function_tool(
                        search_hotels_near_venue,
                        start_to_close_timeout=self.activity_timeout
                    )
                ]
            )
            
            # Get destination airport
            venue_city = self.selected_concert.venue_city.lower()
            destination_airport = self._get_airport_code_for_city(venue_city)
            
            # Run travel search in parallel (direct activity calls for structured data)
            flight_task = workflow.execute_activity(
                call_google_flights_mcp,
                origin=self.travel_request.origin_airport,
                destination=destination_airport,
                departure_date=self.selected_concert.date,
                return_date=self._calculate_return_date(self.selected_concert.date),
                passengers=self.travel_request.guests,
                activity_options=workflow.ActivityOptions(
                    start_to_close_timeout=self.activity_timeout,
                    retry_policy=RetryPolicy(maximum_attempts=3)
                ),
            )
            
            hotel_task = workflow.execute_activity(
                search_hotels_near_venue,
                venue_address=self.selected_concert.venue_address,
                venue_city=self.selected_concert.venue_city,
                venue_state=self.selected_concert.venue_state,
                check_in_date=self.selected_concert.date,
                check_out_date=self._calculate_return_date(self.selected_concert.date),
                guests=self.travel_request.guests,
                max_price_per_night=self._calculate_max_hotel_price(),
                activity_options=workflow.ActivityOptions(
                    start_to_close_timeout=self.activity_timeout,
                    retry_policy=RetryPolicy(maximum_attempts=3)
                ),
            )
            
            # Wait for both searches to complete
            flight_result, hotel_result = await workflow.gather(flight_task, hotel_task)
            
            # Store results
            if flight_result.get("success"):
                self.flight_options = flight_result.get("flights", [])
            
            if hotel_result.get("success"):
                self.hotel_options = hotel_result.get("hotels", [])
            
            # Also run the agent for AI-powered recommendations
            travel_query = f"Find the best travel options for this concert trip. Show flights and hotels with recommendations."
            
            runner = temporal_openai_agents.get_default_agent_runner()
            agent_result = await runner.run(
                travel_agent,
                input=travel_query
            )
            
            return {
                "success": True,
                "flights": self.flight_options,
                "hotels": self.hotel_options,
                "message": f"Found {len(self.flight_options)} flights and {len(self.hotel_options)} hotels",
                "agent_recommendations": agent_result.final_output if hasattr(agent_result, 'final_output') else str(agent_result)
            }
            
        except Exception as e:
            workflow.logger.error(f"Error in agent travel search: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    @workflow.update
    async def finalize_plan(self) -> TravelPlanResult:
        """Finalize the travel plan and end the workflow."""
        self.end_workflow = True
        return self._create_final_result()

    @workflow.query
    def get_current_status(self) -> Dict[str, Any]:
        """Get current workflow status."""
        return {
            "has_request": self.travel_request is not None,
            "has_concerts": len(self.available_concerts) > 0,
            "has_selection": self.selected_concert is not None,
            "has_flights": len(self.flight_options) > 0,
            "has_hotels": len(self.hotel_options) > 0,
            "concerts_found": len(self.available_concerts),
            "flights_found": len(self.flight_options),
            "hotels_found": len(self.hotel_options)
        }

    def _create_final_result(self) -> TravelPlanResult:
        """Create the final travel plan result."""
        total_cost = None
        if self.selected_concert and self.flight_options and self.hotel_options:
            # Calculate estimated total cost
            flight_cost = min(f.get("total_price", 999999) for f in self.flight_options) if self.flight_options else 0
            hotel_cost = min(h.get("total_cost", 999999) for h in self.hotel_options) if self.hotel_options else 0
            concert_cost = 0
            if self.selected_concert.price_range:
                concert_cost = self.selected_concert.price_range.get("min", 0) * self.travel_request.guests
            
            total_cost = flight_cost + hotel_cost + concert_cost
        
        return TravelPlanResult(
            concert=self.selected_concert,
            flights=self.flight_options,
            hotels=self.hotel_options,
            total_estimated_cost=total_cost,
            status="completed" if self.selected_concert else "incomplete"
        )

    def _get_airport_code_for_city(self, city: str) -> str:
        """Get airport code for a city (simplified mapping)."""
        city_to_airport = {
            "los angeles": "LAX",
            "new york": "JFK",
            "chicago": "ORD",
            "san francisco": "SFO",
            "miami": "MIA",
            "seattle": "SEA",
            "boston": "BOS",
            "denver": "DEN",
            "atlanta": "ATL",
            "las vegas": "LAS"
        }
        return city_to_airport.get(city, "LAX")  # Default to LAX

    def _calculate_return_date(self, concert_date: str) -> str:
        """Calculate return date (day after concert)."""
        try:
            from datetime import datetime, timedelta
            date = datetime.strptime(concert_date, "%Y-%m-%d")
            return (date + timedelta(days=1)).strftime("%Y-%m-%d")
        except (ValueError, TypeError):
            # Fallback - return same date
            return concert_date

    def _calculate_max_hotel_price(self) -> Optional[float]:
        """Calculate maximum hotel price based on budget."""
        if not self.travel_request or not self.travel_request.budget:
            return None
        
        # Reserve 60% of budget for flights and concert, 40% for hotels
        hotel_budget = self.travel_request.budget * 0.4
        return hotel_budget / 2  # Assume 2 nights average