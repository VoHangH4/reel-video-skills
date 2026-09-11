import argparse
import shutil
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = SKILL_ROOT / "assets" / "remotion-template"


def main() -> None:
    parser = argparse.ArgumentParser(description="Copy the motivational quote Remotion starter")
    parser.add_argument("--target", required=True, help="New empty project directory")
    args = parser.parse_args()

    target = Path(args.target).expanduser().resolve()
    if not TEMPLATE.is_dir():
        raise FileNotFoundError(f"Bundled template is missing: {TEMPLATE}")
    if target.exists() and any(target.iterdir()):
        raise SystemExit(f"Refusing to overwrite a non-empty directory: {target}")

    target.mkdir(parents=True, exist_ok=True)
    shutil.copytree(TEMPLATE, target, dirs_exist_ok=True)
    print(f"Created project at {target}")
    print("Next: npm install; add licensed music and generated Vbee voice; npm run studio")


if __name__ == "__main__":
    main()
