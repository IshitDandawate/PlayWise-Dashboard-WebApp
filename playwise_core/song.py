import uuid
from datetime import datetime

class Song:
    def __init__(self, title, artist, duration, rating):
        self.id = str(uuid.uuid4())
        self.title = title
        self.artist = artist
        self.duration = duration
        self.rating = rating
        self.added_time = datetime.now()
        self.total_listen_time = 0

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "artist": self.artist,
            "duration": self.duration,
            "rating": self.rating,
            "added_time": self.added_time.isoformat(),
            "total_listen_time": self.total_listen_time
        }
