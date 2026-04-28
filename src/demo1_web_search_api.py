"""
Demo 1: Web Search via Responses API (No Agent Service Required)
================================================================
This demo shows how to use the `web_search` tool directly with the
Azure OpenAI Responses API. This is the simplest way to add real-time
web search grounding to your AI solution.

Key Point: This approach does NOT require Azure AI Agent Service.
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


def web_search_demo(query: str) -> None:
    """Run a web search query and display the grounded response."""
    client = get_client()
    model = os.environ.get("MODEL_DEPLOYMENT_NAME", "gpt-4.1")

    print(f"\n{'='*60}")
    print(f"Query: {query}")
    print(f"{'='*60}\n")

    response = client.responses.create(
        model=model,
        tools=[{"type": "web_search"}],
        input=query,
    )

    # Display the response text
    print("Response:")
    print(response.output_text)

    # Display citations from the response
    print(f"\n{'-'*40}")
    print("Citations:")
    for item in response.output:
        if item.type == "message":
            for content in item.content:
                if hasattr(content, "annotations"):
                    for annotation in content.annotations:
                        if annotation.type == "url_citation":
                            print(f"  - {annotation.title}")
                            print(f"    {annotation.url}")


def main():
    print("=" * 60)
    print("Demo 1: Web Search via Responses API")
    print("(No Agent Service Required)")
    print("=" * 60)

    # Example queries that benefit from real-time search
    queries = [
        "What are the top technology news stories today?",
        "What is the current weather in Seattle?",
        "What are the latest developments in AI regulation?",
    ]

    for query in queries:
        web_search_demo(query)
        print()


if __name__ == "__main__":
    main()
