"""
Demo 4: Bing Grounding via MCP (Model Context Protocol)
========================================================
This demo shows how to use the Bing Grounding service as a remote MCP server,
allowing seamless integration with AI models via the standardized MCP protocol.

Key Point: This approach does NOT require Azure AI Agent Service.
MCP provides a standardized way to connect AI models with external tools
and data sources — including real-time web search.
"""

import os
from dotenv import load_dotenv
from openai import OpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

load_dotenv()


def get_client() -> OpenAI:
    """Create an OpenAI client using API key or Entra ID."""
    endpoint = os.environ["AZURE_OPENAI_ENDPOINT"]
    api_key = os.environ.get("AZURE_OPENAI_API_KEY", "").strip()

    if api_key:
        return OpenAI(
            api_key=api_key,
            base_url=f"{endpoint.rstrip('/')}/openai/v1/",
        )
    else:
        token_provider = get_bearer_token_provider(
            DefaultAzureCredential(), "https://ai.azure.com/.default"
        )
        return OpenAI(
            api_key=token_provider,
            base_url=f"{endpoint.rstrip('/')}/openai/v1/",
        )


def mcp_bing_search(query: str) -> None:
    """Use Bing Grounding as a remote MCP tool via the Responses API."""
    client = get_client()
    model = os.environ.get("MODEL_DEPLOYMENT_NAME", "gpt-4.1")
    bing_mcp_endpoint = os.environ["BING_MCP_ENDPOINT"]
    bing_api_key = os.environ["BING_API_KEY"]

    print(f"\n{'='*60}")
    print(f"Query: {query}")
    print(f"MCP Server: {bing_mcp_endpoint}")
    print(f"{'='*60}\n")

    # Use the Bing Grounding MCP server as a remote tool
    response = client.responses.create(
        model=model,
        tools=[
            {
                "type": "mcp",
                "server_label": "bing-grounding",
                "server_url": bing_mcp_endpoint,
                "headers": {
                    "api-key": bing_api_key,
                },
                "require_approval": "never",
            }
        ],
        input=query,
    )

    # Display the response
    print("Response:")
    print(response.output_text)

    # Display MCP tool calls and citations
    print(f"\n{'-'*40}")
    print("Tool Calls & Citations:")
    for item in response.output:
        if item.type == "mcp_call":
            print(f"  MCP Tool: {item.name}")
        elif item.type == "message":
            for content in item.content:
                if hasattr(content, "annotations"):
                    for annotation in content.annotations:
                        if annotation.type == "url_citation":
                            title = getattr(annotation, "title", "N/A")
                            print(f"  Citation: {title}")
                            print(f"    {annotation.url}")


def main():
    print("=" * 60)
    print("Demo 4: Bing Grounding via MCP")
    print("(Model Context Protocol — No Agent Service Required)")
    print("=" * 60)

    queries = [
        "What are the top technology news stories today?",
        "What are the latest developments in AI regulation?",
    ]

    for query in queries:
        mcp_bing_search(query)
        print()


if __name__ == "__main__":
    main()
