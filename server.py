import os
import httpx
from mcp.server.fastmcp import FastMCP
import hmac
import uvicorn
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
import re

mcp = FastMCP(
    "cbs",
    stateless_http=True,
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 8080)),
)
BASE = "https://opendata.cbs.nl"
DIM_TYPES = {"Dimension", "TimeDimension", "GeoDimension"}

# Eén gedeelde verbinding: hergebruikt de verbinding met CBS tussen aanroepen
client = httpx.AsyncClient(timeout=30)

# Geheugen voor tabelbeschrijvingen: tabel-id -> lijst met eigenschappen
_props_cache = {}

async def odata(path, **params):
    params["$format"] = "json"
    for attempt in (1, 2):
        try:
            r = await client.get(f"{BASE}{path}", params=params)
            r.raise_for_status()
            return r.json()["value"]
        except httpx.TransportError:   # timeout of netwerkprobleem
            if attempt == 2:
                raise                  # tweede poging mislukt: geef de fout door

async def get_props(table_id):
    """Haal de beschrijving van een tabel één keer op en onthoud die."""
    if table_id not in _props_cache:
        _props_cache[table_id] = await odata(f"/ODataApi/odata/{table_id}/DataProperties")
    return _props_cache[table_id]

def parent_path(prop, by_id):
    """Bouw het groepspad, bijvoorbeeld 'Dieren > Aantal dieren'."""
    parts = []
    parent = by_id.get(prop.get("ParentID"))
    while parent:
        parts.append(parent["Title"].strip())
        parent = by_id.get(parent.get("ParentID"))
    return " > ".join(reversed(parts))

def to_text(rows):
    """Zet rijen om in compacte tekst: kolomnamen één keer, daarna alleen waarden."""
    if not rows:
        return "No rows found."
    cols = list(rows[0].keys())
    lines = ["|".join(cols)]
    for row in rows:
        lines.append("|".join("" if row.get(c) is None else str(row[c]).strip() for c in cols))
    return "\n".join(lines)

@mcp.tool()
async def search_tables(keyword: str):
    """Find CBS tables by keyword in the title. Table titles are general (e.g. 'Landbouw; gewassen, dieren en grondgebruik naar regio'):
    detailed items such as 'geiten' are columns. Search a broad theme here,
    then use describe_table(search=...) to find the column.
    Use the root or base of a word, singular, without suffix or prefix. 'Besteding' finds 'bestedingen' and 'bestedingsaandeel'
    You may give multiple words; a title must contain all of them, in any order.
    Each word is matched as a substring, so use the singular or stem.
    Start with one or two words; every extra word narrows the results.
    """
    words = re.findall(r"[\w'-]+", keyword.lower())
    if not words:
        return "Give at least one search word."

    f = " and ".join(
        "substringof('{}',tolower(Title))".format(w.replace("'", "''"))
        for w in words
    )
    limit = 50
    rows = await odata(
        "/ODataCatalog/Tables",
        **{"$filter": f, "$top": limit + 1, "$select": "Identifier,Title"},
    )
    truncated = len(rows) > limit
    result = to_text(rows[:limit])
    if truncated:
        result += f"\nOnly the first {limit} matches are shown; refine the keyword to see others."
    return result

@mcp.tool()
async def describe_table(table_id: str, search: str = "", group: str = "",
                         offset: int = 0, limit: int = 100,
                         include_descriptions: bool = False):
    """List a table's dimensions and measures in compact form: Key | group path > Title | Unit.
    search: words that must all occur in the measure title (e.g. 'rundvee').
    group: text that must occur in the group path (e.g. 'Aantal dieren').
    offset/limit: page through long lists (max 500 per call).
    include_descriptions: true adds descriptions, shortened to about 150 characters.  
    """
    props = await get_props(table_id)
    by_id = {p["ID"]: p for p in props}
    limit = min(limit, 500)

    # Alleen de echte kolommen (Type 'Topic'), samen met hun groepspad
    measures = []
    for p in props:
        if p["Type"] == "Topic":
            measures.append((p, parent_path(p, by_id)))

    if group:
        measures = [m for m in measures if group.lower() in m[1].lower()]
    if search:
        words = search.lower().split()
        measures = [m for m in measures if all(w in m[0]["Title"].lower() for w in words)]

    total = len(measures)
    page = measures[offset: offset + limit]

    lines = []
    if offset == 0:
        dims = [f'{p["Key"]} ({p["Title"].strip()})' for p in props if p["Type"] in DIM_TYPES]
        lines.append("Dimensions: " + ", ".join(dims))
    for p, path in page:
        title = p["Title"].strip()
        full = f"{path} > {title}" if path else title
        line = f'{p["Key"]} | {full} | {p.get("Unit") or "-"}'
        if include_descriptions and p.get("Description"):
            desc = " ".join(p["Description"].split())
            if len(desc) > 150:
                desc = desc[:150].rstrip() + "..."
            line += f"\n    {desc}"
        lines.append(line)

    end = offset + len(page)
    if end < total:
        lines.append(f"{end} of {total} shown. Use search, group or offset={end} for the rest.")
    else:
        lines.append(f"{total} of {total} shown (complete).")
    return "\n".join(lines)

