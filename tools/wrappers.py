"""Tool wrappers for integrating Temporal activities with OpenAI Agents."""

from temporalio.workflow import activity_as_tool
from temporalio.common import RetryPolicy
from datetime import timedelta

# Import activities
from activities.mcp_client import call_ticketmaster_mcp, call_google_flights_mcp
from activities.hotels import search_hotels_near_venue


# Create activity-as-tool wrappers with retry policies
search_concerts_tool = activity_as_tool(
    call_ticketmaster_mcp,
    task_queue="concert-travel",
    retry_policy=RetryPolicy(
        initial_interval=timedelta(seconds=1),
        maximum_interval=timedelta(seconds=30),
        maximum_attempts=3,
    ),
    start_to_close_timeout=timedelta(minutes=2),
)

search_flights_tool = activity_as_tool(
    call_google_flights_mcp,
    task_queue="concert-travel",
    retry_policy=RetryPolicy(
        initial_interval=timedelta(seconds=1),
        maximum_interval=timedelta(seconds=30),
        maximum_attempts=3,
    ),
    start_to_close_timeout=timedelta(minutes=3),
)

search_hotels_tool = activity_as_tool(
    search_hotels_near_venue,
    task_queue="concert-travel",
    retry_policy=RetryPolicy(
        initial_interval=timedelta(seconds=1),
        maximum_interval=timedelta(seconds=30),
        maximum_attempts=3,
    ),
    start_to_close_timeout=timedelta(minutes=2),
)


__all__ = [
    "search_concerts_tool",
    "search_flights_tool", 
    "search_hotels_tool",
]