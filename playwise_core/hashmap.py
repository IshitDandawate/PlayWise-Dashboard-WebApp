class SongHashMap:
    def __init__(self):
        self.by_id = {}
        self.by_title = {}

    def add_song(self, song):
        self.by_id[song.id] = song
        # Store list of songs under each title to handle duplicates
        if song.title not in self.by_title:
            self.by_title[song.title] = []
        self.by_title[song.title].append(song)

    def remove_song(self, song):
        self.by_id.pop(song.id, None)
        if song.title in self.by_title:
            try:
                self.by_title[song.title].remove(song)
                if not self.by_title[song.title]:
                    del self.by_title[song.title]
            except ValueError:
                # Song not found in list; ignore
                pass

    def search_by_id(self, song_id):
        return self.by_id.get(song_id)

    def search_by_title(self, title):
        return self.by_title.get(title, [])
