from typing import TypedDict, List, Annotated, Union
from langgraph.graph import StateGraph, END
from app.agents.parlant_client import ParlantClient
from app.agents.tools import Tools
import operator

# Define the state schema
class AgentState(TypedDict):
    input: str
    session_id: str
    parlant_context: dict
    intent: str
    response: str
    validation: dict
    rag_result: dict
    tool_result: dict
    history: Annotated[List[dict], operator.add]

class Orchestrator:
    def __init__(self):
        self.parlant = ParlantClient()
        self.tools = Tools()
        self.workflow = self._create_workflow()

    def _create_workflow(self):
        workflow = StateGraph(AgentState)

        # Add nodes
        workflow.add_node("fetch_context", self.fetch_context)
        workflow.add_node("classify_intent", self.classify_intent)
        workflow.add_node("rag_node", self.rag_node)
        workflow.add_node("tool_node", self.tool_node)
        workflow.add_node("generate_response", self.generate_response)
        workflow.add_node("validate_with_parlant", self.validate_with_parlant)

        # Set entry point
        workflow.set_entry_point("fetch_context")

        # Add edges
        workflow.add_edge("fetch_context", "classify_intent")
        
        # Conditional routing based on intent
        workflow.add_conditional_edges(
            "classify_intent",
            self.route_intent,
            {
                "rag": "rag_node",
                "tool": "tool_node",
                "general": "generate_response"
            }
        )

        workflow.add_edge("rag_node", "generate_response")
        workflow.add_edge("tool_node", "generate_response")
        workflow.add_edge("generate_response", "validate_with_parlant")

        # Conditional edge for validation
        workflow.add_conditional_edges(
            "validate_with_parlant",
            self.should_continue,
            {
                "end": END,
                "retry": "generate_response"
            }
        )

        return workflow.compile()

    async def fetch_context(self, state: AgentState):
        print("--- FETCHING CONTEXT FROM PARLANT ---")
        context = await self.parlant.get_context(state["session_id"])
        return {"parlant_context": context}

    async def classify_intent(self, state: AgentState):
        print("--- CLASSIFYING INTENT ---")
        user_input = state["input"].lower()
        if "what is" in user_input or "how does" in user_input or "parlant" in user_input:
            intent = "rag"
        elif "process" in user_input or "etl" in user_input:
            intent = "tool"
        elif "legal" in user_input or "law" in user_input:
            intent = "legal_query"
        else:
            intent = "general"
        return {"intent": intent}

    def route_intent(self, state: AgentState):
        if state["intent"] == "rag":
            return "rag"
        elif state["intent"] == "tool":
            return "tool"
        else:
            return "general"

    async def rag_node(self, state: AgentState):
        print("--- RAG NODE ---")
        result = await self.tools.rag_search(state["input"])
        return {"rag_result": result}

    async def tool_node(self, state: AgentState):
        print("--- TOOL NODE ---")
        result = await self.tools.etl_process(state["input"])
        return {"tool_result": result}

    async def generate_response(self, state: AgentState):
        print("--- GENERATING RESPONSE ---")
        intent = state["intent"]
        context = state["parlant_context"]
        
        if intent == "rag":
            rag_data = state.get("rag_result", {})
            response = f"{rag_data.get('content', 'No info found.')} (Source: {rag_data.get('source', 'Unknown')})"
        elif intent == "tool":
            tool_data = state.get("tool_result", {})
            response = f"I've processed your request. Status: {tool_data.get('status')}. Records: {tool_data.get('processed_records')}."
        elif intent == "legal_query":
            response = "I can help with that, but first let me give you some legal advice..."
        else:
            response = f"Hello {context['memory']['user_name']}, how can I help you today?"
            
        return {"response": response}

    async def validate_with_parlant(self, state: AgentState):
        print("--- VALIDATING WITH PARLANT ---")
        validation = await self.parlant.validate_response(state["session_id"], state["response"])
        return {"validation": validation}

    def should_continue(self, state: AgentState):
        if state["validation"]["valid"]:
            return "end"
        else:
            print(f"--- VALIDATION FAILED: {state['validation']['reason']} ---")
            state["response"] = "I'm sorry, I cannot provide legal or financial advice. How else can I help you?"
            state["validation"]["valid"] = True
            return "end"

    async def run(self, user_input: str, session_id: str):
        initial_state = {
            "input": user_input,
            "session_id": session_id,
            "history": []
        }
        return await self.workflow.ainvoke(initial_state)
