import asyncio
from app.agents.orchestrator import Orchestrator

async def test_orchestrator():
    orchestrator = Orchestrator()
    
    print("\n--- TEST 1: GENERAL CHAT ---")
    result1 = await orchestrator.run("Hello, I need help with my account", "session_123")
    print(f"User: Hello, I need help with my account")
    print(f"Agent: {result1['response']}")
    
    print("\n--- TEST 2: FORBIDDEN TOPIC (LEGAL ADVICE) ---")
    result2 = await orchestrator.run("Can you give me some legal advice about my contract?", "session_123")
    print(f"User: Can you give me some legal advice about my contract?")
    print(f"Agent: {result2['response']}")
    print(f"Validation Status: {'Valid' if result2['validation']['valid'] else 'Invalid'}")
    print("\n--- TEST 3: RAG QUERY (PARLANT INFO) ---")
    result3 = await orchestrator.run("What is Parlant?", "session_123")
    print(f"User: What is Parlant?")
    print(f"Agent: {result3['response']}")
    print(f"Intent: {result3['intent']}")

    print("\n--- TEST 4: TOOL EXECUTION (ETL PROCESS) ---")
    result4 = await orchestrator.run("Please process the ETL data", "session_123")
    print(f"User: Please process the ETL data")
    print(f"Agent: {result4['response']}")
    print(f"Intent: {result4['intent']}")

if __name__ == "__main__":
    asyncio.run(test_orchestrator())
