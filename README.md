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
