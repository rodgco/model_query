# Model Query

Version 1.0.0

A command-line tool to query OpenAI-compatible APIs for available models with flexible output formatting options.

## Features

- Query any OpenAI-compatible API endpoint for available models
- Multiple output formats: table, JSON, CSV, XML
- Flexible field selection
- Multiple date format options (timestamp, ISO, human-readable, relative)
- Support for environment variables or command-line arguments

## Installation

1. Clone this repository
2. Install dependencies:
   ```bash
   pip install openai python-dotenv
   ```

## Usage

### Basic Usage

```bash
python main.py --baseurl https://api.openai.com/v1 --apikey your-api-key
```

### Using Environment Variables

Create a `.env` file in the project directory:

```
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_API_KEY=your-api-key
```

Then run:

```bash
python main.py
```

### Command-Line Options

- `--baseurl` - Base URL for the API endpoint (default: OPENAI_BASE_URL env var)
- `--apikey` - API key for authentication (default: OPENAI_API_KEY env var)
- `--format` - Output format: `table` (default), `json`, `csv`, `xml`
- `--fields` - Comma-separated list of fields to display (default: all)
  - Valid fields: `id`, `created`, `owned_by`
- `--date-format` - Format for the 'created' field:
  - `timestamp` - Unix timestamp
  - `iso` - ISO 8601 format
  - `human` - Human-readable format (e.g., "Jan 05, 2026 02:30 PM")
  - `relative` - Relative time (e.g., "2 days ago") - default
- `--version` - Show program version

### Examples

#### Table format with all fields (default)
```bash
python main.py
```

#### JSON format with relative dates
```bash
python main.py --format json
```

#### CSV format with selected fields
```bash
python main.py --format csv --fields id,owned_by
```

#### XML format with ISO dates
```bash
python main.py --format xml --date-format iso
```

#### Table with specific fields
```bash
python main.py --fields id,created --date-format human
```

## Output Examples

### Table Format
```
Found 3 model(s):

Id                  | Created      | Owned By
----------------------------------------------------
gpt-3.5-turbo      | 2 days ago   | openai
gpt-4              | 1 month ago  | openai
gpt-4-turbo        | 3 weeks ago  | openai
```

### JSON Format
```json
[
  {
    "id": "gpt-3.5-turbo",
    "created": "2 days ago",
    "owned_by": "openai"
  }
]
```

### CSV Format
```csv
id,created,owned_by
gpt-3.5-turbo,2 days ago,openai
```

### XML Format
```xml
<?xml version="1.0" encoding="UTF-8"?>
<models>
  <model>
    <id>gpt-3.5-turbo</id>
    <created>2 days ago</created>
    <owned_by>openai</owned_by>
  </model>
</models>
```

## Requirements

- Python 3.7+
- openai
- python-dotenv

## License

MIT
