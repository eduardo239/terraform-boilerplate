import os

def create_structure(base_path, structure):
    """Create directories and files recursively from a structure dictionary."""
    for name, content in structure.items():
        path = os.path.join(base_path, name)
        if isinstance(content, dict):
            os.makedirs(path, exist_ok=True)
            create_structure(path, content)
        else:
            with open(path, 'w') as f:
                f.write(content.strip())

def create_project_directory(project_name):
    """Create the base project directory and return its path."""
    base_path = os.path.join(os.getcwd(), project_name)
    os.makedirs(base_path, exist_ok=True)
    return base_path