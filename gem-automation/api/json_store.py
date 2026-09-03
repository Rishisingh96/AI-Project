import json
from pathlib import Path


PROFILE_FILE = Path(
    "data/profile.json"
)


def save_profile_to_json(profile: dict):

    PROFILE_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        PROFILE_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            profile,
            file,
            indent=4,
            ensure_ascii=False
        )

    return str(PROFILE_FILE)