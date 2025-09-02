"""Flight search activities using Google Flights-style search."""

import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import json
from temporalio import activity


@activity.defn
async def search_round_trip_flights(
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
        departure_date: Departure date in YYYY-MM-DD format
        return_date: Return date in YYYY-MM-DD format
        passengers: Number of passengers
        max_price: Maximum price filter
    
    Returns:
        Dictionary containing flight search results
    """
    activity.logger.info(
        f"Searching round-trip flights: {origin} -> {destination}, "
        f"departure: {departure_date}, return: {return_date}, passengers: {passengers}"
    )
    
    # Since we don't have access to real flight APIs for the demo,
    # we'll simulate flight search results with realistic data
    await asyncio.sleep(1)  # Simulate API call delay
    
    try:
        # Mock flight data based on common routes and realistic prices
        mock_flights = [
            {
                "id": "flight_001",
                "airline": "American Airlines",
                "flight_number": "AA 2847",
                "price": 450,
                "currency": "USD",
                "outbound": {
                    "departure_airport": origin,
                    "arrival_airport": destination,
                    "departure_time": f"{departure_date}T08:00:00",
                    "arrival_time": f"{departure_date}T11:30:00",
                    "duration": "3h 30m",
                    "stops": 0
                },
                "return": {
                    "departure_airport": destination,
                    "arrival_airport": origin,
                    "departure_time": f"{return_date}T15:00:00",
                    "arrival_time": f"{return_date}T18:30:00",
                    "duration": "3h 30m",
                    "stops": 0
                },
                "booking_class": "Economy",
                "baggage": "1 carry-on included"
            },
            {
                "id": "flight_002",
                "airline": "Delta Air Lines",
                "flight_number": "DL 1503",
                "price": 520,
                "currency": "USD",
                "outbound": {
                    "departure_airport": origin,
                    "arrival_airport": destination,
                    "departure_time": f"{departure_date}T10:30:00",
                    "arrival_time": f"{departure_date}T14:15:00",
                    "duration": "3h 45m",
                    "stops": 0
                },
                "return": {
                    "departure_airport": destination,
                    "arrival_airport": origin,
                    "departure_time": f"{return_date}T19:30:00",
                    "arrival_time": f"{return_date}T23:15:00",
                    "duration": "3h 45m",
                    "stops": 0
                },
                "booking_class": "Economy",
                "baggage": "1 carry-on included"
            },
            {
                "id": "flight_003",
                "airline": "United Airlines",
                "flight_number": "UA 6729",
                "price": 380,
                "currency": "USD",
                "outbound": {
                    "departure_airport": origin,
                    "arrival_airport": destination,
                    "departure_time": f"{departure_date}T06:00:00",
                    "arrival_time": f"{departure_date}T12:45:00",
                    "duration": "6h 45m",
                    "stops": 1
                },
                "return": {
                    "departure_airport": destination,
                    "arrival_airport": origin,
                    "departure_time": f"{return_date}T13:00:00",
                    "arrival_time": f"{return_date}T19:45:00",
                    "duration": "6h 45m",
                    "stops": 1
                },
                "booking_class": "Economy",
                "baggage": "1 carry-on included"
            }
        ]
        
        # Filter by max price if provided
        if max_price:
            mock_flights = [f for f in mock_flights if f["price"] <= max_price]
        
        # Adjust prices based on passenger count
        for flight in mock_flights:
            flight["total_price"] = flight["price"] * passengers
        
        # Sort by price
        mock_flights.sort(key=lambda x: x["total_price"])
        
        return {
            "flights": mock_flights,
            "search_params": {
                "origin": origin,
                "destination": destination,
                "departure_date": departure_date,
                "return_date": return_date,
                "passengers": passengers,
                "max_price": max_price
            },
            "success": True,
            "message": f"Found {len(mock_flights)} flights"
        }
        
    except Exception as e:
        activity.logger.error(f"Error searching flights: {e}")
        return {
            "flights": [],
            "search_params": {
                "origin": origin,
                "destination": destination,
                "departure_date": departure_date,
                "return_date": return_date,
                "passengers": passengers,
                "max_price": max_price
            },
            "success": False,
            "error": str(e)
        }


@activity.defn
async def search_one_way_flights(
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
        departure_date: Departure date in YYYY-MM-DD format
        passengers: Number of passengers
        max_price: Maximum price filter
    
    Returns:
        Dictionary containing flight search results
    """
    activity.logger.info(
        f"Searching one-way flights: {origin} -> {destination}, "
        f"departure: {departure_date}, passengers: {passengers}"
    )
    
    # Simulate API call
    await asyncio.sleep(1)
    
    try:
        mock_flights = [
            {
                "id": "ow_flight_001",
                "airline": "Southwest Airlines",
                "flight_number": "WN 3851",
                "price": 220,
                "currency": "USD",
                "departure_airport": origin,
                "arrival_airport": destination,
                "departure_time": f"{departure_date}T09:00:00",
                "arrival_time": f"{departure_date}T12:30:00",
                "duration": "3h 30m",
                "stops": 0,
                "booking_class": "Economy",
                "baggage": "2 bags free"
            },
            {
                "id": "ow_flight_002",
                "airline": "JetBlue Airways",
                "flight_number": "B6 4927",
                "price": 250,
                "currency": "USD",
                "departure_airport": origin,
                "arrival_airport": destination,
                "departure_time": f"{departure_date}T14:00:00",
                "arrival_time": f"{departure_date}T17:30:00",
                "duration": "3h 30m",
                "stops": 0,
                "booking_class": "Economy",
                "baggage": "1 carry-on included"
            }
        ]
        
        # Filter and adjust prices
        if max_price:
            mock_flights = [f for f in mock_flights if f["price"] <= max_price]
        
        for flight in mock_flights:
            flight["total_price"] = flight["price"] * passengers
        
        mock_flights.sort(key=lambda x: x["total_price"])
        
        return {
            "flights": mock_flights,
            "search_params": {
                "origin": origin,
                "destination": destination,
                "departure_date": departure_date,
                "passengers": passengers,
                "max_price": max_price
            },
            "success": True,
            "message": f"Found {len(mock_flights)} flights"
        }
        
    except Exception as e:
        activity.logger.error(f"Error searching one-way flights: {e}")
        return {
            "flights": [],
            "search_params": {
                "origin": origin,
                "destination": destination,
                "departure_date": departure_date,
                "passengers": passengers,
                "max_price": max_price
            },
            "success": False,
            "error": str(e)
        }