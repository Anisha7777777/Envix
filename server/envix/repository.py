import json
from pathlib import Path

def read_requirements(file_path: str) -> list[str]:
    dependencies = []
    try:
        for line in Path(file_path).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and line[0]!="#":
                dependencies.append(line)
        return dependencies
    except FileNotFoundError:
        print(f"Error reading requirements file: {file_path}")
        return []



def read_package_json(file_path: str) -> dict:
    try:
        text = Path(file_path).read_text(encoding="utf-8")
        data = json.loads(text)
        return data
    except FileNotFoundError:
        print(f"Package file not found: {file_path}")
        return {}
    except json.JSONDecodeError:
        print(f"Invalid JSON in package file: {file_path}")
        return {}

def summarize_node_dependencies(package_data: dict) -> dict:
    dependencies = package_data.get("dependencies", {})
    dependency_count = len(dependencies)
    return {
        "dependencies": dependencies,
        "dependency_count": dependency_count
    }

def detect_project_types(file_names: list[str]) -> list[str]:
    project_types = []
    if "package.json" in file_names:
        project_types.append("node")
    if "requirements.txt" in file_names or "pyproject.toml" in file_names:
        project_types.append("python")
    return project_types

def build_repository_report(
    file_names: list[str],
    package_data: dict,
    python_dependencies: list[str]
) -> dict:
    python_summary = {
        "dependencies": python_dependencies,
        "dependency_count": len(python_dependencies)
    }
    return {
        "project_types": detect_project_types(file_names),
        "node_summary": summarize_node_dependencies(package_data),
        "python_summary": python_summary
    }

def analyze_local_repository(folder_path: str) -> dict:
    folder = Path(folder_path)
    if not folder.is_dir():
        raise ValueError("Repository path must be an existing folder")

    file_names = []
    for path in folder.iterdir():
        if path.is_file():
            file_names.append(path.name)

    package_data = {}
    python_dependencies = []

    package_json_path = folder / "package.json"
    if package_json_path.is_file():
        package_data = read_package_json(package_json_path)

    requirements_file = folder / "requirements.txt"
    if requirements_file.is_file():
        python_dependencies = read_requirements(requirements_file)

    return build_repository_report(file_names, package_data, python_dependencies)
