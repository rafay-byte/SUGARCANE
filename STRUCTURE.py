import os


def print_directory_tree(root_dir, indent=''):
    # Get a list of all files and folders in the current directory
    try:
        items = os.listdir(root_dir)
    except PermissionError:
        return  # Skip folders we don't have access to

    for i, item in enumerate(sorted(items)):
        path = os.path.join(root_dir, item)
        is_last = (i == len(items) - 1)

        # Determine the branch character
        branch = '└── ' if is_last else '├── '

        # Print the current item (folder or file with extension)
        print(f"{indent}{branch}{item}")

        # If it's a directory, recurse into it
        if os.path.isdir(path):
            extension = '    ' if is_last else '│   '
            print_directory_tree(path, indent + extension)


# Usage
# Change '.' to the specific path you want to scan
target_path = 'C:\PY PROJECTS\SUGARCANE\dataset'
print(f"Structure for: {os.path.abspath(target_path)}")
print_directory_tree(target_path)