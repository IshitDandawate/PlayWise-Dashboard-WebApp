from datetime import timedelta

class PlaylistAggregator:
    def __init__(self, playlist, playback_stack, rating_bst, song_lookup):
        self.playlist = playlist
        self.playback_stack = playback_stack
        self.rating_bst = rating_bst
        self.song_lookup = song_lookup

    def top_longest_songs(self, top_n=5):
        """
        Return top N longest songs using merge sort descending on duration.
        Time: O(n log n), Space: O(n)
        """
        songs = self.playlist.get_songs()
        from .sort import merge_sort
        sorted_songs = merge_sort(songs, key_func=lambda s: s['duration'], reverse=True)
        return sorted_songs[:top_n]

    def most_recently_played(self, top_n=5):
        """
        Return last N songs from playback stack.
        Time: O(top_n), Space: O(top_n)
        """
        return [song.to_dict() for song in reversed(self.playback_stack.stack[-top_n:])]

    def song_count_by_rating(self):
        """
        Count songs by rating using hashmap.
        Time: O(n), Space: O(1) for count dict.
        """
        counts = {r: 0 for r in range(1,6)}
        # We can iterate playlist or hashmap (playlist gives order)
        for song_dict in self.playlist.get_songs():
            counts[song_dict['rating']] += 1
        return counts

    def export_snapshot(self):
        """
        Returns dict with all snapshot info.
        Time: Overall O(n log n) due to sorting.
        """
        snapshot = {
            "top_longest_songs": self.top_longest_songs(),
            "most_recently_played": self.most_recently_played(),
            "song_count_by_rating": self.song_count_by_rating(),
            "total_songs": self.playlist.size,
        }
        return snapshot

    def format_duration(self, seconds: int):
        """Helper: format duration seconds to H:M:S"""
        tdelta = timedelta(seconds=seconds)
        return str(tdelta)
