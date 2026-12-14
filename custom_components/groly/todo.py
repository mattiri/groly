"""Todo platform for the Groly integration."""

from __future__ import annotations

import logging
import asyncio
from typing import Any

import aiohttp
import async_timeout

from homeassistant.components.todo import (
    TodoItem,
    TodoItemStatus,
    TodoListEntity,
    TodoListEntityFeature,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import API_ITEM, API_LIST_ITEMS, DOMAIN
from .coordinator import GrolyConfigEntry

_LOGGER = logging.getLogger(__name__)

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: GrolyConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the todo platform from a config entry."""
    coordinator = config_entry.runtime_data
    lists_added: set[str] = set()

    @callback
    def add_entities() -> None:
        """Add or remove todo list entities."""
        nonlocal lists_added
        if new_lists := set(coordinator.lists.keys()) - lists_added:
            async_add_entities(
                GrolyTodoListEntity(coordinator, list_id)
                for list_id in new_lists
            )
            lists_added |= new_lists

    coordinator.async_add_listener(add_entities)
    add_entities()


class GrolyTodoListEntity(TodoListEntity):
    """A To-do List representation of a Groly shopping list."""

    _attr_supported_features = (
        TodoListEntityFeature.CREATE_TODO_ITEM
        | TodoListEntityFeature.UPDATE_TODO_ITEM
        | TodoListEntityFeature.DELETE_TODO_ITEM
        | TodoListEntityFeature.SET_DESCRIPTION_ON_ITEM
    )

    def __init__(self, coordinator: Any, list_id: str) -> None:
        """Initialize the entity."""
        self.coordinator = coordinator
        self._list_id = list_id
        self._attr_unique_id = f"{coordinator.config_entry.unique_id}_{list_id}"
        self._attr_icon = "mdi:shopping"

    @property
    def list_data(self) -> dict[str, Any]:
        """Return the list data."""
        return self.coordinator.lists.get(self._list_id, {})

    @property
    def name(self) -> str:
        """Return the name of the todo list."""
        return self.list_data.get("name") or "Groly"

    @property
    def todo_items(self) -> list[TodoItem]:
        """Return the todo items."""
        items = self.list_data.get("items", [])
        return [
            TodoItem(
                uid=item["uid"],
                summary=item["summary"],
                description=item.get("description"),
                status=TodoItemStatus.COMPLETED if item["status"] == "completed" else TodoItemStatus.NEEDS_ACTION,
            )
            for item in items
        ]

    async def async_create_todo_item(self, item: TodoItem) -> None:
        """Add an item to the To-do list."""
        url = f"{self.coordinator.url}{API_LIST_ITEMS.format(list_id=self._list_id)}"
        cookies = {"session": self.coordinator.session_id} if self.coordinator.session_id else {}
        payload = {
            "name": item.summary or "",
            "quantityInfo": item.description or "",
            "id": item.uid,
        }
        try:
            async with async_timeout.timeout(10):
                async with self.coordinator.session.post(url, json=payload, cookies=cookies) as resp:
                    if resp.status == 401:
                        await self.coordinator._async_setup()
                        cookies = {"session": self.coordinator.session_id}
                        async with self.coordinator.session.post(url, json=payload, cookies=cookies) as resp2:
                            resp2.raise_for_status()
                    else:
                        resp.raise_for_status()
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise HomeAssistantError(f"Failed to create item: {err}") from err
        await self.coordinator.async_refresh()

    async def async_update_todo_item(self, item: TodoItem) -> None:
        """Update an item in the To-do list."""
        if not item.uid:
            raise HomeAssistantError("Item uid is required")

        current_item = None
        for it in self.list_data.get("items", []):
            if it["uid"] == item.uid:
                current_item = it
                break

        if not current_item:
            raise HomeAssistantError(f"Item {item.uid} not found")

        if item.summary != current_item["summary"]:
            await self._delete_item(item.uid)
            await self.async_create_todo_item(item)
            return

        url = f"{self.coordinator.url}{API_ITEM.format(item_id=current_item['uid'])}"
        cookies = {"session": self.coordinator.session_id} if self.coordinator.session_id else {}
        payload = {
            "name": item.summary or "",
            "quantityInfo": item.description or "",
            "isChecked": item.status == TodoItemStatus.COMPLETED,
        }
        try:
            async with async_timeout.timeout(10):
                async with self.coordinator.session.put(url, json=payload, cookies=cookies) as resp:
                    if resp.status == 401:
                        await self.coordinator._async_setup()
                        cookies = {"session": self.coordinator.session_id}
                        async with self.coordinator.session.put(url, json=payload, cookies=cookies) as resp2:
                            resp2.raise_for_status()
                    else:
                        resp.raise_for_status()
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise HomeAssistantError(f"Failed to update item: {err}") from err
        await self.coordinator.async_refresh()

    async def async_delete_todo_items(self, uids: list[str]) -> None:
        """Delete items from the To-do list."""
        for uid in uids:
            await self._delete_item(uid)
        await self.coordinator.async_refresh()

    async def _delete_item(self, uid: str) -> None:
        """Delete a single item."""
        url = f"{self.coordinator.url}{API_ITEM.format(item_id=uid)}"
        cookies = {"session": self.coordinator.session_id} if self.coordinator.session_id else {}
        try:
            async with async_timeout.timeout(10):
                async with self.coordinator.session.delete(url, cookies=cookies) as resp:
                    if resp.status == 401:
                        await self.coordinator._async_setup()
                        cookies = {"session": self.coordinator.session_id}
                        async with self.coordinator.session.delete(url, cookies=cookies) as resp2:
                            resp2.raise_for_status()
                    else:
                        resp.raise_for_status()
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise HomeAssistantError(f"Failed to delete item: {err}") from err
