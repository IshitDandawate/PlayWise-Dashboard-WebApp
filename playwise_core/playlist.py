from .song import Song
from datetime import datetime

class Node:
    def __init__(self, song):
        self.song = song
        self.prev = None
        self.next = None

class Playlist:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0
        self.reversed = False  # lazy reversal flag

    def add_song(self, song):
        """
        Adds song at tail logically (tail if not reversed; head if reversed).
        Time: O(1), Space: O(1)
        """
        node = Node(song)
        if not self.head:
            self.head = self.tail = node
        else:
            if not self.reversed:
                self.tail.next = node
                node.prev = self.tail
                self.tail = node
            else:
                self.head.prev = node
                node.next = self.head
                self.head = node
        self.size += 1

    def add_song_to_front(self, song):
        """
        Adds song at head logically.
        Time: O(1), Space: O(1)
        """
        node = Node(song)
        if not self.head:
            self.head = self.tail = node
        else:
            if not self.reversed:
                self.head.prev = node
                node.next = self.head
                self.head = node
            else:
                self.tail.next = node
                node.prev = self.tail
                self.tail = node
        self.size += 1

    def get_songs(self):
        """
        Returns list of song dicts in logical order respecting reversed flag.
        Time: O(n), Space: O(n)
        """
        songs = []
        if not self.reversed:
            curr = self.head
            while curr:
                songs.append(curr.song.to_dict())
                curr = curr.next
        else:
            curr = self.tail
            while curr:
                songs.append(curr.song.to_dict())
                curr = curr.prev
        return songs

    def reverse(self):
        """
        Lazy reverse by toggling flag.
        Time: O(1), Space: O(1)
        """
        self.reversed = not self.reversed

    def delete_song_by_index(self, index):

        """
        Delete song at index respecting reversed flag.
        Time: O(min(index, n-index)), Space: O(1)
        """
        if index < 0 or index >= self.size:
            return False

        actual_index = self.size - 1 - index if self.reversed else index

        if actual_index < self.size // 2:
            curr = self.head
            for _ in range(actual_index):
                curr = curr.next
        else:
            curr = self.tail
            for _ in range(self.size - 1 - actual_index):
                curr = curr.prev

        # Unlink node
        if curr.prev:
            curr.prev.next = curr.next
        else:
            self.head = curr.next

        if curr.next:
            curr.next.prev = curr.prev
        else:
            self.tail = curr.prev

        self.size -= 1
        return True
    
    def reorder(self, old_index, new_index):
        if old_index == new_index:
            return True

        if not (0 <= old_index < self.size) or not (0 <= new_index < self.size):
            return False

        # Calculate actual indices based on reversal flag
        actual_old = self.size - 1 - old_index if self.reversed else old_index
        actual_new = self.size - 1 - new_index if self.reversed else new_index

        # Find the node to move
        if actual_old < self.size // 2:
            curr = self.head
            for _ in range(actual_old):
                curr = curr.next
            direction_forward = True
        else:
            curr = self.tail
            for _ in range(self.size - 1 - actual_old):
                curr = curr.prev
            direction_forward = False

        # Detach curr from the list
        if curr.prev:
            curr.prev.next = curr.next
        else:
            self.head = curr.next

        if curr.next:
            curr.next.prev = curr.prev
        else:
            self.tail = curr.prev

        # Disconnect node pointers before reinsertion
        curr.prev = None
        curr.next = None

        # Insert at the new position
        if actual_new == 0:
            # Insert at head
            curr.next = self.head
            if self.head:
                self.head.prev = curr
            self.head = curr
            if self.tail is None:
                self.tail = curr
        else:
            # Find node at actual_new
            if actual_new < self.size // 2:
                pos = self.head
                for _ in range(actual_new):
                    pos = pos.next
                # Insert curr before pos
                curr.prev = pos.prev
                curr.next = pos
                if pos.prev:
                    pos.prev.next = curr
                else:
                    self.head = curr
                pos.prev = curr
            else:
                pos = self.tail
                for _ in range(self.size - 1 - actual_new):
                    pos = pos.prev
                # Insert curr after pos
                curr.prev = pos
                curr.next = pos.next
                if pos.next:
                    pos.next.prev = curr
                pos.next = curr
                if curr.next is None:
                    self.tail = curr

        return True




    def delete_song_by_song_id(self, song_id):
        curr = self.head
        while curr:
            if curr.song.id == song_id:
                if curr.prev:
                    curr.prev.next = curr.next
                else:
                    self.head = curr.next

                if curr.next:
                    curr.next.prev = curr.prev
                else:
                    self.tail = curr.prev

                curr.prev = None
                curr.next = None

                self.size -= 1
                return True
            curr = curr.next
        return False
