"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """The state that flows through the LangGraph nodes."""
    conversation: list  # list of types.Content objects
    tools: list  # tool declarations from MCP
    reply: str  # the final answer text
    steps: list  # list of step dicts (ai_step and tool_step results)
    ai_calls: int  # how many times we've called the model
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list  # [{"name": str, "data": Any}, ...]
    asker_id: str  # passed through for tool calls
    session: ClientSession  # passed through for tool calls


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model with the current conversation and tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Append the model's Content to the conversation (unchanged, as Gemini requires)
    conversation = state["conversation"] + [result["content"]]
    
    # Record this AI call in steps
    ai_calls = state["ai_calls"] + 1
    steps = state["steps"] + [ai_step(ai_calls, result)]
    
    # Update token counters
    usage = result["usage_metadata"]
    input_tokens = state["input_tokens"] + usage["input_tokens"]
    output_tokens = state["output_tokens"] + usage["output_tokens"]
    total_tokens = state["total_tokens"] + usage["total_tokens"]
    
    # If the model returned text (not just tool calls), that's the reply
    reply = result["text"] if result["text"] else state["reply"]
    
    return {
        **state,
        "conversation": conversation,
        "steps": steps,
        "ai_calls": ai_calls,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "reply": reply,
    }


async def tool_step(state: AgentState) -> AgentState:
    """Execute the tools the model requested."""
    # Get the last message in the conversation (the model's response with tool calls)
    last_content = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_content.parts if part.function_call]
    
    # Execute each tool call
    calls_and_results = []
    steps = list(state["steps"])
    tool_results = list(state["tool_results"])
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        elapsed = time.time() - start
        
        # Record the result
        calls_and_results.append((call, result))
        tool_results.append({"name": call.name, "data": result})
        steps.append(make_tool_step(call.name, result, elapsed))
    
    # Build the tool reply message for Gemini
    tool_reply_content = tool_reply(calls_and_results)
    conversation = state["conversation"] + [tool_reply_content]
    
    return {
        **state,
        "conversation": conversation,
        "steps": steps,
        "tool_results": tool_results,
    }


def route_after_model(state: AgentState) -> str:
    """Decide where to go after the model step: continue to tools, or end?"""
    # Stop if we've reached the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return "end"
    
    # Check if the model requested any tools
    last_content = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_content.parts)
    
    if has_tool_calls:
        return "continue"
    else:
        return "end"


# Build the StateGraph
graph = StateGraph(AgentState)
graph.add_node("model_step", model_step)
graph.add_node("tool_step", tool_step)
graph.set_entry_point("model_step")
graph.add_conditional_edges("model_step", route_after_model, {"continue": "tool_step", "end": END})
graph.add_edge("tool_step", "model_step")
app = graph.compile()


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the available tools from the MCP server
    tools = await list_tools(session)
    
    # Build the initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "asker_id": asker_id,
        "session": session,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return only the keys handler.py needs
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
