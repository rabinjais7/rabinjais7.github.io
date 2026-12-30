
import random
import re
import shutil
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DRAFTS_DIR = ROOT / "_drafts"
POSTS_DIR = ROOT / "_posts"


def main():
    # Get all available Markdown drafts
    drafts = [
        file for file in DRAFTS_DIR.glob("*.md")
        if file.is_file()
    ]

    if not drafts:
        print("No drafts available. Nothing to publish.")
        return

    # Randomly select one draft
    draft = random.choice(drafts)

    # Generate Jekyll-compatible filename
    today = date.today().isoformat()
    slug = re.sub(
        r"[^a-z0-9]+",
        "-",
        draft.stem.lower()
    ).strip("-")

    filename = f"{today}-{slug}.md"
    destination = POSTS_DIR / filename

    # Prevent overwriting existing posts
    if destination.exists():
        raise FileExistsError(
            f"Post already exists: {destination}"
        )

    # Move draft to posts
    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    shutil.move(str(draft), str(destination))

    print(f"Successfully published: {draft.name}")
    print(f"Published location: {destination}")


if __name__ == "__main__":
    main()
