from pathlib import Path

p = Path("docs")
queue = [p]

while queue:
    path = queue.pop()
    for file in path.iterdir():
        if file.is_dir():
            if len(list(file.iterdir())) > 0:
                queue.append(file)
            else:
                file.rmdir()
        elif file.suffix != ".md":
            file.unlink()
