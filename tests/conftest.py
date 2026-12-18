import os

# config.settings is built at import time and requires it
os.environ.setdefault("DOWNLOAD_STORAGE_BASE_URL", "https://downloads.test/")

# handlers builds its repositories at import: the db package requires these, but never connects in tests
# (test_handlers replaces the repository). MQTT off: tests never reach a broker
os.environ.setdefault("DB_NAME", "test")
os.environ.setdefault("DB_USER", "test")
os.environ.setdefault("DB_PASSWORD", "test")
os.environ.setdefault("LOG_SERVICE", "paddlesync")
os.environ.setdefault("MQTT_ENABLED", "false")
