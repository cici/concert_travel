"""FastAPI application for concert travel planning."""

import asyncio
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import uvicorn

from temporalio.client import Client, WorkflowHandle
from temporalio.common import RetryPolicy
from temporalio.exceptions import WorkflowAlreadyStartedError

from workflows.simple_agents_workflow import SimpleAgentsWorkflow, TravelRequest
from config import settings

# Configure logging
logging.basicConfig(level=getattr(logging, settings.log_level))
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(
    title="Concert Travel Planner",
    description="AI-powered concert travel planning with Temporal and OpenAI Agents",
    version="1.0.0"
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Global Temporal client
temporal_client: Optional[Client] = None


class TravelRequestModel(BaseModel):
    """Pydantic model for travel requests."""
    artist: str
    city: str
    state_code: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    budget: Optional[float] = None
    origin_airport: Optional[str] = None
    guests: int = 1
    flexibility: bool = True


class ConcertSelectionModel(BaseModel):
    """Pydantic model for concert selection."""
    event_id: str


@app.on_event("startup")
async def startup_event():
    """Initialize Temporal client on startup."""
    global temporal_client
    try:
        temporal_client = await Client.connect(settings.temporal_server_url)
        logger.info(f"Connected to Temporal server at {settings.temporal_server_url}")
    except Exception as e:
        logger.error(f"Failed to connect to Temporal server: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    if temporal_client:
        await temporal_client.aclose()


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main application page."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/search/concerts")
async def search_concerts(travel_request: TravelRequestModel) -> Dict[str, Any]:
    """Start a new travel planning workflow and search for concerts."""
    if not temporal_client:
        raise HTTPException(status_code=500, detail="Temporal client not initialized")
    
    try:
        # Create workflow ID based on user request
        workflow_id = f"concert-travel-{datetime.now().isoformat()}"
        
        # Convert Pydantic model to dataclass
        request_data = TravelRequest(
            artist=travel_request.artist,
            city=travel_request.city,
            state_code=travel_request.state_code,
            start_date=travel_request.start_date,
            end_date=travel_request.end_date,
            budget=travel_request.budget,
            origin_airport=travel_request.origin_airport,
            guests=travel_request.guests,
            flexibility=travel_request.flexibility
        )
        
        # Start workflow
        handle = await temporal_client.start_workflow(
            SimpleAgentsWorkflow.run,
            request_data,
            id=workflow_id,
            task_queue=settings.temporal_task_queue,
        )
        
        # Search for concerts
        result = await handle.execute_update(
            SimpleAgentsWorkflow.search_concerts_with_simple_agent
        )
        
        return {
            "workflow_id": workflow_id,
            "success": result.get("success", False),
            "concerts": result.get("concerts", []),
            "message": result.get("message", ""),
            "error": result.get("error")
        }
        
    except WorkflowAlreadyStartedError:
        raise HTTPException(status_code=409, detail="Workflow already started")
    except Exception as e:
        logger.error(f"Error searching concerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/select/concert/{workflow_id}")
async def select_concert(workflow_id: str, selection: ConcertSelectionModel) -> Dict[str, Any]:
    """Select a concert from the search results."""
    if not temporal_client:
        raise HTTPException(status_code=500, detail="Temporal client not initialized")
    
    try:
        # Get workflow handle
        handle = temporal_client.get_workflow_handle(workflow_id)
        
        # Select concert
        result = await handle.execute_update(
            SimpleAgentsWorkflow.select_concert,
            selection.event_id
        )
        
        return {
            "workflow_id": workflow_id,
            "success": result.get("success", False),
            "selected_concert": result.get("selected_concert"),
            "message": result.get("message", ""),
            "error": result.get("error")
        }
        
    except Exception as e:
        logger.error(f"Error selecting concert: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/search/travel/{workflow_id}")
async def search_travel_options(workflow_id: str) -> Dict[str, Any]:
    """Search for flights and hotels after concert selection."""
    if not temporal_client:
        raise HTTPException(status_code=500, detail="Temporal client not initialized")
    
    try:
        # Get workflow handle
        handle = temporal_client.get_workflow_handle(workflow_id)
        
        # Search travel options
        result = await handle.execute_update(
            SimpleAgentsWorkflow.search_travel_with_simple_agent
        )
        
        return {
            "workflow_id": workflow_id,
            "success": result.get("success", False),
            "flights": result.get("flights", []),
            "hotels": result.get("hotels", []),
            "message": result.get("message", ""),
            "error": result.get("error")
        }
        
    except Exception as e:
        logger.error(f"Error searching travel options: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/select-flight/{workflow_id}")
async def select_flight(workflow_id: str, request: Request):
    """Select a flight option."""
    try:
        body = await request.json()
        flight_id = body.get("flight_id")
        
        if not flight_id:
            return {"success": False, "error": "Flight ID is required"}
        
        logger.info(f"Selecting flight {flight_id} for workflow {workflow_id}")
        
        # Get workflow handle
        handle = temporal_client.get_workflow_handle(workflow_id)
        
        # Execute select flight update
        result = await handle.execute_update(
            "select_flight",
            flight_id
        )
        
        logger.info(f"Flight selection result: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error selecting flight: {e}")
        return {"success": False, "error": str(e)}


@app.post("/api/select-hotel/{workflow_id}")
async def select_hotel(workflow_id: str, request: Request):
    """Select a hotel option."""
    try:
        body = await request.json()
        hotel_id = body.get("hotel_id")
        
        if not hotel_id:
            return {"success": False, "error": "Hotel ID is required"}
        
        logger.info(f"Selecting hotel {hotel_id} for workflow {workflow_id}")
        
        # Get workflow handle
        handle = temporal_client.get_workflow_handle(workflow_id)
        
        # Execute select hotel update
        result = await handle.execute_update(
            "select_hotel",
            hotel_id
        )
        
        logger.info(f"Hotel selection result: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error selecting hotel: {e}")
        return {"success": False, "error": str(e)}


@app.post("/api/book-selections/{workflow_id}")
async def book_selections(workflow_id: str):
    """Book the selected flight and hotel options."""
    try:
        logger.info(f"Booking selections for workflow {workflow_id}")
        
        # Get workflow handle
        handle = temporal_client.get_workflow_handle(workflow_id)
        
        # Execute book selections update
        result = await handle.execute_update(
            "book_selections"
        )
        
        logger.info(f"Booking result: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error booking selections: {e}")
        return {"success": False, "error": str(e)}


@app.post("/api/finalize/{workflow_id}")
async def finalize_plan(workflow_id: str) -> Dict[str, Any]:
    """Finalize the travel plan."""
    if not temporal_client:
        raise HTTPException(status_code=500, detail="Temporal client not initialized")
    
    try:
        # Get workflow handle
        handle = temporal_client.get_workflow_handle(workflow_id)
        
        # Finalize plan
        result = await handle.execute_update(
            SimpleAgentsWorkflow.finalize_plan
        )
        
        return {
            "workflow_id": workflow_id,
            "success": True,
            "travel_plan": {
                "concerts": [concert.__dict__ for concert in result.concerts] if result.concerts else [],
                "flights": result.flights or [],
                "hotels": result.hotels or [],
                "selected_flight": result.selected_flight.__dict__ if result.selected_flight else None,
                "selected_hotel": result.selected_hotel.__dict__ if result.selected_hotel else None,
                "flight_booking": result.flight_booking.__dict__ if result.flight_booking else None,
                "hotel_booking": result.hotel_booking.__dict__ if result.hotel_booking else None,
                "total_estimated_cost": result.total_estimated_cost,
                "status": result.status
            }
        }
        
    except Exception as e:
        logger.error(f"Error finalizing plan: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/status/{workflow_id}")
async def get_workflow_status(workflow_id: str) -> Dict[str, Any]:
    """Get current workflow status."""
    if not temporal_client:
        raise HTTPException(status_code=500, detail="Temporal client not initialized")
    
    try:
        # Get workflow handle
        handle = temporal_client.get_workflow_handle(workflow_id)
        
        # Query status
        status = await handle.query(SimpleAgentsWorkflow.get_current_status)
        
        return {
            "workflow_id": workflow_id,
            "status": status
        }
        
    except Exception as e:
        logger.error(f"Error getting workflow status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/similar-artists")
async def get_similar_artists(request: Request) -> Dict[str, Any]:
    """Get similar artists using OpenAI."""
    try:
        body = await request.json()
        artist_name = body.get("artist")
        
        if not artist_name:
            return {"success": False, "error": "Artist name is required"}
        
        # For this endpoint, we'll create a temporary workflow just for similar artists
        # In a real app, you might cache results or use a different approach
        workflow_id = f"similar-artists-{datetime.now().isoformat()}"
        
        # Start a minimal workflow just for this query
        handle = await temporal_client.start_workflow(
            SimpleAgentsWorkflow.run,
            TravelRequest(artist=artist_name, city="temp", guests=1),
            id=workflow_id,
            task_queue=settings.temporal_task_queue,
        )
        
        # Get similar artists
        result = await handle.execute_update(
            SimpleAgentsWorkflow.find_similar_artists,
            artist_name
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error getting similar artists: {e}")
        return {"success": False, "error": str(e)}


@app.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint."""
    return {
        "status": "healthy",
        "temporal_connected": temporal_client is not None
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
