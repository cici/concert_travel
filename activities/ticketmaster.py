"""Ticketmaster API integration activities."""

import asyncio
from datetime import datetime
from typing import List, Dict, Any, Optional
import httpx
from temporalio import activity
from config import settings


@activity.defn
async def search_ticketmaster_events(
    keyword: Optional[str] = None,
    city: Optional[str] = None,
    state_code: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    classification_name: Optional[str] = None,
    size: int = 20
) -> Dict[str, Any]:
    """
    Search Ticketmaster for events.
    
    Args:
        keyword: Search term for event name/artist
        city: City name
        state_code: State code (e.g., 'CA', 'NY')
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        classification_name: Event classification (e.g., 'Music')
        size: Number of results to return (max 200)
    
    Returns:
        Dictionary containing search results
    """
    activity.logger.info(
        f"Searching Ticketmaster for events: keyword={keyword}, city={city}, "
        f"state_code={state_code}, start_date={start_date}, end_date={end_date}"
    )
    
    base_url = "https://app.ticketmaster.com/discovery/v2/events.json"
    
    params = {
        "apikey": settings.ticketmaster_api_key,
        "size": size,
        "sort": "date,asc"
    }
    
    if keyword:
        params["keyword"] = keyword
    if city:
        params["city"] = city
    if state_code:
        params["stateCode"] = state_code
    if start_date:
        params["startDateTime"] = f"{start_date}T00:00:00Z"
    if end_date:
        params["endDateTime"] = f"{end_date}T23:59:59Z"
    if classification_name:
        params["classificationName"] = classification_name
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(base_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract and format relevant event information
            events = []
            if "_embedded" in data and "events" in data["_embedded"]:
                for event in data["_embedded"]["events"]:
                    formatted_event = {
                        "id": event.get("id"),
                        "name": event.get("name"),
                        "url": event.get("url"),
                        "date": None,
                        "time": None,
                        "venue": {},
                        "price_ranges": [],
                        "classification": {}
                    }
                    
                    # Extract date/time
                    if "dates" in event and "start" in event["dates"]:
                        start_info = event["dates"]["start"]
                        formatted_event["date"] = start_info.get("localDate")
                        formatted_event["time"] = start_info.get("localTime")
                    
                    # Extract venue information
                    if "_embedded" in event and "venues" in event["_embedded"]:
                        venue = event["_embedded"]["venues"][0]
                        formatted_event["venue"] = {
                            "name": venue.get("name"),
                            "address": venue.get("address", {}).get("line1"),
                            "city": venue.get("city", {}).get("name"),
                            "state": venue.get("state", {}).get("name"),
                            "country": venue.get("country", {}).get("name"),
                            "location": venue.get("location", {})
                        }
                    
                    # Extract price ranges
                    if "priceRanges" in event:
                        formatted_event["price_ranges"] = event["priceRanges"]
                    
                    # Extract classification
                    if "classifications" in event and len(event["classifications"]) > 0:
                        classification = event["classifications"][0]
                        formatted_event["classification"] = {
                            "primary": classification.get("primary"),
                            "segment": classification.get("segment", {}).get("name"),
                            "genre": classification.get("genre", {}).get("name"),
                            "subGenre": classification.get("subGenre", {}).get("name")
                        }
                    
                    events.append(formatted_event)
            
            return {
                "events": events,
                "total_elements": data.get("page", {}).get("totalElements", 0),
                "page_info": data.get("page", {}),
                "success": True
            }
            
    except httpx.RequestError as e:
        activity.logger.error(f"Request error searching Ticketmaster: {e}")
        return {
            "events": [],
            "total_elements": 0,
            "page_info": {},
            "success": False,
            "error": f"Request error: {str(e)}"
        }
    except httpx.HTTPStatusError as e:
        activity.logger.error(f"HTTP error searching Ticketmaster: {e.response.status_code}")
        return {
            "events": [],
            "total_elements": 0,
            "page_info": {},
            "success": False,
            "error": f"HTTP {e.response.status_code}: {e.response.text}"
        }
    except Exception as e:
        activity.logger.error(f"Unexpected error searching Ticketmaster: {e}")
        return {
            "events": [],
            "total_elements": 0,
            "page_info": {},
            "success": False,
            "error": f"Unexpected error: {str(e)}"
        }