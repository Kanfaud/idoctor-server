import json
import os
import uuid
import logging
from dataclasses import dataclass, asdict
from datetime import datetime
from threading import Lock

logger = logging.getLogger(__name__)

@dataclass
class Bookmark:
    id: str
    line_number: int
    timestamp: str
    content: str
    note: str
    color: str  # Hex code

class BookmarkManager:
    def __init__(self, filepath="bookmarks.json"):
        self.filepath = filepath
        self.bookmarks = []
        self.lock = Lock()
        self.load_bookmarks()

    def add_bookmark(self, line_number: int, content: str, note: str = "", color: str = "#FFEB3B") -> Bookmark:
        """Add a new bookmark"""
        with self.lock:
            bookmark = Bookmark(
                id=uuid.uuid4().hex,
                line_number=line_number,
                timestamp=datetime.now().isoformat(),
                content=content,
                note=note,
                color=color
            )
            self.bookmarks.append(bookmark)
            self.save_bookmarks()
            return bookmark

    def remove_bookmark(self, bookmark_id: str):
        """Remove a bookmark by ID"""
        with self.lock:
            self.bookmarks = [b for b in self.bookmarks if b.id != bookmark_id]
            self.save_bookmarks()

    def get_bookmarks(self):
        """Get all bookmarks sorted by line number"""
        with self.lock:
            return sorted(self.bookmarks, key=lambda x: x.line_number)

    def save_bookmarks(self):
        """Save bookmarks to JSON file"""
        try:
            data = [asdict(b) for b in self.bookmarks]
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to save bookmarks: {e}")

    def load_bookmarks(self):
        """Load bookmarks from JSON file"""
        if not os.path.exists(self.filepath):
            return

        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                with self.lock:
                    self.bookmarks = [Bookmark(**item) for item in data]
            logger.info(f"Loaded {len(self.bookmarks)} bookmarks")
        except Exception as e:
            logger.error(f"Failed to load bookmarks: {e}")
            # Backup corrupt file
            if os.path.exists(self.filepath):
                try:
                    os.rename(self.filepath, f"{self.filepath}.bak")
                except:
                    pass
