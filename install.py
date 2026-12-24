"""Link this checkout into a skill directory without replacing existing installs."""

import argparse
import os
from pathlib import Path


def install():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agent", choices=["codex", "claude", "generic"])
    parser.add_argument("--skills-dir", type=Path, help="custom parent directory for skills")
    args = parser.parse_args()
    source = Path(__file__).resolve().parent / "skills" / "jxhnny-dev"
    if not (source / "SKILL.md").is_file():
        parser.error("missing skill source")
    directory = args.skills_dir
    if directory is None:
        if args.agent == "generic":
            parser.error("provide --skills-dir for this agent")
        if args.agent == "codex":
            directory = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "skills"
        else:
            directory = Path.home() / ".claude" / "skills"
    directory = directory.expanduser().absolute()
    directory.mkdir(parents=True, exist_ok=True)
    destination = directory / source.name
    if destination.is_symlink() and destination.resolve() == source:
        print(f"Already installed at {destination}")
        return
    try:
        destination.symlink_to(source, target_is_directory=True)
    except FileExistsError:
        parser.error(f"existing install preserved at {destination}")
    print(f"Installed at {destination}")


if __name__ == "__main__":
    install()
