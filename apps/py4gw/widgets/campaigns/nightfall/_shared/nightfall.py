"""Steps for levelling a new Nightfall character."""

from __future__ import annotations

from collections.abc import Callable

from py4gw.engine.basics.BehaviorTree import BehaviorTree
from py4gw.engine.bot_building.botting_tree.steps import wrappers as BT
from py4gw.engine.bot_building.steps.behaviour_trees.BehaviourTrees import BT as RoutinesBT
from py4gw.engine.game.Agent import Agent
from py4gw.engine.game.Map import Map
from py4gw.engine.game.Player import Player
from py4gw.engine.game_data.game_data_enums import EXPERIENCE_PROGRESSION
from py4gw.engine.systems.game_checks.Agents import Agents as RoutinesAgents

KAINENG_CENTER = 194
NEHDUKAH_ENC_STRING = "\\x8101\\x246C\\xFDB5\\xB6AD\\x56AB"
GUNNARS_HOLD = 644
ROUTINE_NAME = "NightfallLevelerSequence"
KAMADAN = 449
SUNSPEAR_GREAT_HALL = 431
PLAINS_OF_JARIN = 430
CHAMPIONS_DAWN = 479
JOKANUR_DIGGINGS = 491
CONSULATE_DOCKS = 493
GTOB = 248
CHAHBEK_VILLAGE = 544
ICE_CLIFF_CHASMS = 499
NORRHART_DOMAINS = 548
EOTN_OUTPOST = 642
BOREAL_STATION = 675
THE_MARKETPLACE = 240
SEITUNG_HARBOR = 250
SHINJEA_MONASTERY = 242
TSUMEI_VILLAGE = 249
MINISTER_CHO = 214
LIONS_ARCH = 55
CLIFFS_OF_DOHJOK = 432
THE_ASTRELARIUM = 502
FAHRANUR_THE_FIRST_CITY = 481
CHAHBEK_VILLAGE_MISSION_MAP = 456
NORTH_KRYTA_PROVINCE = 58
DALESSIO_SEABOARD = 15
THE_BLACK_CURTAIN = 18
GWEN_ENC_STRING = "\\x8102\\x11AF"
SCRYING_POOL_ENC_STRING = "\\x8102\\x229B\\xEC49\\xC39A\\x7C4C"
OGDEN_ENC_STRING = "\\x8102\\x0656"
VEKK_ENC_STRING = "\\x8102\\x064F"
# HeroID.MOX — M.O.X., the Dervish golem hero (EotN), Hero_enums.py
MOX_HERO_ID = 16
# Fahranur: The First City
FAHRANUR = 481
# Map IDs along the ToTA path (mirrors classic comments)
NORTH_KRYTA = 58
DALESSIO_SEABOARD_OUTPOST = 15
BLACK_CURTAIN = 18


def profession_name() -> str:
    primary, _ = Agent.GetProfessionNames(Player.GetAgentID())
    return str(primary or "Warrior")


def player_level() -> int:
    return int(Agent.GetLevel(Player.GetAgentID()) or 1)


