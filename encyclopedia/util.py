import re
import os

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage

# Define where the markdown entries are stored
ENTRY_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../entries"))


def list_entries():
    """
    Returns a list of all names of encyclopedia entries.
    """
    try:
        _, _, filenames = next(os.walk(ENTRY_DIR))
    except StopIteration:
        filenames = []
    return sorted([re.sub(r"\.md$", "", filename) for filename in filenames if filename.endswith(".md")])

def save_entry(title, content):
    """
    Saves an encyclopedia entry, given its title and Markdwon content.
    If an existing entry with the same title already exists, it is replaced.
    """
    filepath = os.path.join(ENTRY_DIR, f"{title}.md")
    with open(filepath, "w", encoding="utf-8") as f: f.write(content)

def get_entry(title):
    """
    Retrieves an encyclopedia entry by its title.
    If no suvch entry exists, returns None.
    """
    try:
        f = default_storage.open(f"entries/{title}.md")
        return f.read().decode("utf-8")
    except FileNotFoundError:
        return None