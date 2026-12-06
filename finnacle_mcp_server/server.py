"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """Input model for get_my_expense_claims. This tool takes no inputs."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    This tool takes no input. It returns only the claims submitted by the employee
    who is using the desk, as a JSON list sorted by submission date (newest first).

    Each claim has these fields:
    - claim_id (string): the unique claim identifier, for example "EXP-0033"
    - employee_id (string): the employee who submitted the claim, for example "E017"
    - expense_date (string, YYYY-MM-DD): when the expense occurred, for example "2026-12-07"
    - vendor (string): where the money was spent, for example "The Bay Leaf"
    - category (string): the expense type, for example "client_entertainment"
    - amount (integer): the amount in rupees, for example 4200
    - status (string): approval status, for example "pending" or "approved"
    - submitted_on (string, YYYY-MM-DD): when the claim was submitted, for example "2026-12-08"

    Returns: a JSON list of claims. If the employee has no claims, returns an empty list [].

    Example claim:
    {
      "claim_id": "EXP-0033",
      "employee_id": "E017",
      "expense_date": "2026-12-07",
      "vendor": "The Bay Leaf",
      "category": "client_entertainment",
      "amount": 4200,
      "status": "pending",
      "submitted_on": "2026-12-08"
    }
    """
    # Step 5: Read and validate the asker
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("asker_id is required to access expense claims")
    logger.info("get_my_expense_claims called by %s", asker_id)

    # Step 6: Build the CSV file path
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"

    # Step 7: Read and filter the claims
    claims = []
    with open(claims_file, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["employee_id"] == asker_id:
                # Step 8: Transform the data
                claims.append({
                    "claim_id": row["claim_id"],
                    "employee_id": row["employee_id"],
                    "expense_date": row["expense_date"],
                    "vendor": row["vendor"],
                    "category": row["category"],
                    "amount": int(row["amount"]),
                    "status": row["status"],
                    "submitted_on": row["submitted_on"],
                })

    # Step 9: Sort the claims
    claims.sort(key=lambda c: c["submitted_on"], reverse=True)

    # Step 10: Return as JSON
    return json.dumps(claims, ensure_ascii=False)