def skillbar_template_for(profession: str, level: int) -> str:
    """Mirrors the classic EquipSkillBar() level-switch tables."""
    if profession == "Dervish":
        if level == 2:
            return "OgChkSj4V6KAGw/X7LCe8C"
        if level in (3, 4, 5):
            return "OgCjkOrCbMiXp74dADAAAAABAA"
        return "OgGjkyrDLTiXSX7gDYPXfXjbYcA"
    if profession == "Paragon":
        if level in (2, 3):
            return "OQCjUOmBqMw4HMQuCHjBAYcBAA"
        if level == 4:
            return "OQCjUWmCaNw4HMQuCDAAAYcBAA"
        if level == 5:
            return "OQGkUemyZgKEM2DmDGQ2VBQoAAGH"
        return "OQGjUymDKTwYPYOYAZLYXFAhYcA"
    if profession == "Elementalist":
        if level in (2, 3):
            return "OgBDozGsAGTrwFbNAAIA"
        if level in (4, 5):
            return "OgBDo2OMNGDahwoYYNAAAAMO"
        return "OgVDErwsN0COwFAoeTzzgVMO"
    if profession == "Monk":
        if level == 2:
            return "OwAU0C38CYEZEltkf5cmAImA"
        if level in (3, 4, 5):
            return "OwAU0CH9CoEtElZkf5EAAImA"
        return "OwUEEqwD6ywBuA308cPAKgSiJA"
    if profession == "Warrior":
        if level in (2, 3, 4, 5):
            return "OQARErprIUAABAuCGHAAAA"
        return "OQojExVTKTdFCF/XDYcFBA7gYcA"
    if profession == "Necromancer":
        if level == 2:
            return "OABDQRJWAplpAAAAAAAA"
        if level in (3, 4):
            return "OABDQTNmMphMRboK8IAAAAMO"
        if level == 5:
            return "OAVDIXN2McgqwFAo2DgCCAMO"
        return "OAVEEqwFZ3wBqCXAgaPAKknx4A"
    if profession == "Mesmer":
        if level == 2:
            return "OQBDAhITAoohAAAAAAAA"
        if level in (3, 4):
            return "OQBDAhgTAooBHEBFAAIA"
        if level == 5:
            return "OQBDAhgTMogLAHgIAF6BAVBA"
        return "OQBEAaYCP2gCuAcg8MUoHAUx4A"
    # Ranger
    if level == 2:
        return "OgATcDskjQx+WAAAAAAAAAA"
    if level == 3:
        return "OgATcDsknQx++4xGAAAACAA"
    if level == 4:
        return "OgAScLsMAAfzxZ5gxBAAABA"
    if level == 5:
        return "OgESIpLNdFfDUBAAA4KXFMO"
    return "OgETI5LjHqrw3AqYHkqQvC1AjDA"


def EquipSkillBar() -> BehaviorTree:
    """Loads the level-appropriate skillbar for the current profession."""

    def _resolve(_node: BehaviorTree.Node) -> BehaviorTree:
        template = skillbar_template_for(profession_name(), player_level())
        return BT.LoadSkillbar(template=template, log=False)

    return BT.Subtree(
        name="Equip Skill Bar",
        subtree_fn=_resolve,
    )


def EquipWeapon() -> BehaviorTree:
    """Mirrors the classic Equip_Weapon() generator (starter weapons)."""
    return BT.GetNodeByProfession(
        DervishNode=BT.EquipItemByModelID(15591, log=True),
        ParagonNode=BT.EquipItemByModelID(15593, log=True),
        ElementalistNode=BT.EquipItemByModelID(2742, log=True),
        MesmerNode=BT.EquipItemByModelID(2652, log=True),
        NecromancerNode=BT.EquipItemByModelID(2694, log=True),
        RangerNode=BT.EquipItemByModelID(477, log=True),
        WarriorNode=BT.EquipItemByModelID(2982, log=True),
        MonkNode=BT.EquipItemByModelID(2787, log=True),
    )


def AddHenchmenFC() -> BehaviorTree:
    """Mirrors the classic AddHenchmenFC() (map/party-size henchman list)."""

    def _resolve(_node: BehaviorTree.Node) -> BehaviorTree:
        party_size = Map.GetMaxPartySize()
        henchman_list: list[int] = []
        if party_size <= 4:
            henchman_list.extend([1, 5, 2])
        elif Map.GetMapID() == Map.GetMapIDByName("Seitung Harbor"):
            henchman_list.extend([2, 3, 1, 4, 5])
        elif Map.GetMapID() == Map.GetMapIDByName("The Marketplace"):
            henchman_list.extend([6, 9, 5, 1, 4, 7, 3])
        elif Map.GetMapID() == 213:  # zen_daijun_map_id
            henchman_list.extend([3, 1, 6, 8, 5])
        elif Map.GetMapID() == 194:  # kaineng_map_id
            henchman_list.extend([2, 10, 4, 8, 7, 9, 12])
        elif Map.GetMapID() == Map.GetMapIDByName("Boreal Station"):
            henchman_list.extend([7, 9, 2, 3, 4, 6, 5])
        else:
            henchman_list.extend([2, 3, 5, 6, 7, 9, 10])

        return RoutinesBT.Party.LoadParty(
            hero_ids=[],
            henchman_ids=henchman_list,
            log=True,
        )

    return BT.Subtree(
        name="Add Henchmen FC",
        subtree_fn=_resolve,
    )


