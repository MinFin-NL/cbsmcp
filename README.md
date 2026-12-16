# cbsmcp
Python implementation of an MCP (Model Context Protocol) server that gives LLM-based applications structured access to the Statistics Netherlands/Centraal Bureau voor de Statistiek (CBS) Open Data API.

It supports searching the CBS table catalog, inspecting table dimensions and measures, and querying data with OData filters.

## Features
MCP tools
* Search CBS tables by keyword
* Inspect table dimensions and available measures
* Search dimension values by title
* Retrieve CBS data using OData filters

Server features
* Bearer-token authentication

## Getting started

### Requirements

- Python 3.12 (or Docker)
- Network access to `https://opendata.cbs.nl`

### Configuration

The server is configured with environment variables:

| Variable            | Required | Default | Description                                                                 |
| ------------------- | -------- | ------- | --------------------------------------------------------------------------- |
| `MCP_SHARED_SECRET` | yes      | –       | Shared secret that clients send as a Bearer token. If it is not set, every request is rejected with `401`. |
| `PORT`              | no       | `8080`  | Port the HTTP server listens on.                                            |

Generate a strong secret, for example with `openssl rand -hex 32`.

### Run locally

```bash
git clone https://github.com/MinFin-NL/cbsmcp
cd cbsmcp
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export MCP_SHARED_SECRET="$(openssl rand -hex 32)"
python server.py
```

### Run with Docker

```bash
docker build -t cbsmcp .
docker run --rm -p 8080:8080 -e MCP_SHARED_SECRET=your-secret cbsmcp
```

### Connect an MCP client

The server speaks the MCP streamable HTTP transport at `/mcp`. Every request must carry the shared secret:

```text
URL:    http://localhost:8080/mcp
Header: Authorization: Bearer <MCP_SHARED_SECRET>
```

For a client that is configured with JSON, the entry typically looks like this:

```json
{
  "mcpServers": {
    "cbs": {
      "type": "http",
      "url": "http://localhost:8080/mcp",
      "headers": { "Authorization": "Bearer <MCP_SHARED_SECRET>" }
    }
  }
}
```

When you deploy the server outside your own machine, put it behind HTTPS so the token is not sent in plain text.

## Available tools

### `search_tables`

Finds CBS tables whose titles contain a keyword.

```text
keyword: "landbouw"
```

### `describe_table`

Lists a table's dimensions and measures. Results can be searched or paginated.

Parameters:

- `table_id`
- `search`
- `group`
- `offset`
- `limit`
- `include_descriptions`

### `list_dimension`

Lists the available keys and titles for a table dimension, such as regions or periods.

```text
table_id: "83583NED"
dimension: "RegioS"
search: "Amsterdam"
```

### `get_data`

Retrieves rows from a CBS table using an OData filter.

Parameters:

- `table_id`
- `filter`
- `top`
- `select`

For example:

```text
table_id: "83583NED"
filter: "Perioden eq '2023JJ00'"
select: "TotaleBevolking"
top: 100
```

## Data source and attribution

All data comes from the [CBS Open Data API](https://opendata.cbs.nl) of Statistics Netherlands (Centraal Bureau voor de Statistiek). CBS publishes its open data under the [Creative Commons Attribution 4.0 (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) licence: when you publish results obtained through this server, credit CBS as the source.

This project is not affiliated with or endorsed by CBS.

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for how to report issues and open pull requests. This project follows a [Code of Conduct](CODE_OF_CONDUCT.md).

## Security

Found a potential security issue? Please do not open a public issue. See [SECURITY.md](SECURITY.md) for how to report it safely.

## License

Copyright © Ministry of Finance (The Netherlands).
Licensed under the [EUPL-1.2](LICENSE.md).

See [publiccode.yml](publiccode.yml) for the project's metadata according to the publiccode.yml standard.
