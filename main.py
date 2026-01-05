import argparse
import os
import sys
from dotenv import load_dotenv
from openai import OpenAI


def format_table(models):
    """Format models data as a table."""
    if not models:
        print("No models found.")
        return

    # Get headers
    headers = ["ID", "Created", "Owned By"]

    # Calculate column widths
    col_widths = [len(h) for h in headers]
    for model in models:
        col_widths[0] = max(col_widths[0], len(model.id))
        col_widths[1] = max(col_widths[1], len(str(model.created)))
        col_widths[2] = max(col_widths[2], len(model.owned_by))

    # Print header
    header_row = " | ".join(h.ljust(w) for h, w in zip(headers, col_widths))
    print(header_row)
    print("-" * len(header_row))

    # Print rows
    for model in models:
        row = " | ".join([
            model.id.ljust(col_widths[0]),
            str(model.created).ljust(col_widths[1]),
            model.owned_by.ljust(col_widths[2])
        ])
        print(row)


def main():
    # Load .env file if it exists (takes precedence over system environment variables)
    load_dotenv(override=True)

    parser = argparse.ArgumentParser(
        description="Query OpenAI-compatible API for available models",
        epilog="Environment variables OPENAI_BASE_URL and OPENAI_API_KEY can be used as defaults"
    )
    parser.add_argument(
        "--baseurl",
        help="Base URL for the API endpoint (default: OPENAI_BASE_URL env var)"
    )
    parser.add_argument(
        "--apikey",
        help="API key for authentication (default: OPENAI_API_KEY env var)"
    )

    args = parser.parse_args()

    # Get values from args or environment variables
    base_url = args.baseurl or os.getenv("OPENAI_BASE_URL")
    api_key = args.apikey or os.getenv("OPENAI_API_KEY")

    # Validate that we have required values
    if not base_url:
        print("Error: Base URL must be provided via --baseurl or OPENAI_BASE_URL environment variable", file=sys.stderr)
        sys.exit(1)

    if not api_key:
        print("Error: API key must be provided via --apikey or OPENAI_API_KEY environment variable", file=sys.stderr)
        sys.exit(1)

    try:
        # Initialize OpenAI client with custom base URL
        client = OpenAI(
            base_url=base_url,
            api_key=api_key
        )

        # Query for models
        models_response = client.models.list()
        models = sorted(models_response.data, key=lambda m: m.id)

        # Display results
        print(f"\nFound {len(models)} model(s):\n")
        format_table(models)

    except Exception as e:
        print(f"Error querying API: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