@mcp.tool()
async def list_dimension(table_id: str, dimension: str, search: str = ""):
    """List codes of a dimension (e.g. RegioS, Leeftijd) as: Key | Title.
    search: words that must all occur in the title (e.g. 'Amsterdam' or '100 jaar')."""
    rows = await odata(f"/ODataApi/odata/{table_id}/{dimension}")
    words = search.lower().split()
    rows = [r for r in rows if all(w in r["Title"].lower() for w in words)]
    lines = [f'{r["Key"].strip()} | {r["Title"].strip()}' for r in rows[:100]]
    if len(rows) > 100:
        lines.append(f"100 of {len(rows)} shown. Use search for the rest.")
    return "\n".join(lines) if lines else "No matches."

@mcp.tool()
async def get_data(table_id: str, filter: str = "", top: int = 100, select: str = ""):
    """Query a table; filter is an OData $filter string.
    select: comma-separated measure Keys (from describe_table) to return only those columns.
    Dimension columns (region, period, ...) are always included so rows stay identifiable.
    Every dimension that you do not filter returns ALL its categories (including totals and subgroups).
    Filter every dimension to a single code, and verify what a code means before relying on it.
    
    FILTER SYNTAX FOR CODES: CBS can store dimension codes fixed-width strings padded with trailing spaces, but list_dimension shows them
    without padding. A plain `RegioS eq 'PV31'` therefore returns "No rows found".
    When filtering GeoDimensions, first try eq with code padded with spaces to 6 characters, then try eq unpadded, then try startswith (unpadded).
    For other dimension types, first try eq without extra padding, if no rows found try startswith (unpadded).
    """
    if top < 0:
        return "top must be zero or greater."

    effective_top = min(top, 500)
    p = {"$top": effective_top + 1}
    if filter:
        p["$filter"] = filter

    if select:
        props = await get_props(table_id)
        valid = {x["Key"] for x in props if x.get("Key")}
        wanted = [k.strip() for k in select.split(",") if k.strip() and k.strip() != "ID"]
        unknown = [k for k in wanted if k not in valid]
        if unknown:
            return f"Unknown Key(s): {', '.join(unknown)}. Use describe_table with search to find the right Keys."

        dims = [x["Key"] for x in props if x["Type"] in DIM_TYPES]
        p["$select"] = ",".join(["ID"] + [d for d in dims if d not in wanted] + wanted)

    rows = await odata(f"/ODataApi/odata/{table_id}/TypedDataSet", **p)

    truncated = len(rows) > effective_top
    if truncated:
        rows = rows[:effective_top]

    text = to_text(rows)

    notices = []
    if top > 500:
        notices.append("The requested row limit was capped at 500.")
    if truncated:
        notices.append(
            f"Only the first {effective_top} rows are shown; more rows exist. "
            "Narrow the filter or make multiple queries to retrieve more."
        )

    if notices:
        text += "\n" + " ".join(notices)

    return text

SECRET = os.environ.get("MCP_SHARED_SECRET", "")

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        if request.url.path.startswith("/.well-known/"):
            return JSONResponse({"error": "not found"}, status_code=404)
        raw = request.headers.get("authorization", "").strip()
        token = raw[6:].strip() if raw.lower().startswith("bearer") else raw
        print(f"{request.method} {request.url.path} auth_present={bool(raw)}", flush=True)
        if not SECRET or not hmac.compare_digest(token.encode(), SECRET.encode()):
            return JSONResponse({"error": "unauthorized"}, status_code=401)
        return await call_next(request)

if __name__ == "__main__":
    app = mcp.streamable_http_app()
    app.add_middleware(AuthMiddleware)
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
