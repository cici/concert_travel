"""Temporal worker for concert travel planning."""

import asyncio
import logging
from datetime import timedelta
from temporalio.client import Client
from temporalio.worker import Worker
from temporalio.common import RetryPolicy
from temporalio.contrib.openai_agents.temporal_openai_agents import (
    set_open_ai_agent_temporal_overrides,
    ModelActivityParameters
)
from temporalio.contrib.openai_agents._invoke_model_activity import ModelActivity

from workflows.simple_agents_workflow import SimpleAgentsWorkflow
from activities.ticketmaster import search_ticketmaster_events
from activities.flights import search_round_trip_flights, search_one_way_flights
from activities.hotels import search_hotels_near_venue
from activities.mcp_client import call_ticketmaster_mcp, call_google_flights_mcp
from activities.similar_artists import find_similar_artists
from config import settings

# Configure logging
logging.basicConfig(level=getattr(logging, settings.log_level))
logger = logging.getLogger(__name__)

# Reduce OpenAI logging noise
logging.getLogger("openai").setLevel(logging.ERROR)
logging.getLogger("openai.agents").setLevel(logging.CRITICAL)


async def main():
    """Main worker function."""
    # Connect to Temporal server
    client = await Client.connect(settings.temporal_server_url)
    
    # Configure OpenAI Agents SDK integration parameters
    model_params = ModelActivityParameters(
        start_to_close_timeout=timedelta(seconds=35),
        schedule_to_close_timeout=timedelta(seconds=300),
        retry_policy=RetryPolicy(
            initial_interval=timedelta(seconds=1),
            maximum_interval=timedelta(seconds=10),
            maximum_attempts=3,
        )
    )
    
    # Set Temporal overrides for OpenAI Agents
    with set_open_ai_agent_temporal_overrides(model_params=model_params):
        # Create worker
        model_activity = ModelActivity()
        worker = Worker(
            client,
            task_queue=settings.temporal_task_queue,
            workflows=[SimpleAgentsWorkflow],
            activities=[
                search_ticketmaster_events,
                search_round_trip_flights,
                search_one_way_flights,
                search_hotels_near_venue,
                call_ticketmaster_mcp,
                call_google_flights_mcp,
                find_similar_artists,
                model_activity.invoke_model_activity,
            ],
        )
    
        logger.info(f"Starting worker on task queue: {settings.temporal_task_queue}")
        
        # Run worker
        await worker.run()


if __name__ == "__main__":
    asyncio.run(main())