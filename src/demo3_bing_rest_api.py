"""
Demo 3: Bing Grounding via REST API
====================================
This demo shows how to use the Bing Grounding service's REST API endpoints
to integrate real-time web search into your AI solution.

Key Point: This approach does NOT require Azure AI Agent Service.
You call the Bing Grounding API directly for search results, then ground
the model's response with those results.
"""

import os
import requests
from dotenv import load_dotenv
from openai import OpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

load_dotenv()


def get_openai_client() -> OpenAI:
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


def search_bing(
    query: str,
    count: int = 5,
    freshness: str = None,
    market: str = "en-US",
) -> dict:
    """Call the Bing Grounding REST API directly."""
    bing_api_key = os.environ["BING_API_KEY"]
    search_url = "https://api.bing.microsoft.com/v7.0/search"

    headers = {"Ocp-Apim-Subscription-Key": bing_api_key}
    params = {
        "q": query,
        "count": count,
        "mkt": market,
        "textDecorations": True,
        "textFormat": "Raw",
    }
    if freshness:
        params["freshness"] = freshness

    response = requests.get(search_url, headers=headers, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def format_search_results(results: dict) -> str:
    """Format Bing search results as context for the model."""
    formatted = []
    web_pages = results.get("webPages", {}).get("value", [])
    for i, page in enumerate(web_pages, 1):
        formatted.append(
            f"[{i}] {page['name']}\n"
            f"    URL: {page['url']}\n"
            f"    {page['snippet']}"
        )
    return "\n\n".join(formatted)


def bing_grounding_demo(query: str, freshness: str = None) -> None:
    """Search Bing directly, then ground the model response with results."""
    client = get_openai_client()
    model = os.environ.get("MODEL_DEPLOYMENT_NAME", "gpt-4.1")

    print(f"\n{'='*60}")
    print(f"Query: {query}")
    if freshness:
        print(f"Freshness: {freshness}")
    print(f"{'='*60}\n")

    # Step 1: Call Bing Grounding API directly
    print("Step 1: Searching Bing...")
    search_results = search_bing(query, count=5, freshness=freshness)
    context = format_search_results(search_results)
    result_count = len(search_results.get("webPages", {}).get("value", []))
    print(f"  Found {result_count} results\n")

    # Step 2: Ground the model with search results
    print("Step 2: Grounding model response...")
    response = client.responses.create(
        model=model,
        instructions=(
            "You are a helpful assistant. Use ONLY the provided search results "
            "to answer the question. Cite sources using [n] notation matching "
            "the result numbers. If the search results don't contain enough "
            "information, say so."
        ),
        input=f"Search Results:\n{context}\n\nQuestion: {query}",
    )

    print("\nResponse:")
    print(response.output_text)

    # Step 3: Display source URLs
    web_pages = search_results.get("webPages", {}).get("value", [])
    if web_pages:
        print(f"\n{'-'*40}")
        print("Sources:")
        for i, page in enumerate(web_pages, 1):
            print(f"  [{i}] {page['name']}")
            print(f"      {page['url']}")


def main():
    print("=" * 60)
    print("Demo 3: Bing Grounding via REST API")
    print("(No Agent Service Required)")
    print("=" * 60)

    # Example queries with optional freshness filter
    queries = [
        ("What are the top AI news stories today?", "Day"),
        ("What is the latest stock market performance?", "Day"),
        ("What are the current trends in renewable energy?", None),
    ]

    for query, freshness in queries:
        bing_grounding_demo(query, freshness)
        print()


if __name__ == "__main__":
    main()
