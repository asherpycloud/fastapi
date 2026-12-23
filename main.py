import logging
import math
import os
from html import escape

import psycopg
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()
logger = logging.getLogger(__name__)


@app.get("/", response_class=HTMLResponse)
def search_items(x: float | None = None, y: float | None = None, z: float | None = None):
    coordinates = (x, y, z)
    has_coordinates = any(value is not None for value in coordinates)
    results: list[tuple[int, str | None, float]] = []
    message = ""
    status_code = 200

    if has_coordinates and not all(value is not None for value in coordinates):
        message = "Enter all three coordinates to search."
    elif all(value is not None for value in coordinates):
        numeric_coordinates = (x, y, z)
        if not all(math.isfinite(value) for value in numeric_coordinates if value is not None):
            message = "Coordinates must be finite numbers."
        else:
            database_url = os.getenv("DATABASE_URL")
            if not database_url:
                message = "DATABASE_URL is not configured for the application."
                status_code = 503
            else:
                query_vector = f"[{x}, {y}, {z}]"
                try:
                    with psycopg.connect(database_url) as connection:
                        with connection.cursor() as cursor:
                            cursor.execute(
                                """
                                SELECT id, content, embedding <-> %s::vector AS distance
                                FROM items
                                ORDER BY embedding <-> %s::vector
                                LIMIT 10
                                """,
                                (query_vector, query_vector),
                            )
                            results = cursor.fetchall()
                except psycopg.Error:
                    logger.exception("PostgreSQL vector search failed")
                    message = (
                        "Database search failed. Check DATABASE_URL, the items table, "
                        "and the pgvector extension."
                    )
                    status_code = 503

    if results:
        rows = "".join(
            "<tr>"
            f"<td>{item_id}</td>"
            f"<td>{escape(content or '')}</td>"
            f"<td>{distance:.6f}</td>"
            "</tr>"
            for item_id, content, distance in results
        )
        results_html = (
            "<h2>Nearest items</h2>"
            "<table><thead><tr><th>ID</th><th>Content</th><th>L2 distance</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>"
        )
    elif has_coordinates and not message:
        results_html = "<p>No items found.</p>"
    else:
        results_html = ""

    message_html = f'<p class="message">{escape(message)}</p>' if message else ""
    x_value = "" if x is None else escape(str(x))
    y_value = "" if y is None else escape(str(y))
    z_value = "" if z is None else escape(str(z))
    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Search items</title>
  <style>
    body {{ font-family: sans-serif; margin: 2rem auto; max-width: 760px; padding: 0 1rem; }}
    label {{ display: inline-block; margin: 0.5rem 1rem 0.5rem 0; }}
    input {{ display: block; margin-top: 0.25rem; padding: 0.4rem; width: 7rem; }}
    button {{ padding: 0.5rem 0.8rem; }}
    table {{ border-collapse: collapse; margin-top: 1rem; width: 100%; }}
    th, td {{ border: 1px solid #ccc; padding: 0.5rem; text-align: left; }}
    .message {{ color: #a00; }}
  </style>
</head>
<body>
  <h1>Search items</h1>
  <p>Enter the three coordinates of a query vector. Results are ordered by L2 (Euclidean) distance.</p>
  <form action="/" method="get">
    <label>X <input name="x" type="number" step="any" value="{x_value}" required></label>
    <label>Y <input name="y" type="number" step="any" value="{y_value}" required></label>
    <label>Z <input name="z" type="number" step="any" value="{z_value}" required></label>
    <button type="submit">Search</button>
  </form>
  {message_html}
  {results_html}
</body>
</html>"""
    return HTMLResponse(content=page, status_code=status_code)
