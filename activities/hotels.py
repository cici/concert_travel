"""Hotel search activities with mock data for demo purposes."""

import asyncio
from datetime import datetime
from typing import List, Dict, Any, Optional
from temporalio import activity


@activity.defn
async def search_hotels_near_venue(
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
        venue_address: Venue address
        venue_city: Venue city
        venue_state: Venue state
        check_in_date: Check-in date (YYYY-MM-DD)
        check_out_date: Check-out date (YYYY-MM-DD)
        guests: Number of guests
        max_price_per_night: Maximum price per night
    
    Returns:
        Dictionary containing hotel search results
    """
    activity.logger.info(
        f"Searching hotels near {venue_address}, {venue_city}, {venue_state} "
        f"for {check_in_date} to {check_out_date}, guests: {guests}"
    )
    
    # Simulate API call delay
    await asyncio.sleep(1)
    
    try:
        # Mock hotel data - in reality this would call a hotel booking API
        mock_hotels = [
            {
                "id": "hotel_001",
                "name": "Grand Plaza Hotel",
                "rating": 4.5,
                "price_per_night": 180,
                "currency": "USD",
                "distance_from_venue": "0.3 miles",
                "address": f"123 Main St, {venue_city}, {venue_state}",
                "amenities": [
                    "Free WiFi",
                    "Fitness Center",
                    "Pool",
                    "Restaurant",
                    "Valet Parking"
                ],
                "images": [
                    "https://example.com/hotel1_lobby.jpg",
                    "https://example.com/hotel1_room.jpg"
                ],
                "reviews": {
                    "total_reviews": 1247,
                    "average_rating": 4.5,
                    "recent_review": "Great location near the venue, clean rooms"
                }
            },
            {
                "id": "hotel_002", 
                "name": "Budget Inn Downtown",
                "rating": 3.8,
                "price_per_night": 95,
                "currency": "USD",
                "distance_from_venue": "0.7 miles",
                "address": f"456 Second Ave, {venue_city}, {venue_state}",
                "amenities": [
                    "Free WiFi",
                    "Continental Breakfast",
                    "Parking Available"
                ],
                "images": [
                    "https://example.com/hotel2_exterior.jpg",
                    "https://example.com/hotel2_room.jpg"
                ],
                "reviews": {
                    "total_reviews": 892,
                    "average_rating": 3.8,
                    "recent_review": "Good value for money, basic but clean"
                }
            },
            {
                "id": "hotel_003",
                "name": "Luxury Suites & Spa",
                "rating": 4.8,
                "price_per_night": 320,
                "currency": "USD", 
                "distance_from_venue": "1.2 miles",
                "address": f"789 Park Avenue, {venue_city}, {venue_state}",
                "amenities": [
                    "Free WiFi",
                    "Spa Services",
                    "Fine Dining",
                    "Concierge",
                    "Room Service",
                    "Valet Parking",
                    "Pool & Hot Tub"
                ],
                "images": [
                    "https://example.com/hotel3_suite.jpg",
                    "https://example.com/hotel3_spa.jpg"
                ],
                "reviews": {
                    "total_reviews": 567,
                    "average_rating": 4.8,
                    "recent_review": "Absolutely luxurious, perfect for special occasions"
                }
            },
            {
                "id": "hotel_004",
                "name": "Boutique Hotel Central",
                "rating": 4.2,
                "price_per_night": 145,
                "currency": "USD",
                "distance_from_venue": "0.5 miles",
                "address": f"321 Central Blvd, {venue_city}, {venue_state}",
                "amenities": [
                    "Free WiFi",
                    "Rooftop Bar",
                    "Fitness Center",
                    "Pet Friendly",
                    "Business Center"
                ],
                "images": [
                    "https://example.com/hotel4_lobby.jpg",
                    "https://example.com/hotel4_rooftop.jpg"
                ],
                "reviews": {
                    "total_reviews": 734,
                    "average_rating": 4.2,
                    "recent_review": "Stylish hotel with great rooftop views"
                }
            },
            {
                "id": "hotel_005",
                "name": "Express Stay",
                "rating": 3.5,
                "price_per_night": 78,
                "currency": "USD",
                "distance_from_venue": "1.8 miles",
                "address": f"654 Highway Blvd, {venue_city}, {venue_state}",
                "amenities": [
                    "Free WiFi",
                    "Free Parking",
                    "Continental Breakfast",
                    "24/7 Front Desk"
                ],
                "images": [
                    "https://example.com/hotel5_exterior.jpg",
                    "https://example.com/hotel5_room.jpg"
                ],
                "reviews": {
                    "total_reviews": 445,
                    "average_rating": 3.5,
                    "recent_review": "Basic accommodations, good for budget travelers"
                }
            }
        ]
        
        # Filter by maximum price if specified
        if max_price_per_night:
            mock_hotels = [h for h in mock_hotels if h["price_per_night"] <= max_price_per_night]
        
        # Calculate total cost based on number of nights
        try:
            check_in = datetime.strptime(check_in_date, "%Y-%m-%d")
            check_out = datetime.strptime(check_out_date, "%Y-%m-%d")
            nights = (check_out - check_in).days
        except ValueError:
            nights = 1  # Default to 1 night if date parsing fails
        
        for hotel in mock_hotels:
            hotel["total_cost"] = hotel["price_per_night"] * nights
            hotel["nights"] = nights
            hotel["check_in_date"] = check_in_date
            hotel["check_out_date"] = check_out_date
            hotel["guests"] = guests
        
        # Sort by distance from venue (closer first), then by rating
        mock_hotels.sort(key=lambda x: (float(x["distance_from_venue"].split()[0]), -x["rating"]))
        
        return {
            "hotels": mock_hotels,
            "search_params": {
                "venue_location": f"{venue_address}, {venue_city}, {venue_state}",
                "check_in_date": check_in_date,
                "check_out_date": check_out_date,
                "guests": guests,
                "max_price_per_night": max_price_per_night,
                "nights": nights
            },
            "success": True,
            "message": f"Found {len(mock_hotels)} hotels near the venue"
        }
        
    except Exception as e:
        activity.logger.error(f"Error searching hotels: {e}")
        return {
            "hotels": [],
            "search_params": {
                "venue_location": f"{venue_address}, {venue_city}, {venue_state}",
                "check_in_date": check_in_date,
                "check_out_date": check_out_date,
                "guests": guests,
                "max_price_per_night": max_price_per_night
            },
            "success": False,
            "error": str(e)
        }