def AddHenchmenLA() -> BehaviorTree:
    """Mirrors the classic AddHenchmenLA() (Lion's Arch henchmen)."""

    def _resolve(_node: BehaviorTree.Node) -> BehaviorTree:
        party_size = Map.GetMaxPartySize()
        henchman_list: list[int] = []
        if party_size <= 4:
            henchman_list.extend([2, 3, 1])
        elif Map.GetMapID() == Map.GetMapIDByName("Lions Arch"):
            henchman_list.extend([7, 2, 5, 3, 1])
        elif Map.GetMapID() == Map.GetMapIDByName("Ascalon City"):
            henchman_list.extend([2, 3, 1])
        else:
            henchman_list.extend([2, 8, 6, 7, 3, 5, 1])

        return RoutinesBT.Party.LoadParty(
            hero_ids=[],
            henchman_ids=henchman_list,
            log=True,
        )

    return BT.Subtree(
        name="Add Henchmen LA",
        subtree_fn=_resolve,
    )


# Total-XP thresholds sourced from the owning game-data table (matches
# https://wiki.guildwars.com/wiki/Experience). The farm loop gates on raw
# total XP (not the displayed level) per design.
def total_xp_for_level(level: int) -> int:
    """Return the accumulated XP required to reach `level`."""
    for entry_level, total_xp, _xp_to_next in EXPERIENCE_PROGRESSION:
        if entry_level == level:
            return total_xp
    raise ValueError(f"Level {level} not present in EXPERIENCE_PROGRESSION")


def clear_target() -> BehaviorTree.Node:
    """Classic Hog Hunt 'Player.ChangeTarget(0)' target reset."""

    def _action() -> BehaviorTree.NodeState:
        Player.ChangeTarget(0)
        return BehaviorTree.NodeState.SUCCESS

    return BehaviorTree.ActionNode(name="Clear Target", action_fn=_action)


def SkipTutorial() -> BehaviorTree:
    """Mirror of classic Skip_Tutorial()."""
    return BT.Sequence(
        name="Skip Tutorial",
        children=[
            BT.MoveAndDialog((10289, 6405), 0x82A501, log=True),
            BT.LeaveGH(),
            BT.WaitForMapLoad(map_id=544),
        ],
    )

# Model ids: head, chest, gloves, pants, boots.
STARTER_WEAPON = {
    "Dervish": 15591,  # scythe
    "Elementalist": 2742,  # rod
    "Mesmer": 2652,  # cane
    "Monk": 2787,  # holy rod
    "Necromancer": 2694,  # truncheon
    "Paragon": 15593,  # spear
    "Ranger": 477,  # bow
    "Warrior": 2982,  # sword
}
STARTER_ARMOR: dict[str, list[int]] = {
    "Dervish": [15712, 15710, 15711, 15713, 15709],
    "Paragon": [15717, 15715, 15716, 15718, 15714],
    "Warrior": [15702, 15700, 15701, 15703, 15699],
    "Ranger": [15707, 15705, 15706, 15708, 15704],
    "Monk": [15697, 15695, 15696, 15698, 15694],
    "Elementalist": [15692, 15690, 15691, 15693, 15689],
    "Mesmer": [15682, 15680, 15681, 15683, 15679],
    "Necromancer": [15687, 15685, 15686, 15688, 15684],
}
USELESS_ITEMS: list[int] = [
    17081,  # Battle Commendation
    477, 2787, 2652, 2694, 2982, 2742, 15591, 15593,  # starter weapons
    18901,  # Monk 1st Staff
    16227,  # 1st Scythe (Warrior/Dervish)
    30853,  # MOX Manual
]


