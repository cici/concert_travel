"""Sandboxed imports for OpenAI Agents SDK."""

import temporalio.workflow as workflow

# Import OpenAI Agents SDK components through Temporal's sandbox
# Need to pass through all dependencies for the agents package
with workflow.unsafe.imports_passed_through():
    import agents
    import openai
    import httpx
    import urllib
    import urllib.request
    import urllib.parse
    import ssl
    import certifi
    import json
    import typing
    import pydantic
    import asyncio
    import functools
    import inspect
    import logging
    import sys
    import os
    
    from agents import (
        Agent,
        Runner,
        function_tool,
        MessageOutputItem,
        HandoffOutputItem,
        ToolCallItem,
        ToolCallOutputItem,
    )
    from pydantic import BaseModel
    from typing import List, Dict, Any, Optional

__all__ = [
    "Agent",
    "Runner", 
    "function_tool",
    "MessageOutputItem",
    "HandoffOutputItem",
    "ToolCallItem",
    "ToolCallOutputItem",
    "BaseModel",
    "List",
    "Dict", 
    "Any",
    "Optional",
    "json",
]