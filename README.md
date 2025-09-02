# Concert Travel Planner

An AI-powered concert travel planning application that demonstrates the integration between OpenAI Agents SDK and Temporal workflow orchestration. This POC helps users find concerts and coordinate associated travel arrangements through multiple specialized AI agents.

## 🎵 Features

- **Concert Discovery**: Search for concerts using the Ticketmaster API via MCP server
- **Smart Travel Planning**: Find flights and hotels with AI-powered recommendations
- **Temporal Orchestration**: Reliable workflow execution with error handling and retries
- **Interactive Web Interface**: Modern, responsive UI for seamless user experience
- **Multi-Agent Coordination**: Specialized agents for concerts, flights, and hotels

## 🏗️ Architecture

The application uses a multi-agent architecture orchestrated by Temporal:

- **Concert Agent**: Discovers concerts using Ticketmaster MCP server
- **Flight Agent**: Searches for flights (mock data for demo)
- **Hotel Agent**: Finds accommodations near venues (mock data)
- **Temporal Workflow**: Coordinates agents and manages state
- **FastAPI Backend**: RESTful API and web interface
- **OpenAI Agents SDK**: Powers the AI agents with natural language processing

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) package manager
- Temporal server running locally
- OpenAI API key
- Ticketmaster MCP server (installed via Smithery)

### Installation

1. **Clone and setup the project:**
   ```bash
   cd concert_travel
   uv sync
   ```

2. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

3. **Required environment variables:**
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   TICKETMASTER_API_KEY=xfGwl6jR3euZdZXSWwYBrwMqJgVYZLES
   TEMPORAL_SERVER_URL=localhost:7233
   TEMPORAL_NAMESPACE=default
   TEMPORAL_TASK_QUEUE=concert-travel
   DEBUG=true
   LOG_LEVEL=INFO
   ```

### Running the Application

1. **Start Temporal Server** (if not already running):
   ```bash
   temporal server start-dev
   ```

2. **Start the Temporal Worker** (in one terminal):
   ```bash
   uv run python worker.py
   ```

3. **Start the FastAPI Application** (in another terminal):
   ```bash
   uv run python main.py
   ```

4. **Open your browser** and navigate to:
   ```
   http://localhost:8000
   ```

## 📖 Usage

### Basic Flow

1. **Enter Travel Details**: 
   - Artist/band name
   - Preferred city and state
   - Date range (optional)
   - Budget and number of guests
   - Origin airport code

2. **Select Concert**: 
   - Browse available concerts
   - View venue details and pricing
   - Click to select your preferred show

3. **Review Travel Options**:
   - Compare flight options with pricing and timing
   - Browse hotel recommendations near the venue
   - See estimated total costs

4. **Finalize Plan**:
   - Review complete travel itinerary
   - View total estimated costs
   - Plan is ready for booking (demo only)

### API Endpoints

- `POST /api/search/concerts` - Start workflow and search concerts
- `POST /api/select/concert/{workflow_id}` - Select a specific concert
- `POST /api/search/travel/{workflow_id}` - Search flights and hotels
- `POST /api/finalize/{workflow_id}` - Finalize travel plan
- `GET /api/status/{workflow_id}` - Check workflow status
- `GET /health` - Health check endpoint

## 🔧 Development

### Project Structure

```
concert_travel/
├── README.md                    # This file
├── PLAN.md                     # Implementation plan
├── pyproject.toml              # Python dependencies
├── config.py                   # Configuration settings
├── main.py                     # FastAPI application
├── worker.py                   # Temporal worker
├── workflows/
│   ├── concert_travel.py       # Main Temporal workflow
│   └── imports.py              # Sandboxed OpenAI imports
├── activities/
│   ├── ticketmaster.py         # Ticketmaster API integration
│   ├── flights.py              # Flight search (mock)
│   ├── hotels.py               # Hotel search (mock)
│   └── mcp_client.py           # MCP server client
├── agents_local/
│   ├── concert.py              # Concert discovery agent
│   ├── flight.py               # Flight search agent
│   └── hotel.py                # Hotel search agent
├── tools/
│   └── wrappers.py             # Activity-as-tool wrappers
├── static/
│   ├── style.css               # Frontend styles
│   └── app.js                  # Frontend JavaScript
└── templates/
    └── index.html              # Main HTML template
