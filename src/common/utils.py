import os
import tomllib
from pathlib import Path

import termcolor


# config can be loaded from environment or config file
# I am going to use toml for storing config


class DBConfig:
    def __init__(self, **kwargs):
        return
        db_str = kwargs.get("db_url", "database.sqlite")
        if db_str == "pg":
            self.db_str = Path("runtime/pgurl").read_text().strip()
        else:
            self.db_str = db_str


class ServerConfig:
    def __init__(self, **kwargs):
        self.database_port = kwargs.get("database_port", 43234)
        self.file_storage_port = kwargs.get("file_storage_port", 43235)


class LogConfig:
    def __init__(self, **kwargs):
        self.log_level = kwargs.get("log_level", "INFO")
        self.to_file = kwargs.get("to_file", True)
        self.to_console = kwargs.get("to_console", False)
        self.rotate_after = kwargs.get("rotate_after", "700 MB")
        self.file_name = kwargs.get("file_name", "app")


class CoreConfig:
    def __init__(self, **kwargs):
        self.runtime_dir = Path(kwargs.get("runtime_dir", "runtime"))
        self.no_of_jobs = 2
        try:
            self.base_url = kwargs["base_url"]
        except KeyError:
            print(f"invalid configuration: {termcolor.colored('base_url')} missing")

    def rt_file(self, name):
        return self.runtime_dir.joinpath(name)


POSSIBLE_CONFIG_GROUPS = {
    "core": CoreConfig,
    "log": LogConfig,
    "server": ServerConfig,
    "db": DBConfig,
}


class ConfigDict:
    core: CoreConfig
    log: LogConfig
    server: ServerConfig
    db: DBConfig

    def __init__(self, config_file: Path):
        self.config_file = config_file
        cfg_data = tomllib.loads(self.config_file.read_text(encoding="utf-8"))
        for key, value in cfg_data.items():
            if key in POSSIBLE_CONFIG_GROUPS:
                setattr(self, key, POSSIBLE_CONFIG_GROUPS[key](**cfg_data[key]))
            else:
                setattr(self, key, value)


def load_config(cfg_path: Path | None = None) -> ConfigDict:
    """Returns the default config file"""
    if cfg_path is None:
        cfg_path = Path(os.environ.get("CFG_FILE", "config.toml"))
    return ConfigDict(cfg_path)
