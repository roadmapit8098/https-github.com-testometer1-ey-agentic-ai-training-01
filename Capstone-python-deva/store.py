import json
import os

FILE = os.path.join(os.path.dirname(__file__), "data.json")

def load():
    """Return all saved expenses as a list."""
    if os.path.exists(FILE):
        with open(FILE) as f:
            return json.load(f)
    return []

def save(items):
    """Write the whole list back to JSON file."""
    with open(FILE, "w") as f:
        json.dump(items, f, indent=2)

def add(title, amount, category):
    """Add one expense and return a friendly message."""
    items = load()
    items.append({
        "title": title,
        "amount": float(amount),
        "category": category,
    })
    save(items)
    return f"Added {title} ({amount})."

def list_all():
    """Show all expenses + total."""
    items = load()
    if not items:
        return "No expenses yet."
    lines = [f"- {it['title']}: {it['amount']} ({it['category']})" for it in items]
    total = sum(it["amount"] for it in items)
    return "\n".join(lines) + f"\n\nTOTAL: {total:.2f}"

def delete(index: int):
    """Delete one expense by index."""
    items = load()
    if 0 <= index < len(items):
        removed = items.pop(index)
        save(items)
        return f"Deleted {removed['title']}."
    return "That item does not exist."
