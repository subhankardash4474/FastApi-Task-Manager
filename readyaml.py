from pathlib import Path

import yaml

BASE_DIR = Path(__file__).resolve().parent

class ReadYamlStructure:
    def __init__(self):
        self.YAML_DIR = BASE_DIR / "properties.yaml"

    def readyamlcontent(self):
        with open(self.YAML_DIR, encoding="utf-8") as f:
            config = yaml.safe_load(f)

        return config

RYS = ReadYamlStructure()