def wait_for_npc_quest(model_or_enc_str: int | str, timeout_ms: int = 90000) -> BehaviorTree:
    """Wait until the NPC matching a model id / enc string shows a quest marker.

    Replaces blind post-combat waits: Hog Hunt's marker only appears once the
    area's hostiles have spawned, so poll the NPC's has_quest flag instead of
    sleeping a fixed duration.
    """

    def _npc_has_quest() -> BehaviorTree.NodeState:
        npc_id = int(RoutinesAgents.GetAgentIDByModelOrEncStr(model_or_enc_str) or 0)
        if npc_id != 0 and Agent.HasQuest(npc_id):
            return BehaviorTree.NodeState.SUCCESS
        return BehaviorTree.NodeState.RUNNING

    return BehaviorTree(
        BehaviorTree.WaitUntilNode(
            name=f"Wait For NPC Quest ({model_or_enc_str})",
            condition_fn=_npc_has_quest,
            throttle_interval_ms=150,
            timeout_ms=timeout_ms,
        )
    )


def hog_hunt(
    prepare_for_battle: Callable[..., BehaviorTree], configure_aggressive: Callable[[], BehaviorTree]
) -> BehaviorTree:
    """Mirror of classic Hog_Hunt().

    The classic's interact_Nehdukah managed coroutine (interact by enc string,
    poll for dialog buttons, send 0x828D01) maps onto: wait for Nehdukah's
    quest marker, then target, interact, and only send the dialog id after the
    dialog window has had time to open.
    """
    return BT.Sequence(
        name="Quest: Hog Hunt",
        children=[
            BT.Travel(target_map_id=SUNSPEAR_GREAT_HALL, random_travel=True,
                      log=True),
            prepare_for_battle(hero_list=[], henchman_list=[1, 3, 4]),
            BT.MoveAndExitMap(pos=(-3172, 3271), target_map_id=PLAINS_OF_JARIN, log=True),
            configure_aggressive(),
            BT.MoveAndKill(pos=(-1840.23, 2432.96)),
            BT.MoveAndDialog((-1297.00, 3229.00), 0x85, log=True),  # Insect bounty
            clear_target(),
            BT.VanquishNode(steps=[(-269.29, 1981.00), (-1894.08, 2403.29)]),
            wait_for_npc_quest(NEHDUKAH_ENC_STRING),
            BT.TargetAgentByModelIDAndInteract(NEHDUKAH_ENC_STRING, log=True),
            BT.Wait(duration_ms=1000),  # Let the dialog window open before sending.
            BT.SendDialog(0x828D01, log=True),  # Accept quest
            BT.VanquishNode(steps=[(-6038.05, 2229.41), (-10117.84, 3935.15), (-12969.55, 9102.46)]),
            BT.WaitUntilOnCombat(),
            BT.MoveAndKill(pos=(-12743.11, 8789.06)),  # 2nd spawn wave
            BT.VanquishNode(steps=[(-8175.91, 7331.07), (-6762.51, 2301.88), (-149.15, 1838.02), (-1158.39, 1917.86)]),
            wait_for_npc_quest(NEHDUKAH_ENC_STRING),
            BT.TargetAgentByModelIDAndInteract(NEHDUKAH_ENC_STRING, log=True),
            BT.Wait(duration_ms=1000),  # Let the dialog window open before sending.
            BT.SendDialog(0x828D07, log=True),  # Complete quest
            BT.Travel(target_map_id=SUNSPEAR_GREAT_HALL, random_travel=True,
                      log=True),
        ],
    )
