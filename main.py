from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
import yaml

app = FastAPI()

# Allow requests from anywhere (assignment requires browser access)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

load_dotenv()

# -------------------------
# Helper functions
# -------------------------

def to_bool(value):
    return str(value).lower() in ("true", "1", "yes", "on")

def convert(key, value):
    if key in ("port", "workers"):
        return int(value)
    elif key == "debug":
        return to_bool(value)
    else:
        return str(value)

# -------------------------
# Layer 1: Defaults
# -------------------------

config = {
    "port": 8000,
    "workers": 1,
    "debug": True,
    "log_level": "info",
    "api_key": "default-secret-000",
}

# -------------------------
# Layer 2: YAML
# -------------------------

if os.path.exists("config.development.yaml"):
    with open("config.development.yaml", "r") as f:
        data = yaml.safe_load(f)
        if data:
            config.update(data)

# -------------------------
# Layer 3: .env
# -------------------------

if os.getenv("NUM_WORKERS"):
    config["workers"] = int(os.getenv("NUM_WORKERS"))

if os.getenv("APP_DEBUG"):
    config["debug"] = to_bool(os.getenv("APP_DEBUG"))

if os.getenv("APP_API_KEY"):
    config["api_key"] = os.getenv("APP_API_KEY")

# -------------------------
# Layer 4: OS Environment
# -------------------------

if os.getenv("APP_PORT"):
    config["port"] = int(os.getenv("APP_PORT"))

if os.getenv("APP_WORKERS"):
    config["workers"] = int(os.getenv("APP_WORKERS"))

if os.getenv("APP_DEBUG"):
    config["debug"] = to_bool(os.getenv("APP_DEBUG"))

if os.getenv("APP_LOG_LEVEL"):
    config["log_level"] = os.getenv("APP_LOG_LEVEL")

if os.getenv("APP_API_KEY"):
    config["api_key"] = os.getenv("APP_API_KEY")

# -------------------------
# Endpoint
# -------------------------

@app.get("/effective-config")
def effective_config(set: list[str] = Query(default=[])):
    result = config.copy()

    # CLI overrides
    for item in set:
        if "=" not in item:
            continue

        key, value = item.split("=", 1)
        result[key] = convert(key, value)

    # Never expose secret
    result["api_key"] = "****"

    return result
