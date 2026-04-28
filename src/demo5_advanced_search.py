"""
Demo 5: Advanced Search — Domain Filtering, Streaming & Citations
=================================================================
This demo combines domain-filtered search, real-time streaming, and
geo-located search with proper citation handling.

Key Point: No Agent Service required — uses Responses API directly.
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


# ─── Part 1: Domain-Filtered Search ─────────────────────────────────────────


def domain_filtered_search(query: str, allowed_domains: list[str]) -> None:
    """Run a web search restricted to specific domains."""
    client = get_client()
    model = os.environ.get("MODEL_DEPLOYMENT_NAME", "gpt-4.1")

    print(f"\n{'='*60}")
    print(f"Query: {query}")
    print(f"Allowed domains: {', '.join(allowed_domains)}")
    print(f"{'='*60}\n")

    response = client.responses.create(
        model=model,
        tools=[
            {
                "type": "web_search",
                "filters": {
                    "allowed_domains": allowed_domains,
                },
            }
        ],
        tool_choice="auto",
        include=["web_search_call.action.sources"],
        input=query,
    )

    # Display the response
    print("Response:")
    print(response.output_text)

    # Display search actions and citations
    print(f"\n{'-'*40}")
    print("Search Details:")
    for item in response.output:
        if item.type == "web_search_call":
            search_query = getattr(item.action, "query", "N/A")
            print(f"  Search query: {search_query}")
        elif item.type == "message":
            for content in item.content:
                if hasattr(content, "annotations"):
                    for annotation in content.annotations:
                        if annotation.type == "url_citation":
                            print(f"  Citation: {annotation.url}")


# ─── Part 2: Streaming Search with Geo-Location ─────────────────────────────


def streaming_search(query: str, country: str = "US") -> None:
    """Stream a web search response with geo-location and display citations."""
    client = get_client()
    model = os.environ.get("MODEL_DEPLOYMENT_NAME", "gpt-4.1")

    print(f"\n{'='*60}")
    print(f"Query: {query}")
    print(f"Country: {country}")
    print(f"{'='*60}\n")

    stream = client.responses.create(
        model=model,
        stream=True,
        tools=[
            {
                "type": "web_search",
                "user_location": {
                    "type": "approximate",
                    "country": country,
                },
            }
        ],
        input=query,
    )

    print("Streaming response:")
    print("-" * 40)

    citations = []
    search_queries = []

    for event in stream:
        if event.type == "response.output_text.delta":
            print(event.delta, end="", flush=True)

        elif event.type == "response.output_item.done":
            if event.item.type == "web_search_call":
                if hasattr(event.item.action, "query"):
                    search_queries.append(event.item.action.query)
            elif event.item.type == "message":
                for content in event.item.content:
                    if hasattr(content, "annotations"):
                        for annotation in content.annotations:
                            if annotation.type == "url_citation":
                                citations.append({
                                    "title": getattr(annotation, "title", ""),
                                    "url": annotation.url,
                                })

        elif event.type == "response.completed":
            print("\n")

    if search_queries:
        print(f"\n{'─'*40}")
        print("Bing Search Queries Used:")
        for q in search_queries:
            print(f"  🔍 {q}")

    if citations:
        print(f"\n{'─'*40}")
        print("Sources Cited:")
        for i, cite in enumerate(citations, 1):
            title = cite["title"] or "Untitled"
            print(f"  [{i}] {title}")
            print(f"      {cite['url']}")


def main():
    print("=" * 60)
    print("Demo 5: Advanced Search Features")
    print("(Domain Filtering, Streaming & Citations)")
    print("=" * 60)

    # ── Part 1: Domain-Filtered Search ──

    print("\n\n>>> PART 1: Domain-Filtered Search <<<\n")

    # Scenario: Search only Microsoft documentation
    domain_filtered_search(
        query="What are the latest features in Azure AI Foundry?",
        allowed_domains=[
            "learn.microsoft.com",
            "azure.microsoft.com",
            "devblogs.microsoft.com",
        ],
    )

    print()

    # Scenario: Search only trusted news sources
    domain_filtered_search(
        query="What are the latest developments in AI regulation?",
        allowed_domains=[
            "reuters.com",
            "bbc.com",
            "apnews.com",
            "techcrunch.com",
        ],
    )

    # ── Part 2: Streaming with Geo-Location ──

    print("\n\n>>> PART 2: Streaming Search with Geo-Location <<<\n")

    # US-located search
    streaming_search(
        query="What are the top tech stories today?",
        country="US",
    )

    print()

    # UK-located search (compare perspective)
    streaming_search(
        query="What are the top tech stories today?",
        country="GB",
    )


if __name__ == "__main__":
    main()
