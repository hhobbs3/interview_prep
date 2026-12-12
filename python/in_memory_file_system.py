class Node:
    """One path segment. A directory has children; a file also stores content."""

    def __init__(self) -> None:
        self.children: dict[str, Node] = {}
        self.content: str = ""
        self.is_file: bool = False


class FileSystem:
    def __init__(self) -> None:
        self.root = Node()

    def _walk(self, path: str) -> Node:
        """Follow an absolute path that already exists. '/' stays at the root."""
        node = self.root
        if path == "/":
            return node
        for name in path.split("/")[1:]:
            node = node.children[name]
        return node

    def ls(self, path: str) -> list[str]:
        node = self._walk(path)
        if node.is_file:
            return [path.split("/")[-1]]
        return sorted(node.children)

    def mkdir(self, path: str) -> None:
        node = self.root
        for name in path.split("/")[1:]:
            node = node.children.setdefault(name, Node())

    def addContentToFile(self, filePath: str, content: str) -> None:
        *dirs, name = filePath.split("/")[1:]
        node = self.root
        for directory in dirs:
            node = node.children[directory]
        if name not in node.children:
            file_node = Node()
            file_node.is_file = True
            node.children[name] = file_node
        node.children[name].content += content

    def readContentFromFile(self, filePath: str) -> str:
        return self._walk(filePath).content


def main() -> None:
    fs = FileSystem()
    assert fs.ls("/") == []
    fs.mkdir("/a/b/c")
    fs.addContentToFile("/a/b/c/d", "hello")
    assert fs.ls("/") == ["a"]
    assert fs.ls("/a") == ["b"]
    assert fs.ls("/a/b/c") == ["d"]
    assert fs.ls("/a/b/c/d") == ["d"]
    assert fs.readContentFromFile("/a/b/c/d") == "hello"
    fs.addContentToFile("/a/b/c/d", "world")
    assert fs.readContentFromFile("/a/b/c/d") == "helloworld"
    fs.mkdir("/a/b/e")
    fs.addContentToFile("/a/b/c/f", "x")
    assert fs.ls("/a/b") == ["c", "e"]
    assert fs.ls("/a/b/c") == ["d", "f"]
    print("ok")

    fs.addContentToFile("/a/b/c/f/g", "test")
    print(fs.readContentFromFile("/a/b/c/f/g"))
    print(fs.readContentFromFile("/a/b/c/f"))



if __name__ == "__main__":
    main()
