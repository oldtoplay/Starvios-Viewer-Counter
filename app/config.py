import configparser
import sys
from pathlib import Path


def get_config_path():
    if getattr(sys, "frozen", False):
        project_dir = Path(sys.executable).resolve().parent
    else:
        project_dir = Path(__file__).resolve().parent.parent
    return project_dir / "config.ini"


DEFAULTS = {
    "stream_id": "",
    "font_family": "Arial",
    "font_size": "64",
    "font_color": "#FFFFFF",
    "background_mode": "transparent",
    "background_color": "#000000",
    "show_logo": "false",
    "logo_size": "64",
    "logo_counter_gap": "10",
    "server_port": "8766"
}


def load_config():
    config = configparser.ConfigParser()
    config["GENERAL"] = DEFAULTS.copy()
    config_path = get_config_path()
    if config_path.exists():
        config.read(config_path, encoding="utf-8")
        if "GENERAL" not in config:
            config["GENERAL"] = DEFAULTS.copy()
        else:
            for key, value in DEFAULTS.items():
                if key not in config["GENERAL"]:
                    config["GENERAL"][key] = value
    return config


def save_config(config):
    config_path = get_config_path()
    with open(config_path, "w", encoding="utf-8") as file:
        config.write(file)


def get_setting(config, key):
    return config["GENERAL"].get(key, DEFAULTS.get(key, ""))


def update_setting(config, key, value):
    config["GENERAL"][key] = str(value)
    save_config(config)
