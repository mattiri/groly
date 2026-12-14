"""Constants for the Groly integration."""

DOMAIN = "groly"

# Configuration keys
CONF_URL = "url"
CONF_USERNAME = "username"
CONF_PASSWORD = "password"

# Defaults
DEFAULT_UPDATE_INTERVAL = 60  # seconds

# API endpoints
API_AUTH_LOGIN = "/api/auth/login"
API_LISTS = "/api/lists"
API_LIST_ITEMS = "/api/lists/{list_id}/items"
API_ITEM = "/api/items/{item_id}"