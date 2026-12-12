class Node:
    def __init__(self):
        self.value = ''  
        self.children: dict [str, Node] = {}

class FileSystem:
    def __init__(self):
        self.fs = Node()

    def create_path(self, path: str, value: int) -> bool:
        path_parts = path.split('/')[1:]
        path_pointer = self.fs
        for part in path_parts[:-1]:
            if part not in path_pointer.children.keys():
                # path leading to final node doesn't exist
                return False
            path_pointer = path_pointer.children[part]

        final_part = path_parts[-1]
        if final_part in path_pointer.children.keys():
            # final node already in path
            return False
        
        new_node = Node()
        new_node.value = value
        path_pointer.children[final_part] = new_node
        return True
        
    def get(self, path: str) -> int :
        path_parts = path.split('/')[1:]
        path_pointer = self.fs
        for part in path_parts:
            if part not in path_pointer.children.keys():
                return -1
            path_pointer = path_pointer.children[part]
        return path_pointer.value
        


def main() -> None:
    fs = FileSystem()
    assert fs.create_path("/a", 1) == True
    assert fs.get('/a') == 1
    assert fs.create_path("/a/b", 2) == True
    assert fs.get('/a/b') == 2
    assert fs.create_path("/a", 1) == False
    assert fs.create_path('/a', 10) == False

    assert fs.get('/a/c') == -1
    fs.create_path('/a/c', 3)
    assert fs.get('/a/c') == 3
    assert fs.get('/a/b') == 2



if __name__ == "__main__":
    main()