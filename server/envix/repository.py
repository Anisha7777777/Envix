import json
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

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


def parse_github_repo_url(url: str) -> tuple[str, str]:
    parsed_url = urlparse(url)

    if parsed_url.scheme != "https":
        raise ValueError("URL must use HTTPS")

    if parsed_url.hostname != "github.com":
        raise ValueError("URL must be a GitHub repository URL")

    path_parts = parsed_url.path.strip("/").split("/")
    if len(path_parts) != 2 or "" in path_parts:
        raise ValueError("URL must include an owner and repository name")

    repo_name = path_parts[1]
    if repo_name.endswith(".git"):
        repo_name = repo_name[:-4]

    if not repo_name:
        raise ValueError("Repository name must not be empty")

    return path_parts[0], repo_name

def fetch_repository_entries(repo_url: str) -> list[dict]:
    owner, repo = parse_github_repo_url(repo_url)
    api_url = f"https://api.github.com/repos/{owner}/{repo}/contents"

    request = Request(
        api_url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "Envix",
        },
    )

    with urlopen(request, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))

def extract_file_names(entries: list[dict]) -> list[str]:
    file_names = []
    for entry in entries:
        if entry["type"] == "file":
            file_names.append(entry["name"])
    return file_names

def fetch_github_package_json(repo_url: str) -> dict:
    owner, repo = parse_github_repo_url(repo_url)
    api_url = f"https://api.github.com/repos/{owner}/{repo}/contents/package.json"
    headers = {
        "accept": "application/vnd.github.raw+json",
        "User-Agent": "Envix",
    }
    request = Request(api_url, headers=headers)

    with urlopen(request, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))

def analyze_github_repository(repo_url: str) -> dict:
    entries = fetch_repository_entries(repo_url)
    file_names = extract_file_names(entries)
    package_data = {}

    if "package.json" in file_names:
        package_data = fetch_github_package_json(repo_url)

    return build_repository_report(file_names, package_data, [])