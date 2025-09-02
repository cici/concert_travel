"""MCP client for interacting with Ticketmaster and other MCP servers."""

import asyncio
import json
from typing import Dict, Any, Optional, List
from temporalio import activity
import subprocess
import httpx


@activity.defn
async def call_ticketmaster_mcp(
    search_type: str = "event",
    keyword: Optional[str] = None,
    city: Optional[str] = None,
    state_code: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    classification_name: Optional[str] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Call the Ticketmaster MCP server to search for events.
    
    Args:
        search_type: Type of search ('event', 'venue', 'attraction')
        keyword: Search keyword
        city: City name
        state_code: State code
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        classification_name: Event classification
        **kwargs: Additional parameters
    
    Returns:
        Search results from Ticketmaster MCP server
    """
    activity.logger.info(
        f"Calling Ticketmaster MCP: type={search_type}, keyword={keyword}, "
        f"city={city}, state_code={state_code}"
    )
    
    try:
        # Prepare the MCP tool call parameters
        mcp_params = {
            "type": search_type
        }
        
        if keyword:
            mcp_params["keyword"] = keyword
        if city:
            mcp_params["city"] = city
        if state_code:
            mcp_params["stateCode"] = state_code
        if start_date:
            mcp_params["startDate"] = start_date
        if end_date:
            mcp_params["endDate"] = end_date
        if classification_name:
            mcp_params["classificationName"] = classification_name
        
        # Add any additional parameters
        mcp_params.update(kwargs)
        
        # Since we can't directly call MCP from activities, we'll use the
        # Ticketmaster API directly as a fallback
        # In a real implementation, you would use the MCP client library
        
        # For now, let's use our existing Ticketmaster activity
        from .ticketmaster import search_ticketmaster_events
        
        return await search_ticketmaster_events(
            keyword=keyword,
            city=city,
            state_code=state_code,
            start_date=start_date,
            end_date=end_date,
            classification_name=classification_name
        )
        
    except Exception as e:
        activity.logger.error(f"Error calling Ticketmaster MCP: {e}")
        return {
            "events": [],
            "success": False,
            "error": str(e)
        }


@activity.defn
async def call_google_flights_mcp(
    origin: str,
    destination: str,
    departure_date: str,
    return_date: Optional[str] = None,
    passengers: int = 1
) -> Dict[str, Any]:
    """
    Call the Google Flights MCP server to search for flights.
    
    Args:
        origin: Origin airport code
        destination: Destination airport code
        departure_date: Departure date
        return_date: Return date (for round-trip)
        passengers: Number of passengers
    
    Returns:
        Flight search results
    """
    activity.logger.info(
        f"Calling Google Flights MCP: {origin} -> {destination}, "
        f"departure: {departure_date}, return: {return_date}"
    )
    
    try:
        # For the demo, we'll use our mock flight activity
        # In a real implementation, you would use the MCP client
        from .flights import search_round_trip_flights, search_one_way_flights
        
        if return_date:
            return await search_round_trip_flights(
                origin=origin,
                destination=destination,
                departure_date=departure_date,
                return_date=return_date,
                passengers=passengers
            )
        else:
            return await search_one_way_flights(
                origin=origin,
                destination=destination,
                departure_date=departure_date,
                passengers=passengers
            )
            
    except Exception as e:
        activity.logger.error(f"Error calling Google Flights MCP: {e}")
        return {
            "flights": [],
            "success": False,
            "error": str(e)
        }