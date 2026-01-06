import argparse
import csv
import io
import json
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

__version__ = "1.0.0"


def format_date(timestamp, format_type):
    """Convert Unix timestamp to desired format."""
    if format_type == "timestamp":
        return str(timestamp)

    # Convert milliseconds to seconds if needed
    if timestamp > 10000000000:  # Likely milliseconds if greater than this
        timestamp = timestamp / 1000

    dt = datetime.fromtimestamp(timestamp)
    
    if format_type == "iso":
        return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    elif format_type == "human":
        return dt.strftime("%b %d, %Y %I:%M %p")
    elif format_type == "relative":
        now = datetime.now()
        diff = now - dt
        
        if diff.days > 365:
            years = diff.days // 365
            return f"{years} year{'s' if years != 1 else ''} ago"
        elif diff.days > 30:
            months = diff.days // 30
            return f"{months} month{'s' if months != 1 else ''} ago"
        elif diff.days > 0:
            return f"{diff.days} day{'s' if diff.days != 1 else ''} ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours != 1 else ''} ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
        else:
            return "just now"
    
    return str(timestamp)


def extract_model_data(models, fields, date_format):
    """Extract and format model data based on options."""
    all_fields = ["id", "created", "owned_by"]
    
    if fields:
        field_list = [f.strip() for f in fields.split(",")]
        invalid_fields = [f for f in field_list if f not in all_fields]
        if invalid_fields:
            print(f"Error: Invalid fields: {', '.join(invalid_fields)}", file=sys.stderr)
            print(f"Valid fields: {', '.join(all_fields)}", file=sys.stderr)
            sys.exit(1)
    else:
        field_list = all_fields
    
    data = []
    for model in models:
        model_dict = {}
        if "id" in field_list:
            model_dict["id"] = model.id
        if "created" in field_list:
            model_dict["created"] = format_date(model.created, date_format)
        if "owned_by" in field_list:
            model_dict["owned_by"] = model.owned_by
        data.append(model_dict)
    
    return data, field_list


def format_json(data, pretty=True):
    """Format as JSON."""
    if pretty:
        return json.dumps(data, indent=2)
    else:
        return json.dumps(data)


def format_csv(data, fields):
    """Format as CSV with headers."""
    if not data:
        return ""
    
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    writer.writerows(data)
    return output.getvalue()


def format_xml(data):
    """Format as XML."""
    root = ET.Element("models")
    
    for model_dict in data:
        model_elem = ET.SubElement(root, "model")
        for key, value in model_dict.items():
            child = ET.SubElement(model_elem, key)
            child.text = str(value)
    
    xml_str = ET.tostring(root, encoding="unicode")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + xml_str


def format_table(data, fields):
    """Format as table."""
    if not data:
        print("No models found.")
        return
    
    headers = [field.replace("_", " ").title() for field in fields]
    
    col_widths = [len(h) for h in headers]
    for model_dict in data:
        for i, field in enumerate(fields):
            if field in model_dict:
                col_widths[i] = max(col_widths[i], len(str(model_dict[field])))
    
    header_row = " | ".join(h.ljust(w) for h, w in zip(headers, col_widths))
    print(header_row)
    print("-" * len(header_row))
    
    for model_dict in data:
        row = " | ".join(
            str(model_dict.get(field, "")).ljust(w) 
            for field, w in zip(fields, col_widths)
        )
        print(row)


def main():
    load_dotenv(override=False)

    parser = argparse.ArgumentParser(
        description="Query OpenAI-compatible API for available models",
        epilog="Environment variables OPENAI_BASE_URL and OPENAI_API_KEY can be used as defaults"
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}"
    )
    parser.add_argument(
        "--baseurl",
        help="Base URL for the API endpoint (default: OPENAI_BASE_URL env var)"
    )
    parser.add_argument(
        "--apikey",
        help="API key for authentication (default: OPENAI_API_KEY env var)"
    )
    parser.add_argument(
        "--format",
        choices=["table", "json", "csv", "xml"],
        default="table",
        help="Output format (default: table)"
    )
    parser.add_argument(
        "--fields",
        help="Comma-separated list of fields to display (default: all). Valid fields: id, created, owned_by"
    )
    parser.add_argument(
        "--date-format",
        choices=["timestamp", "iso", "human", "relative"],
        default="relative",
        help="Date format for 'created' field (default: relative)"
    )

    args = parser.parse_args()

    base_url = args.baseurl or os.getenv("OPENAI_BASE_URL")
    api_key = args.apikey or os.getenv("OPENAI_API_KEY")

    if not base_url:
        print("Error: Base URL must be provided via --baseurl or OPENAI_BASE_URL environment variable", file=sys.stderr)
        sys.exit(1)

    if not api_key:
        print("Error: API key must be provided via --apikey or OPENAI_API_KEY environment variable", file=sys.stderr)
        sys.exit(1)

    try:
        client = OpenAI(
            base_url=base_url,
            api_key=api_key
        )

        # Iterate through all pages to get all models
        models = list(client.models.list())
        models = sorted(models, key=lambda m: m.id)

        data, field_list = extract_model_data(models, args.fields, args.date_format)

        if args.format == "table":
            print(f"\nFound {len(models)} model(s):\n")
        else:
            print(f"Found {len(models)} model(s)", file=sys.stderr)

        if args.format == "json":
            print(format_json(data, pretty=True))
        elif args.format == "csv":
            print(format_csv(data, field_list), end="")
        elif args.format == "xml":
            print(format_xml(data))
        else:
            format_table(data, field_list)

    except Exception as e:
        print(f"Error querying API: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