```

### Key Technical Patterns

#### OpenAI Agents SDK Integration
```python
# Sandboxed imports in workflows
with workflow.unsafe.imports_passed_through():
    from agents import Agent, Runner, function_tool
```

#### Workflow Update Pattern
```python
@workflow.update
async def search_concerts(self) -> Dict[str, Any]:
    # Handle user interactions durably
```

#### Activity-as-Tool Pattern
```python
search_concerts_tool = activity_as_tool(
    call_ticketmaster_mcp,
    task_queue="concert-travel",
    retry_policy=RetryPolicy(maximum_attempts=3)
)
```

## 🛠️ MCP Server Integration

This application integrates with Model Context Protocol (MCP) servers:

### Ticketmaster MCP Server

Installed via Smithery.ai:
```bash
npx -y @smithery/cli install mcp-server-ticketmaster --client claude
```

Provides access to:
- Event search by artist, city, date
- Venue information
- Pricing data

## 🔍 Troubleshooting

### Common Issues

1. **Import Error with OpenAI Agents SDK**
   ```
   ImportError: cannot import name 'Agent' from 'agents'
   ```
   **Solution**: The local `agents` directory was renamed to `agents_local` to avoid conflicts with the OpenAI Agents SDK package.

2. **Temporal Connection Failed**
   ```bash
   # Make sure Temporal server is running
   temporal server start-dev
   ```

3. **OpenAI API Errors**
   ```bash
   # Check your API key in .env file
   export OPENAI_API_KEY=your_key_here
   ```

4. **Port Already in Use**
   ```bash
   # Change port in main.py or kill existing process
   lsof -ti:8000 | xargs kill -9
   ```

### Debug Mode

Enable debug logging:
```bash
export DEBUG=true
export LOG_LEVEL=DEBUG
```

## 📋 Demo Script

Perfect for presentations! Here's a 5-minute demo flow:

1. **Introduction** (30s): "This demonstrates OpenAI Agents + Temporal integration"
2. **Search Concert** (1m): Enter "Taylor Swift" in "Los Angeles" 
3. **Show Results** (1m): Highlight concert options and venue details
4. **Select Concert** (30s): Pick a show, watch parallel travel search
5. **Travel Options** (1m): Show flights and hotels with pricing
6. **Reliability Demo** (1m): Kill worker, show recovery
7. **Final Plan** (30s): Complete travel itinerary with costs

### Key Talking Points

- **Minimal Code**: "Three AI agents built with minimal code"
- **Orchestration**: "Temporal handles coordination, retries, state"
- **Parallel Execution**: "Flight and hotel searches happen simultaneously"
- **Reliability**: "Watch workflow continue after worker restart"
- **Activity Pattern**: "External APIs wrapped with automatic retries"

## 🚨 Limitations

This is a **Proof of Concept** with the following constraints:

- **No Real Booking**: Demo only, no actual reservations
- **Mock Data**: Flights and hotels use simulated data
- **No Authentication**: No user accounts or security
- **No Payment**: No actual transaction processing
- **Basic Error Handling**: Production would need more robust error management

## 🤝 Contributing

This is a demo application. For production use, consider:

- Real flight/hotel API integrations
- User authentication and authorization
- Payment processing integration
- Enhanced error handling and monitoring
- Comprehensive test coverage
- Security hardening

## 📄 License

This project is for demonstration purposes only.

---

**Built with ❤️ for the Temporal + OpenAI Agents SDK integration demo**