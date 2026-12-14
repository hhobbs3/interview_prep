from collections import OrderedDict

class LRUCache:

    def __init__(self, capacity: int):
        self.data: dict[int, int] = OrderedDict()
        self.capacity: int = capacity

    def get(self, key: int) -> int:
        if key not in self.data:
            return -1 
        else:
            return self.data.setdefault(key, self.data.pop(key))  # move to end if it exists

    def put(self, key: int, value: int) -> None:
        try:
            self.data.move_to_end(key)  # move to end if it exists
            self.data[key] = value      # update value
        except KeyError:
            self.data[key] = value      # add new key-value pair
            if len(self.data) > self.capacity:
                self.data.popitem(last=False)  # pop first item if capacity is exceeded


def main():
    lRUCache = LRUCache(2);
    lRUCache.put(1, 1); # cache is {1=1}
    lRUCache.put(2, 2); # cache is {1=1, 2=2}
    assert lRUCache.get(1) == 1;    # return 1
    lRUCache.put(3, 3); # LRU key was 2, evicts key 2, cache is {1=1, 3=3}
    assert lRUCache.get(2) == -1;    # returns -1 (not found)
    lRUCache.put(4, 4); # LRU key was 1, evicts key 1, cache is {4=4, 3=3}
    assert lRUCache.get(1) == -1;    # return -1 (not found)
    assert lRUCache.get(3) == 3;    # return 3
    assert lRUCache.get(4) == 4;    # return 4

if __name__ == "__main__":
    main()