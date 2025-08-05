class BSTNode:
    def __init__(self, key):
        self.key = key          # rating (1-5)
        self.songs = []         # list of songs with this rating
        self.left = None
        self.right = None

class RatingBST:
    def __init__(self):
        self.root = None

    def insert(self, song):
        # Insert song based on song.rating; create node if needed
        self.root = self._insert(self.root, song)

    def _insert(self, node, song):
        if node is None:
            new_node = BSTNode(song.rating)
            new_node.songs.append(song)
            return new_node
        if song.rating < node.key:
            node.left = self._insert(node.left, song)
        elif song.rating > node.key:
            node.right = self._insert(node.right, song)
        else:
            # rating matches, append song to songs list
            node.songs.append(song)
        return node

    def search(self, rating):
        # Search for the node with given rating, return list of songs or empty list
        current = self.root
        while current:
            if rating < current.key:
                current = current.left
            elif rating > current.key:
                current = current.right
            else:
                return current.songs
        return []

    def remove(self, rating, song):
        # Remove a song with specified rating and id from the BST
        self.root = self._remove(self.root, rating, song)

    def _remove(self, node, rating, song):
        if node is None:
            return None
        if rating < node.key:
            node.left = self._remove(node.left, rating, song)
        elif rating > node.key:
            node.right = self._remove(node.right, rating, song)
        else:
            # Found rating node; remove song from list
            node.songs = [s for s in node.songs if s.id != song.id]
            # Optionally, remove node if no songs remain
            if not node.songs:
                # handle BST node removal (standard BST node delete)
                if node.left is None:
                    return node.right
                elif node.right is None:
                    return node.left
                else:
                    # Find min in right subtree
                    min_larger_node = self._find_min(node.right)
                    node.key = min_larger_node.key
                    node.songs = min_larger_node.songs
                    node.right = self._remove(node.right, min_larger_node.key, song=None)
        return node

    def _find_min(self, node):
        while node.left:
            node = node.left
        return node
