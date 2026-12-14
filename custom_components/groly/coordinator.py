"""DataUpdateCoordinator for the Groly integration."""

from __future__ import annotations

import asyncio
import logging
from datetime import timedelta
from typing import Any

import aiohttp
import async_timeout

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .const import (
    API_AUTH_LOGIN,
    API_ITEM,
    API_LISTS,
    API_LIST_ITEMS,
    CONF_PASSWORD,
    CONF_URL,
    CONF_USERNAME,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

type GrolyConfigEntry = ConfigEntry[Any]


class GrolyAuthenticationError(Exception):
    """Auth error."""


class GrolyRequestError(Exception):
    """Request error."""


async def async_validate_input(
    hass: HomeAssistant, url: str, username: str, password: str
) -> dict[str, Any]:
    """Validate the user input allows us to connect."""
    # Sicherstellen, dass die URL ein Schema hat
    if not url.startswith(("http://", "https://")):
        url = f"http://{url}"
    session = async_get_clientsession(hass)
    login_url = f"{url}{API_AUTH_LOGIN}"
    login_payload = {"username": username, "password": password}
    try:
        async with async_timeout.timeout(10):
            async with session.post(login_url, json=login_payload) as resp:
                if resp.status == 401:
                    raise GrolyAuthenticationError
                resp.raise_for_status()
                await resp.json()
                session_id = None
                for cookie in resp.cookies.values():
                    if cookie.key == "session":
                        session_id = cookie.value
                        break
                if not session_id:
                    raise GrolyRequestError("No session cookie received")
    except aiohttp.ClientError as err:
        raise GrolyRequestError(f"Login failed: {err}") from err
    except asyncio.TimeoutError as err:
        raise GrolyRequestError(f"Login timeout: {err}") from err

    me_url = f"{url}/api/auth/me"
    cookies = {"session": session_id}
    try:
        async with async_timeout.timeout(10):
            async with session.get(me_url, cookies=cookies) as resp:
                if resp.status == 401:
                    raise GrolyAuthenticationError
                resp.raise_for_status()
                data = await resp.json()
    except aiohttp.ClientError as err:
        raise GrolyRequestError(f"Failed to verify session: {err}") from err
    except asyncio.TimeoutError as err:
        raise GrolyRequestError(f"Session verification timeout: {err}") from err

    return {
        "user_id": str(data["id"]),
        "username": data["username"],
        "title": f"Groly ({data['username']})",
    }


class GrolyDataUpdateCoordinator(DataUpdateCoordinator):
    """Class to manage fetching Groly data from API."""

    config_entry: GrolyConfigEntry
    lists: dict[str, dict[str, Any]]
    session_id: str | None
    url: str

    def __init__(
        self, hass: HomeAssistant, config_entry: GrolyConfigEntry, session: aiohttp.ClientSession
    ) -> None:
        """Initialize."""
        self.url = config_entry.data[CONF_URL].rstrip("/")
        self.session = session
        self.session_id = None
        self.username = config_entry.data[CONF_USERNAME]
        self.password = config_entry.data[CONF_PASSWORD]
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=60),
        )
        self.lists = {}

    async def _async_setup(self) -> None:
        """Set up the coordinator - login to Groly."""
        login_url = f"{self.url}{API_AUTH_LOGIN}"
        login_payload = {"username": self.username, "password": self.password}
        try:
            async with async_timeout.timeout(10):
                async with self.session.post(login_url, json=login_payload) as resp:
                    if resp.status == 401:
                        raise GrolyAuthenticationError
                    resp.raise_for_status()
                    await resp.json()
                    self.session_id = None
                    for cookie in resp.cookies.values():
                        if cookie.key == "session":
                            self.session_id = cookie.value
                            break
                    if not self.session_id:
                        raise GrolyRequestError("No session cookie received")
        except aiohttp.ClientError as err:
            raise GrolyRequestError(f"Login failed: {err}") from err
        except asyncio.TimeoutError as err:
            raise GrolyRequestError(f"Login timeout: {err}") from err

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        """Fetch data from Groly."""
        if not self.session_id:
            await self._async_setup()

        lists_url = f"{self.url}{API_LISTS}"
        cookies = {"session": self.session_id} if self.session_id else {}
        try:
            async with async_timeout.timeout(10):
                async with self.session.get(lists_url, cookies=cookies) as resp:
                    if resp.status == 401:
                        _LOGGER.warning("Session expired, re-authenticating")
                        await self._async_setup()
                        cookies = {"session": self.session_id}
                        async with self.session.get(lists_url, cookies=cookies) as resp2:
                            if resp2.status == 401:
                                raise GrolyAuthenticationError
                            resp2.raise_for_status()
                            lists_data = await resp2.json()
                    else:
                        resp.raise_for_status()
                        lists_data = await resp.json()
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise UpdateFailed(f"Error communicating with API: {err}") from err

        lists_dict: dict[str, dict[str, Any]] = {}
        for groly_list in lists_data.get("lists", []):
            list_id = groly_list["id"]
            lists_dict[list_id] = {
                "name": groly_list["name"],
                "description": groly_list.get("description"),
                "icon_id": groly_list.get("iconId"),
                "is_owner": bool(groly_list.get("isOwner", 0)),
                "open_count": groly_list.get("openCount", 0),
                "member_count": groly_list.get("memberCount", 0),
                "items": [],
            }

        for list_id, list_data in lists_dict.items():
            items_url = f"{self.url}{API_LIST_ITEMS.format(list_id=list_id)}"
            cookies = {"session": self.session_id} if self.session_id else {}
            try:
                async with async_timeout.timeout(10):
                    async with self.session.get(items_url, cookies=cookies) as resp:
                        if resp.status == 401:
                            _LOGGER.warning("Session expired during item fetch")
                            await self._async_setup()
                            cookies = {"session": self.session_id}
                            async with self.session.get(items_url, cookies=cookies) as resp2:
                                resp2.raise_for_status()
                                items_data = await resp2.json()
                        else:
                            resp.raise_for_status()
                            items_data = await resp.json()
            except (aiohttp.ClientError, asyncio.TimeoutError) as err:
                raise UpdateFailed(f"Error fetching items for list {list_id}: {err}") from err

            todo_items = []
            for item in items_data:
                todo_items.append({
                    "uid": item["id"],
                    "summary": item["name"],
                    "description": item.get("quantityInfo"),
                    "status": "completed" if item.get("isChecked") else "needs_action",
                })
            list_data["items"] = todo_items

        self.lists = lists_dict
        return self.lists
