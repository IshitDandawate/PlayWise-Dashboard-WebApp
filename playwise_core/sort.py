def merge_sort(arr, key_func=lambda x: x, reverse=False):
    """
    Merge sort implementation.
    Time: O(n log n), Space: O(n)
    - arr: list to sort.
    - key_func: function extracting sort key.
    - reverse: descending if True.
    """
    if len(arr) <= 1:
        return arr.copy()

    mid = len(arr) // 2
    left = merge_sort(arr[:mid], key_func, reverse)
    right = merge_sort(arr[mid:], key_func, reverse)

    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        left_key = key_func(left[i])
        right_key = key_func(right[j])
        if reverse:
            pick_left = left_key > right_key
        else:
            pick_left = left_key < right_key

        if pick_left:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    # Append remaining
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged
