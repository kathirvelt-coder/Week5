
import yaml
from pathlib import Path


CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"


def load_config():
    """Load application settings from config.yaml."""

    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {CONFIG_PATH}"
        )

    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Invalid configuration file.")

    retrieval = config.get("retrieval", {})

    if not retrieval.get("use_bm25") and not retrieval.get("use_vector"):
        raise ValueError(
            "At least one retrieval method must be enabled."
        )

    return config


if __name__ == "__main__":
    settings = load_config()

    print("========== APPLICATION CONFIGURATION ==========")
    print(settings)
