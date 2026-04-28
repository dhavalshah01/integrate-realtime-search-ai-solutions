"""
Demo 2: Bing Grounding Agent with Domain Filtering
====================================================
This demo uses Azure AI Agent Service with the Bing Grounding tool
to create an agent that performs real-time web searches.

Includes:
  - Part 1: Basic Bing grounding via an agent
  - Part 2: Domain-filtered search using agent instructions

Key Point: This approach uses Agent Service with a Bing Connection.
"""

import os
from dotenv import load_dotenv
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    BingGroundingToolDefinition,
    MessageTextContent,
)
from azure.identity import DefaultAzureCredential

load_dotenv()


def get_project_client() -> AIProjectClient:
    """Create an AI Project client."""
    return AIProjectClient(
        credential=DefaultAzureCredential(),
        endpoint=os.environ["PROJECT_ENDPOINT"],
    )


def run_agent_query(client: AIProjectClient, agent_id: str, query: str) -> None:
    """Create a thread, send a message, and print the agent response."""
    thread = client.agents.create_thread()

    client.agents.create_message(
        thread_id=thread.id, role="user", content=query
    )

    run = client.agents.create_and_process_run(
        thread_id=thread.id, agent_id=agent_id
    )

    if run.status == "failed":
        print(f"  Run failed: {run.last_error}")
        client.agents.delete_thread(thread.id)
        return

    messages = client.agents.list_messages(thread_id=thread.id)
    last_msg = messages.get_last_message_by_role("assistant")

    if last_msg:
        for content in last_msg.content:
            if isinstance(content, MessageTextContent):
                print(f"Response:\n{content.text.value}\n")

                if content.text.annotations:
                    print("Citations:")
                    for ann in content.text.annotations:
                        if hasattr(ann, "url_citation") and ann.url_citation:
                            title = getattr(ann.url_citation, "title", "N/A")
                            print(f"  - {title}")
                            print(f"    {ann.url_citation.url}")

    client.agents.delete_thread(thread.id)


# ─── Part 1: Basic Bing Grounding Agent ─────────────────────────────────────


def basic_bing_grounding() -> None:
    """Create an agent with Bing Grounding and run sample queries."""
    client = get_project_client()
    model = os.environ.get("MODEL_DEPLOYMENT_NAME", "gpt-4.1")
    bing_connection_name = os.environ["BING_CONNECTION_NAME"]

    # Get the Bing connection from the Foundry project
    bing_connection = client.connections.get(
        connection_name=bing_connection_name
    )
    bing_tool = BingGroundingToolDefinition(connection_id=bing_connection.id)

    # Create an agent with Bing grounding
    agent = client.agents.create_agent(
        model=model,
        name="bing-search-agent",
        instructions=(
            "You are a helpful assistant that uses web search "
            "to find current information. Always cite your sources."
        ),
        tools=bing_tool.definitions,
    )

    print("\n>>> PART 1: Basic Bing Grounding Agent <<<\n")

    queries = [
        "What are the top AI news stories today?",
        "What is the current stock price of Microsoft?",
    ]

    for query in queries:
        print(f"\n{'='*60}")
        print(f"Query: {query}")
        print(f"{'='*60}\n")
        run_agent_query(client, agent.id, query)

    # Cleanup
    client.agents.delete_agent(agent.id)
    print("  Agent deleted.\n")


# ─── Part 2: Domain-Filtered Bing Grounding ─────────────────────────────────


def domain_filtered_bing_grounding() -> None:
    """Create an agent restricted to trusted domains via instructions."""
    client = get_project_client()
    model = os.environ.get("MODEL_DEPLOYMENT_NAME", "gpt-4.1")
    bing_connection_name = os.environ["BING_CONNECTION_NAME"]

    bing_connection = client.connections.get(
        connection_name=bing_connection_name
    )
    bing_tool = BingGroundingToolDefinition(connection_id=bing_connection.id)

    # Create an agent that restricts results to specific domains
    agent = client.agents.create_agent(
        model=model,
        name="domain-filtered-agent",
        instructions=(
            "You are a helpful assistant that searches the web for information.\n\n"
            "IMPORTANT: Only use and cite information from these trusted domains:\n"
            "- learn.microsoft.com\n"
            "- azure.microsoft.com\n"
            "- devblogs.microsoft.com\n\n"
            "If search results include other domains, ignore them. "
            "Always cite your sources with full URLs."
        ),
        tools=bing_tool.definitions,
    )

    print("\n>>> PART 2: Domain-Filtered Bing Grounding Agent <<<\n")

    queries = [
        "What are the latest features in Azure AI Foundry?",
        "How do I deploy a model using Azure AI Services?",
    ]

    for query in queries:
        print(f"\n{'='*60}")
        print(f"Query: {query}")
        print(f"Filtered domains: learn.microsoft.com, azure.microsoft.com, devblogs.microsoft.com")
        print(f"{'='*60}\n")
        run_agent_query(client, agent.id, query)

    # Cleanup
    client.agents.delete_agent(agent.id)
    print("  Agent deleted.\n")


def main():
    print("=" * 60)
    print("Demo 2: Bing Grounding Agent with Domain Filtering")
    print("(Uses Azure AI Agent Service)")
    print("=" * 60)

    basic_bing_grounding()
    domain_filtered_bing_grounding()

    print("\n" + "=" * 60)
    print("Demo complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
