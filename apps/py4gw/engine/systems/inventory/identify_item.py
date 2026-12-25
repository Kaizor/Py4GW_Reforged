"""Identify one item and wait until the game confirms it."""

from __future__ import annotations

import time

from py4gw.engine.basics.BehaviorTree import BehaviorTree
from py4gw.engine.game.Inventory import Inventory
from py4gw.engine.game.Item import Item


def identify_item_node(
    item_id: int, id_kit_id: int | None = None, timeout_ms: int = 2000, aftercast_ms: int = 0
) -> BehaviorTree.ActionNode:
    """Bots use it as ``BT.Items.IdentifyItem``, which describes the options."""
    state = {"fired_at": 0.0}

    def _identified_or_gone() -> bool:
        instance = Item.item_instance(item_id) if item_id > 0 else None
        if instance is None or int(instance.item_id) <= 0 or not instance.is_inventory_item:
            return True
        return bool(instance.is_identified)

    def _kit() -> int:
        kit_id = int(id_kit_id or 0)
        if kit_id > 0 and Item.Usage.IsIDKit(kit_id) and int(Item.Usage.GetUses(kit_id)) > 0:
            return kit_id
        return int(Inventory.GetFirstIDKit() or 0)

    def _identify(node: BehaviorTree.Node) -> BehaviorTree.NodeState:
        if _identified_or_gone():
            state["fired_at"] = 0.0
            return BehaviorTree.NodeState.SUCCESS
        now = time.monotonic()
        if not state["fired_at"]:
            kit_id = _kit()
            if kit_id <= 0:
                return BehaviorTree.NodeState.FAILURE
            Inventory.IdentifyItem(item_id, kit_id)
            state["fired_at"] = now
            return BehaviorTree.NodeState.RUNNING
        if (now - state["fired_at"]) * 1000 >= timeout_ms:
            state["fired_at"] = 0.0
            return BehaviorTree.NodeState.FAILURE
        return BehaviorTree.NodeState.RUNNING

    return BehaviorTree.ActionNode(name="Items.IdentifyItem", action_fn=_identify, aftercast_ms=aftercast_ms)
