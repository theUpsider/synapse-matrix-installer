import os
import sys
from pathlib import Path
from typing import Dict, Iterable

TEMPLATE_DIR = Path(__file__).parent / "templates"

# Files that must be rendered along with their destination on the shared volumes.
TEMPLATES = {
    "homeserver.yaml": Path("/data/homeserver.yaml"),
    "element-call-config.json": Path("/element-config/config.json"),
    "livekit-config.yaml": Path("/livekit/config.yaml"),
    "wellknown-client": Path("/wellknown/matrix/client"),
    "wellknown-server": Path("/wellknown/matrix/server"),
}

REQUIRED_ENV_VARS = [
    "SERVER_NAME",
    "POSTGRES_PASSWORD",
    "LIVEKIT_API_KEY",
    "LIVEKIT_API_SECRET",
]

OPTIONAL_ENV_VARS = {
    "UID": "991",
    "GID": "991",
}


def render_template(template: str, context: Dict[str, str]) -> str:
    """Very small placeholder renderer replacing {{VAR}} occurrences."""
    rendered = template
    for key, value in context.items():
        rendered = rendered.replace(f"{{{{{key}}}}}", value)
    return rendered


def load_context() -> Dict[str, str]:
    missing: Iterable[str] = [
        var for var in REQUIRED_ENV_VARS if not os.getenv(var)]
    if missing:
        print(
            f"Missing required environment variables: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)

    context = {var: os.environ[var] for var in REQUIRED_ENV_VARS}
    for var, default in OPTIONAL_ENV_VARS.items():
        context[var] = os.environ.get(var, default)
    return context


def write_file(destination: Path, content: str, context: Dict[str, str]) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content)

    uid = int(context.get("UID", OPTIONAL_ENV_VARS["UID"]))
    gid = int(context.get("GID", OPTIONAL_ENV_VARS["GID"]))
    if not hasattr(os, "chown"):
        return

    try:
        # type: ignore[attr-defined]
        getattr(os, "chown")(destination, uid, gid)
    except PermissionError:
        # Files will still be usable; warn but continue.
        print(
            f"Warning: insufficient permissions to chown {destination}", file=sys.stderr)


def main() -> None:
    context = load_context()

    for template_name, destination in TEMPLATES.items():
        template_path = TEMPLATE_DIR / template_name
        if not template_path.exists():
            print(f"Template {template_path} is missing", file=sys.stderr)
            sys.exit(1)

        raw_template = template_path.read_text()
        rendered = render_template(raw_template, context)
        write_file(destination, rendered, context)
        print(f"Rendered {template_name} -> {destination}")

    print("All configs generated!")


if __name__ == "__main__":
    main()
