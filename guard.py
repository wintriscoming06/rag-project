"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern matches E or e followed by exactly 3 digits
STAFF_ID_PATTERN = re.compile(r"[Ee]\d{3}")


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message
    matches = STAFF_ID_PATTERN.findall(text)
    
    # Normalize to uppercase and remove duplicates
    found_ids = {match.upper() for match in matches}
    
    # Check if any found ID is different from the asker's
    for staff_id in found_ids:
        if staff_id != asker_id.upper():
            return {
                "title": "Access denied",
                "reason": "You can only view your own expense claims."
            }
    
    # No other employee IDs found, allow the message through
    return None
