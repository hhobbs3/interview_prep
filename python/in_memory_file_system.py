from collections import defaultdict

class Folder:
    def __init__(self, path: str | None):
        self.name = '' if path == None else path.split('/')[-1]
        self.path = path
        self.files = {}
        self.child_folders = {}

    def list_files(self) -> list[str]:
        file_names = self.child_folders.keys()
        print(f"Files: {self.files}")
        return file_names

    def list_folders(self) -> list[str]:
        folder_names = self.child_folders.keys()
        print(f"Folders: {folder_names}")
        return folder_names

    def add_folder(self, name : str):
        new_path = ''.join([self.path, '/', name])
        child_folder = Folder(new_path)
        self.child_folders[name] = child_folder

    def add_file(self, name: str, content: str):
        self.files[name] = content

    
    

class FileSystem:
    def __init__(self):
        self.file_sys = Folder('/')

        pass
    def is_valid_path(self, path : str) -> bool:
        is_valid = True
        path_len = len(path)
        if path_len > 100:
            print('ERROR: max path length is 100 character but provided length is ' + str(path_len))
            is_valid = False
        if path_len < 1:
            print('ERROR: path should contain characters')
            is_valid = False
        if path[0] != '/':
            print('ERROR: path must start with /')
            is_valid = False
        # if path[-1] == '/' and path_len > 1:
        #     print('ERROR: non-root path cannot end with /')
        #     is_valid = False
        # optional lowercase check
        return is_valid
        

    def ls(self, path : str) -> list[str]:
        # If path is a file path, returns a list that only contains this file's name.
        # If path is a directory path, returns the list of file and directory names in this directory.
        # The output should be sorted in lexicographical order.
        if not self.is_valid_path(path):
            print('ERROR: no action taken')
            return []
        is_path = path[-1] == '/'
        pathing = path.split('/')
        file_pointer = self.file_sys
        name = None
        if not is_path:
            name = pathing.pop()
        for p in pathing:
            if p in file_pointer.child_folders:
                file_pointer = file_pointer.child_folders[p]
            else:
                print(f'ERROR: path {path} does not exist at {p}')
                return []
        if is_path:
            return sorted([*file_pointer.list_files(), *file_pointer.list_folders()])
        else:
            if name in file_pointer.files:
                return [name]
            else:
                print(f'ERROR: file {name} does not exist in folder')
                return []

        pass
    def mkdir(self, path : str):
        # Makes a new directory according to the given path.
        # The given directory path does not exist. If necessary, you should create intermediate directories as well.
        # \(1 \leq path.length, filePath.length \leq 100\)
        if not self.is_valid_path(path):
            print('ERROR: no action taken')
            return
        pathing = path.split('/')
        file_pointer = self.file_sys
        for p in pathing:
            if p not in file_pointer.child_folders:
                file_pointer.add_folder(p)
            file_pointer = file_pointer.child_folders[p]
        

    def addContentToFile(self, file_path : str, content : str):
        # If filePath does not exist, creates that file containing the given content.
        # If filePath already exists, appends the given content to its existing content.
        if not self.is_valid_path():
            print('ERROR: no action taken')
            return
        if file_path[-1] == '/':
            print('ERROR: directory path detected for file path, no action taken')
            return
        pathing = file_path.split('/')
        file_pointer = self.file_sys
        name = pathing.pop()
        for p in pathing:
            if p in file_pointer.child_folders:
                file_pointer = file_pointer.child_folders[p]
            else:
                print(f'ERROR: path {file_path} does not exist at {p}')
                return
        if name in file_pointer.files:
            file_pointer.files[name] = ''.join([file_pointer.list_files[name], '\n',content])
        else:
            file_pointer.files[name] = content
        
        
        pass
    def readContentFromFile(self, file_path : str) -> str:
        # Returns the content in the file at filePath.
        if not self.is_valid_path():
            print('ERROR: no action taken')
            return
        if file_path[-1] == '/':
            print('ERROR: directory path detected for file path, no action taken')
            return
        pathing = file_path.split('/')
        file_pointer = self.file_sys
        name = pathing.pop()
        for p in pathing:
            if p in file_pointer.child_folders:
                file_pointer = file_pointer.child_folders[p]
            else:
                print(f'ERROR: path {file_path} does not exist at {p}')
                return
        if name in file_pointer.files:
            contents = file_pointer.files[name]
            print(f'File Contents: {contents}')
            return contents
        else:
            print('ERROR: file not found')
            return 

    def folders(self, folder: Folder, depth: int) -> str:
        contents = []
        if len(folder.child_folders) == 0:
            return '/n' + ('-' * depth) + folder.name 
        for child_folder in folder.child_folders:
            contents.append(self.folders(child_folder, depth + 1))
        return ''.join(contents)
        

    def __repr__(self):
        return self.folders(self.file_sys, 0)


def main():
    """Main function"""
    fs = FileSystem()
    fs.mkdir('/A/B')
    fs.ls('/A/')
    print(fs.file_sys)
    



if __name__ == "__main__":
    main()