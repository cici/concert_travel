# Concert Travel Planning Application - Implementation Plan

## Overview
This document outlines the implementation plan for a concert travel planning application that demonstrates the integration between OpenAI Agents SDK and Temporal workflow orchestration. The application helps users find concerts and coordinate associated travel arrangements through multiple specialized AI agents.

## Architecture

### Core Technologies
- **Language**: Python 3.9+
- **Web Framework**: FastAPI
- **Workflow Engine**: Temporal
- **AI Framework**: OpenAI Agents SDK (Python version)
- **APIs**: 
  - Ticketmaster API (for concert search)
  - Flight API (Google Flights or similar)
  - Hotel API (mocked for demo)

### System Architecture
```
┌─────────────────┐
│   Web UI        │
│   (FastAPI)     │
└────────┬────────┘
         │ Workflow.Update()
         ▼
┌─────────────────┐
│ Temporal        │
│ Workflow        │
│ ┌─────────────┐ │
│ │ Sandboxed   │ │
│ │ Agents SDK  │ │
│ └─────────────┘ │
└────────┬────────┘
         │
    ┌────┴────┬─────────┐
    │         │         │
┌───▼──┐ ┌───▼──┐ ┌───▼──┐
│Concert│ │Flight│ │Hotel │
│Agent  │ │Agent │ │Agent │
└───┬───┘ └───┬──┘ └───┬──┘
    │         │         │
    ▼         ▼         ▼
[Activities as Tools]
    │         │         │
┌───▼─────────▼─────────▼───┐
│   External APIs           │
└───────────────────────────┘
```

## Project Structure
```
concert_travel/
├── README.md
├── requirements.txt
├── main.py                  # FastAPI application entry point
├── config.py               # Configuration and API keys
├── workflows/
│   ├── __init__.py
│   ├── concert_travel.py   # Main workflow orchestrator
│   └── imports.py          # Sandboxed OpenAI imports
├── activities/
│   ├── __init__.py
│   ├── concert.py          # Ticketmaster API activities
│   ├── flight.py           # Flight search activities
│   └── hotel.py            # Hotel search activities (mocked)
├── agents/
│   ├── __init__.py
│   ├── concert.py          # Concert discovery agent
│   ├── flight.py           # Flight search agent
│   └── hotel.py            # Hotel search agent
├── tools/
│   ├── __init__.py
│   └── wrappers.py         # Activity-as-tool wrappers
├── static/                 # Frontend assets
│   ├── index.html
│   ├── style.css
│   └── app.js
└── templates/              # HTML templates
    └── index.html
```

## Implementation Phases

### Phase 1: Foundation (Core Setup)
**Priority**: P0 - Must Have

1. **Project Structure Setup**
   - Create directory structure
   - Set up requirements.txt with dependencies
   - Configure environment variables and API keys

2. **Temporal Workflow Foundation**
   - Implement basic workflow with proper OpenAI SDK imports using sandboxing
   - Set up Workflow.Update() handlers for user interactions
   - Implement Continue As New pattern for long conversations

3. **Activity Framework**
   - Create base activities for external API calls
   - Implement activity-as-tool wrappers
   - Set up retry policies and timeout handling

### Phase 2: Agent Implementation (Core Logic)
**Priority**: P0 - Must Have

1. **Concert Discovery Agent**
   - Integration with Ticketmaster API through activities
   - Search by artist, city, date range
   - Handle flexible search parameters
   - Return multiple concert options with details

2. **Flight Search Agent**
   - Integration with flight API (Google Flights or alternative)
   - Round-trip flight search from user origin
   - Priority: non-stop flights, fallback to connecting
   - Budget constraint handling

3. **Hotel Search Agent**
   - Mock data implementation using @function_tool
   - Search hotels near venue
   - Prioritize by proximity and ratings
   - Return 3-5 options

### Phase 3: User Interface (Interaction Layer)
**Priority**: P0 - Must Have

1. **FastAPI Web Application**
   - RESTful endpoints for workflow interaction
   - WebSocket support for real-time updates
   - Static file serving for frontend

2. **Frontend Interface**
   - Input form for artist, city, date range, budget
   - Real-time display of agent responses
   - Selection interfaces for concerts, flights, hotels
   - Error state displays

### Phase 4: Orchestration & Error Handling
**Priority**: P0 - Must Have

1. **Workflow Coordination**
   - Sequential concert search
   - Parallel flight/hotel search after concert selection
   - Proper handling of agent response types (MessageOutputItem, ToolCallItem, etc.)

2. **Error Resilience**
   - Activity retry policies
   - Graceful API failure handling
   - Worker crash recovery demonstration
   - Continue As New implementation

### Phase 5: Polish & Documentation
**Priority**: P1 - Should Have

1. **Error Simulation Features**
   - Toggle for API failure simulation
   - Worker crash recovery demo
   - Visible retry behavior

2. **Documentation**
   - README with setup instructions
   - API documentation
   - Demo script and talking points

## Key Technical Requirements

### OpenAI Agents SDK Integration
```python
# All Agents SDK imports must be sandboxed
with workflow.unsafe.imports_passed_through():
    from agents import (
        Agent,
        Runner,
        function_tool,
        MessageOutputItem,
        HandoffOutputItem,
        ToolCallItem,
        ToolCallOutputItem
    )
    from pydantic import BaseModel
```

### Workflow Entry Point Pattern
```python
@workflow.run
async def run(self, input_items: ...):
    await workflow.wait_condition(
        lambda: self.end_workflow or 
        (workflow.info().is_continue_as_new_suggested() 
         and workflow.all_handlers_finished())
    )
    if self.end_workflow:
        return
    workflow.continue_as_new(self.input_items)
```

### Activity as Tool Pattern
```python
search_concerts_tool = activity_as_tool(
    search_concerts_activity,
    task_queue="concert-search-queue",
    retry_policy=RetryPolicy(maximum_attempts=3)
)
```

## Data Flow
1. User inputs artist, city, date range, budget via UI
2. UI sends request to workflow via Workflow.Update()
3. Workflow executes Concert Agent using Runner.run()
4. Agent searches for events via activity-as-tool
5. User selects concert via another Workflow.Update()
6. Flight and Hotel agents search in parallel
7. Results presented to user
8. Workflow continues until end signal or Continue As New

## API Requirements
- **Ticketmaster API**: Live integration for concert discovery
- **Flight API**: Live integration (Google Flights recommended)
- **Hotel API**: Mocked data sufficient for demo

## Success Criteria
- All three agents functional
- Complete user journey in 2-5 minutes
- Graceful error handling and recovery
- Minimal code demonstrating SDK efficiency
- Setup time under 10 minutes
- Technical compliance with Agents SDK patterns

## Constraints & Limitations
- POC only - not production ready
- No authentication/authorization
- No actual booking capabilities
- No payment processing
- Python only (TypeScript support not yet available)
- No streaming support
- Manual conversation history management
- Potential serialization issues with multiple workers

## Demo Talking Points
1. Minimal code using OpenAI Agents SDK
2. Temporal orchestration handling coordination
3. Activity pattern for external APIs with automatic retries
4. Parallel execution demonstration
5. Reliability through worker crash recovery
6. Error handling with exponential backoff
7. Durable user interactions via Workflow.Update()

## Open Questions
1. Preferred flight API provider?
2. Specific Ticketmaster API rate limits?
3. Need for immediate serialization workaround implementation?
4. MCP Server support timeline?

## Next Steps
1. Confirm API access and keys
2. Begin Phase 1 implementation
3. Set up development environment
4. Create basic project structure