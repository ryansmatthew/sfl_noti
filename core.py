import copy
import os

import requests
from dotenv import load_dotenv

from constants import (
    COOKING_BUILDINGS,
    CROPS_TIMES,
    DEFAULT_CATEGORY_FILTERS,
    DEFAULT_HONEY_PRODUCTION_TIME,
    EIGHT_HOURS_MS,
    EXPIRY_COOLDOWNS,
    FLOWERS_TIMES,
    FRUITS_TIMES,
    GREENHOUSE_TIMES,
    GROUPING_TOLERANCE_MINUTES,
    HOUR_TO_MS,
    MINUTE_TO_MS,
    MUSHROOMS_TIMES,
    NOTIFICATION_LOOKAHEAD_HOURS,
    POWER_COOLDOWN_TIMES,
    RESOURCE_RECOVERY_TIMES,
    SOCIAL_PROJECT_LIMITS,
    TEN_HOURS_MS,
)
from utils import (
    get_daily_bud_box_type,
    get_first_monday_start_for_timestamp,
    get_magic_mushroom_time_seconds,
    get_next_daily_reset_ms,
    get_next_first_monday,
    get_today_start_ms,
    normalize_ts,
    now_ms,
)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


def get_item_emoji(item_type, category, group_data=None):
    emojis = {
        "Tree": "🌳",
        "Stone": "🪨",
        "Iron": "⚒️",
        "Gold": "⚜️",
        "Crimstone": "♦️",
        "Sunstone": "🏵️",
        "Oil": "🛢️",
        "Sunflower": "🌻",
        "Potato": "🥔",
        "Pumpkin": "🎃",
        "Carrot": "🥕",
        "Corn": "🌽",
        "Wheat": "🌾",
        "Cabbage": "🥬",
        "Broccoli": "🥦",
        "Tomato": "🍅",
        "Apple": "🍎",
        "Banana": "🍌",
        "Orange": "🍊",
        "Lemon": "🍋",
        "Blueberry": "🫐",
        "Chicken": "🐔",
        "Cow": "🐄",
        "Sheep": "🐑",
        "Rice": "🌾",
        "Olive": "🫒",
        "Grape": "🍇",
        "Beehive": "🍯",
        "Lava Pit": "🔥",
        "Mushroom": "🍄",
        "Magic Mushroom": "🍄‍🟫",
        "VIP Chest": "💎",
        "Daily Rewards": "🎁",
    }
    if category == "pet" and group_data:
        return "🐶" if group_data.get("isNFT") else "🐱"
    if category == "flower":
        return "🌸"
    if category == "crafting":
        return "🔨"
    if category == "cooking":
        return "🍳"
    if category == "composter":
        return "♻️"
    if category == "crab_trap":
        return "🦀"
    if category == "bud_box":
        return "👽"
    if category == "crop_machine":
        return emojis.get(item_type, "🚜")
    if category == "power":
        return "⚡"
    if category == "boosts":
        return "⛩️"
    if category == "floating_island":
        return "🏝️"
    return emojis.get(item_type, "🌱")


def time_remaining_seconds(planted_at, item_name, item_type, current_time):
    if item_type == "resource":
        harvest_seconds = RESOURCE_RECOVERY_TIMES.get(item_name)
    elif item_type == "crop":
        harvest_seconds = CROPS_TIMES.get(item_name, {}).get("harvestSeconds")
    elif item_type == "fruit":
        harvest_seconds = FRUITS_TIMES.get(item_name, {}).get("plantSeconds")
    elif item_type == "greenhouse":
        harvest_seconds = GREENHOUSE_TIMES.get(item_name, {}).get("harvestSeconds")
    elif item_type == "flower":
        harvest_seconds = FLOWERS_TIMES.get(item_name)
    elif item_type == "mushroom":
        harvest_seconds = MUSHROOMS_TIMES.get(item_name)
    else:
        harvest_seconds = None
    if not harvest_seconds:
        return 0
    planted_at_ms = normalize_ts(planted_at) or 0
    return ((planted_at_ms + harvest_seconds * 1000) - current_time) / 1000


def calculate_animal_times(item_data, current_time):
    awake_at_ms = normalize_ts(item_data.get("awakeAt")) or 0
    asleep_at_ms = normalize_ts(item_data.get("asleepAt")) or 0
    loved_at_ms = normalize_ts(item_data.get("lovedAt"))
    wake_time_remaining = (awake_at_ms - current_time) / 1000
    love_time_remaining = None
    if current_time < awake_at_ms:
        sleep_cycle_duration = awake_at_ms - asleep_at_ms
        love_period_duration = sleep_cycle_duration / 3
        first_love_available_at = asleep_at_ms + love_period_duration
        if loved_at_ms:
            next_love_available_at = loved_at_ms + love_period_duration
            actual_love_available_at = max(first_love_available_at, next_love_available_at)
            love_time_remaining = (actual_love_available_at - current_time) / 1000
        else:
            love_time_remaining = (first_love_available_at - current_time) / 1000
    return {"isAnimal": True, "wakeTime": wake_time_remaining, "loveTime": love_time_remaining}


def get_time_remaining(item_data, current_time):
    category = item_data.get("category")
    if category in {"daily", "bud_box"}:
        if not item_data.get("isCollected"):
            return -(current_time - get_today_start_ms(current_time)) / 1000
        return ((normalize_ts(item_data.get("nextResetAt")) or 0) - current_time) / 1000
    if category == "pet" and item_data.get("action") == "caress":
        return ((normalize_ts(item_data.get("napFinishedAt")) or 0) - current_time) / 1000
    if category == "pet" and item_data.get("action") == "feed":
        fed_at_ms = normalize_ts(item_data.get("fedAt"))
        if not fed_at_ms:
            return -1000
        today_start_ms = get_today_start_ms(current_time)
        if fed_at_ms >= today_start_ms:
            return ((today_start_ms + 24 * 60 * 60 * 1000) - current_time) / 1000
        return -(current_time - today_start_ms) / 1000
    if category == "animal" and item_data.get("awakeAt") and item_data.get("asleepAt"):
        return calculate_animal_times(item_data, current_time)
    if category == "power" and item_data.get("nextAvailableAt"):
        return ((normalize_ts(item_data.get("nextAvailableAt")) or 0) - current_time) / 1000
    if category == "boosts" and item_data.get("readyAt"):
        return ((normalize_ts(item_data.get("readyAt")) or 0) - current_time) / 1000
    if category in {"beehive", "crafting", "cooking", "composter", "crop_machine", "crab_trap", "lava_pit"} and item_data.get("readyAt"):
        return ((normalize_ts(item_data.get("readyAt")) or 0) - current_time) / 1000
    if category == "floating_island" and item_data.get("startAt") and item_data.get("endAt"):
        return (item_data["startAt"] - current_time) / 1000 if current_time < item_data["startAt"] else -1
    if category == "mushroom" and item_data.get("harvestSeconds"):
        harvest_time = (normalize_ts(item_data.get("plantedAt")) or 0) + item_data["harvestSeconds"] * 1000
        return (harvest_time - current_time) / 1000
    if category == "vip_chest":
        available_at = normalize_ts(item_data.get("availableAt")) or 0
        available_until = normalize_ts(item_data.get("availableUntil")) or (available_at + 24 * 60 * 60 * 1000)
        opened_at = normalize_ts(item_data.get("openedAt")) or 0
        next_reset_at = normalize_ts(item_data.get("nextResetAt")) or 0
        if current_time >= available_at and current_time < available_until:
            if opened_at and opened_at >= available_at:
                return (next_reset_at - current_time) / 1000
            return -1000
        if current_time < available_at:
            return (available_at - current_time) / 1000
        return (next_reset_at - current_time) / 1000
    return time_remaining_seconds(item_data.get("plantedAt"), item_data.get("name") or item_data.get("type"), category or "resource", current_time)


def group_by_ready_time_window(items, tolerance_minutes=GROUPING_TOLERANCE_MINUTES):
    items = sorted(items, key=lambda item: item["readyTime"])
    tolerance = tolerance_minutes * MINUTE_TO_MS
    groups = []
    for item in items:
        for group in groups:
            if abs(item["readyTime"] - group["referenceTime"]) <= tolerance:
                group["items"].append(item)
                break
        else:
            groups.append({"referenceTime": item["readyTime"], "items": [item]})
    return groups


def create_notification_body(group):
    unique_items = {}
    for item in group["items"]:
        key = item["name"]
        if item["category"] == "pet" and item.get("action"):
            key = "Pet_feed" if item["action"] == "feed" else "Pet_caress"
        if key not in unique_items:
            pet_label = ""
            if item["category"] == "pet":
                pet_label = " 🍖" if item.get("action") == "feed" else " 💕"
            unique_items[key] = {
                "name": f"Pet{pet_label}" if item["category"] == "pet" else item["name"],
                "emoji": item["emoji"],
                "count": item.get("count", 1),
                "hasReward": item.get("hasReward", False),
                "hasSwarm": item.get("hasSwarm", False),
            }
        else:
            unique_items[key]["count"] += item.get("count", 1)
            unique_items[key]["hasReward"] = unique_items[key]["hasReward"] or item.get("hasReward", False)
            unique_items[key]["hasSwarm"] = unique_items[key]["hasSwarm"] or item.get("hasSwarm", False)
    values = list(unique_items.values())
    if len(values) == 1:
        item = values[0]
        indicators = (" 🎁" if item["hasReward"] else "") + (" 🐝" if item["hasSwarm"] else "")
        count_text = f" x{item['count']}" if item["count"] > 1 else ""
        return f"{item['name']} is ready {item['emoji']}{count_text}{indicators}"
    return ", ".join(
        f"{item['name']}{' x' + str(item['count']) if item['count'] > 1 else ''} {item['emoji']}{' 🎁' if item['hasReward'] else ''}{' 🐝' if item['hasSwarm'] else ''}"
        for item in values
    )


class SFLClient:
    def __init__(self):
        self.farm_id = os.getenv("FARM_ID", "").strip()
        self.api_key = os.getenv("API_KEY", "").strip()
        self.category_filters = copy.deepcopy(DEFAULT_CATEGORY_FILTERS)

    def fetch_api_data(self):
        if not self.farm_id or not self.api_key:
            raise RuntimeError("Missing FARM_ID or API_KEY in .env")
        response = requests.get(
            f"https://api.sunflower-land.com/community/farms/{self.farm_id}",
            headers={"x-api-key": self.api_key},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()

    def check_daily_reset(self, all_items, item_name, last_collected_at):
        today_start_utc = get_today_start_ms()
        if last_collected_at and last_collected_at >= today_start_utc:
            all_items[item_name] = {
                "nextResetAt": get_next_daily_reset_ms(),
                "category": "daily",
                "type": item_name,
                "name": item_name,
                "isCollected": True,
                "amount": 0,
            }
        else:
            all_items[item_name] = {
                "nextResetAt": now_ms() - 1000,
                "category": "daily",
                "type": item_name,
                "name": item_name,
                "isCollected": False,
                "amount": 0,
            }

    def load_items(self):
        api_data = self.fetch_api_data()
        farm = api_data.get("farm", {})
        all_items = {}

        resource_types = {
            "trees": {"name": "Tree", "key": "wood", "timestamp": "choppedAt", "filter": "tree"},
            "stones": {"name": "Stone", "key": "stone", "timestamp": "minedAt", "filter": "stone"},
            "iron": {"name": "Iron", "key": "stone", "timestamp": "minedAt", "filter": "iron"},
            "gold": {"name": "Gold", "key": "stone", "timestamp": "minedAt", "filter": "gold"},
            "crimstones": {"name": "Crimstone", "key": "stone", "timestamp": "minedAt", "filter": "crimstone"},
            "sunstones": {"name": "Sunstone", "key": "stone", "timestamp": "minedAt", "filter": "sunstone"},
            "oilReserves": {"name": "Oil", "key": "oil", "timestamp": "drilledAt", "filter": "oil"},
        }
        for resource_type, config in resource_types.items():
            if not (self.category_filters["resource"] or self.category_filters[config["filter"]]):
                continue
            for resource_id, resource_info in farm.get(resource_type, {}).items():
                resource = resource_info.get(config["key"])
                if resource and resource.get(config["timestamp"]):
                    all_items[f"{config['name']} {resource_id}"] = {
                        "plantedAt": resource[config["timestamp"]],
                        "type": config["name"],
                        "name": config["name"],
                        "category": "resource",
                        "amount": resource.get("amount", 0),
                        "hasReward": bool(resource.get("reward")),
                    }

        for crop_id, crop_info in farm.get("crops", {}).items():
            crop = crop_info.get("crop", {})
            if crop.get("plantedAt") and crop.get("name"):
                all_items[f"{crop['name']} {crop_id}"] = {
                    "plantedAt": crop["plantedAt"],
                    "type": crop["name"],
                    "name": crop["name"],
                    "category": "crop",
                    "amount": float(crop.get("amount", 0) or 0),
                    "hasReward": bool(crop.get("reward")),
                }

        for patch_id, patch_info in farm.get("fruitPatches", {}).items():
            fruit = patch_info.get("fruit", {})
            timestamp_to_use = fruit.get("harvestedAt") or fruit.get("plantedAt")
            if fruit.get("name") and timestamp_to_use:
                all_items[f"{fruit['name']} {patch_id}"] = {
                    "plantedAt": timestamp_to_use,
                    "type": fruit["name"],
                    "name": fruit["name"],
                    "category": "fruit",
                    "amount": float(fruit.get("amount", 0) or 0),
                    "hasReward": bool(fruit.get("reward")),
                }

        for bed_id, bed_info in farm.get("flowers", {}).get("flowerBeds", {}).items():
            flower = bed_info.get("flower", {})
            if flower.get("plantedAt") and flower.get("name"):
                all_items[f"{flower['name']} {bed_id}"] = {
                    "plantedAt": flower["plantedAt"],
                    "type": flower["name"],
                    "name": flower["name"],
                    "category": "flower",
                    "amount": float(flower.get("amount", 0) or 0),
                    "hasReward": bool(flower.get("reward")),
                }

        for pot_id, pot_info in farm.get("greenhouse", {}).get("pots", {}).items():
            plant = pot_info.get("plant", {})
            if plant.get("plantedAt") and plant.get("name"):
                all_items[f"{plant['name']} Greenhouse {pot_id}"] = {
                    "plantedAt": plant["plantedAt"],
                    "type": plant["name"],
                    "name": plant["name"],
                    "category": "greenhouse",
                    "amount": float(plant.get("amount", 0) or 0),
                }

        for building_type in ["Fire Pit", "Kitchen", "Bakery", "Deli", "Smoothie Shack"]:
            for building in farm.get("buildings", {}).get(building_type, []):
                for craft in building.get("crafting", []) or []:
                    if craft.get("readyAt") and craft.get("name"):
                        key = f"{craft['name']} ({COOKING_BUILDINGS.get(building_type, building_type)})"
                        current = all_items.get(key, {"amount": 0})
                        all_items[key] = {
                            "readyAt": craft["readyAt"],
                            "type": craft["name"],
                            "name": craft["name"],
                            "category": "cooking",
                            "amount": current["amount"] + craft.get("amount", 1),
                        }

        for building in farm.get("buildings", {}).get("Fish Market", []):
            for item in building.get("processing", []) or []:
                if item.get("readyAt") and item.get("name"):
                    key = f"{item['name']} ({COOKING_BUILDINGS['Fish Market']})"
                    current = all_items.get(key, {"amount": 0})
                    all_items[key] = {
                        "readyAt": item["readyAt"],
                        "type": item["name"],
                        "name": item["name"],
                        "category": "cooking",
                        "amount": current["amount"] + 1,
                    }

        crafting_box = farm.get("craftingBox", {})
        for queue_item in crafting_box.get("queue", []) or []:
            if queue_item and queue_item.get("readyAt"):
                item_name = queue_item.get("name") or queue_item.get("collectible") or "Unknown Item"
                key = f"Crafting: {item_name}"
                current = all_items.get(key, {"amount": 0})
                all_items[key] = {
                    "readyAt": queue_item["readyAt"],
                    "type": item_name,
                    "name": item_name,
                    "category": "crafting",
                    "amount": current["amount"] + queue_item.get("amount", 1),
                }

        for composter_type in ["Premium Composter", "Turbo Composter", "Compost Bin"]:
            for composter in farm.get("buildings", {}).get(composter_type, []):
                producing = composter.get("producing")
                if producing and producing.get("readyAt"):
                    items = producing.get("items", {})
                    items_desc = ", ".join(f"{amount} {item}" for item, amount in items.items())
                    all_items[f"{composter_type}: {items_desc}"] = {
                        "readyAt": producing["readyAt"],
                        "type": composter_type,
                        "name": composter_type,
                        "category": "composter",
                        "amount": sum(items.values()),
                    }

        for machine in farm.get("buildings", {}).get("Crop Machine", []):
            for index, entry in enumerate(machine.get("queue", []) or []):
                if entry and entry.get("crop") and entry.get("readyAt"):
                    all_items[f"{entry['crop']} (Crop Machine {machine.get('id', '')} #{index + 1})".strip()] = {
                        "readyAt": normalize_ts(entry["readyAt"]),
                        "type": entry["crop"],
                        "name": entry["crop"],
                        "category": "crop_machine",
                        "amount": entry.get("seeds") or entry.get("amount") or 1,
                    }

        trap_spots = list(farm.get("crabTraps", {}).get("trapSpots", {}).values())
        active_traps = [spot for spot in trap_spots if spot.get("waterTrap", {}).get("readyAt")]
        if active_traps:
            all_items["Crab Trap"] = {
                "readyAt": min(spot["waterTrap"]["readyAt"] for spot in active_traps),
                "type": "Crab Trap",
                "name": "Crab Trap",
                "category": "crab_trap",
                "amount": len(active_traps),
            }

        for pit_id, pit_info in farm.get("lavaPits", {}).items():
            if not pit_info.get("removedAt") and pit_info.get("readyAt"):
                all_items[f"Lava Pit {pit_id}"] = {
                    "readyAt": pit_info["readyAt"],
                    "type": "Lava Pit",
                    "name": "Lava Pit",
                    "category": "lava_pit",
                    "amount": 0,
                }

        for animal_id, info in farm.get("henHouse", {}).get("animals", {}).items():
            if info.get("type") == "Chicken" and info.get("awakeAt") and info.get("asleepAt"):
                all_items[f"Chicken {animal_id}"] = {
                    "awakeAt": info["awakeAt"],
                    "asleepAt": info["asleepAt"],
                    "lovedAt": info.get("lovedAt"),
                    "type": "Chicken",
                    "name": "Chicken",
                    "category": "animal",
                    "hasReward": bool(info.get("reward")),
                }
        for animal_id, info in farm.get("barn", {}).get("animals", {}).items():
            if info.get("type") in {"Cow", "Sheep"} and info.get("awakeAt") and info.get("asleepAt"):
                all_items[f"{info['type']} {animal_id}"] = {
                    "awakeAt": info["awakeAt"],
                    "asleepAt": info["asleepAt"],
                    "lovedAt": info.get("lovedAt"),
                    "type": info["type"],
                    "name": info["type"],
                    "category": "animal",
                    "hasReward": bool(info.get("reward")),
                }

        pet_sources = [farm.get("pets"), farm.get("petHouse", {}).get("pets")]
        for pets in [source for source in pet_sources if source]:
            for pet_id, pet_data in (pets.get("nfts") or {}).items():
                name = pet_data.get("name") or f"Pet #{pet_id}"
                all_items[f"{name} (caress)"] = {
                    "category": "pet",
                    "action": "caress",
                    "isNFT": True,
                    "petName": name,
                    "napFinishedAt": pet_data.get("pettedAt", 0) + 2 * 60 * 60 * 1000,
                }
                all_items[f"{name} (feed)"] = {
                    "category": "pet",
                    "action": "feed",
                    "isNFT": True,
                    "petName": name,
                    "fedAt": pet_data.get("requests", {}).get("fedAt", 0),
                    "neglectDays": 7,
                }
            for pet_name, pet_data in (pets.get("common") or {}).items():
                all_items[f"{pet_name} (caress)"] = {
                    "category": "pet",
                    "action": "caress",
                    "isNFT": False,
                    "petName": pet_name,
                    "napFinishedAt": pet_data.get("pettedAt", 0) + 2 * 60 * 60 * 1000,
                }
                all_items[f"{pet_name} (feed)"] = {
                    "category": "pet",
                    "action": "feed",
                    "isNFT": False,
                    "petName": pet_name,
                    "fedAt": pet_data.get("requests", {}).get("fedAt", 0),
                    "neglectDays": 3,
                }

        if self.category_filters["daily"]:
            self.check_daily_reset(all_items, "Daily Rewards", (((farm.get("dailyRewards") or {}).get("chest") or {}).get("collectedAt")))
            self.check_daily_reset(all_items, "Pirate Chest", (((farm.get("pumpkinPlaza") or {}).get("pirateChest") or {}).get("openedAt")))
            maneki = (farm.get("collectibles", {}) or {}).get("Maneki Neko") or ((farm.get("home", {}) or {}).get("collectibles", {}) or {}).get("Maneki Neko")
            self.check_daily_reset(all_items, "Maneki Neko", maneki[0].get("shakenAt") if isinstance(maneki, list) and maneki else None)

        vip = ((farm.get("pumpkinPlaza") or {}).get("vipChest")) or {}
        current = now_ms()
        first_monday_start = get_first_monday_start_for_timestamp(current)
        first_monday_end = first_monday_start + 24 * 60 * 60 * 1000
        if first_monday_start <= current < first_monday_end:
            available_at = first_monday_start
            available_until = first_monday_end
            next_reset_at = get_next_first_monday(current)
        elif current < first_monday_start:
            available_at = first_monday_start
            available_until = first_monday_end
            next_reset_at = first_monday_start
        else:
            available_at = get_next_first_monday(current)
            available_until = available_at + 24 * 60 * 60 * 1000
            next_reset_at = available_at
        all_items["VIP Chest"] = {
            "category": "vip_chest",
            "type": "VIP Chest",
            "name": "VIP Chest",
            "availableAt": available_at,
            "availableUntil": available_until,
            "openedAt": vip.get("openedAt"),
            "nextResetAt": next_reset_at,
            "amount": 0,
        }

        player_bud_types = [bud_info["type"] for bud_info in (farm.get("buds") or {}).values() if bud_info and bud_info.get("type")]
        today_type = get_daily_bud_box_type(current)
        if today_type in player_bud_types:
            item_name = f"Bud Box: {today_type}"
            self.check_daily_reset(all_items, item_name, (((farm.get("pumpkinPlaza") or {}).get("budBox") or {}).get("openedAt")))
            if all_items.get(item_name, {}).get("isCollected") is False:
                all_items[item_name]["type"] = "Bud Box"
                all_items[item_name]["category"] = "bud_box"
                all_items[item_name]["hasBud"] = True
            else:
                all_items.pop(item_name, None)

        has_lunas_crescent = farm.get("wardrobe", {}).get("Luna's Crescent", 0) > 0
        for power_name, last_used_at in (farm.get("bumpkin", {}).get("previousPowerUseAt") or {}).items():
            if power_name in POWER_COOLDOWN_TIMES:
                cooldown_seconds = POWER_COOLDOWN_TIMES[power_name] * (0.5 if has_lunas_crescent else 1)
                all_items[power_name] = {
                    "usedAt": last_used_at,
                    "nextAvailableAt": int(last_used_at + cooldown_seconds * 1000),
                    "type": power_name,
                    "name": power_name,
                    "category": "power",
                    "amount": 1,
                }

        for source_label, collectibles in [("Farm", farm.get("collectibles")), ("Home", (farm.get("home") or {}).get("collectibles"))]:
            for collectible_name, placed_list in (collectibles or {}).items():
                cooldown_ms = EXPIRY_COOLDOWNS.get(collectible_name)
                if not cooldown_ms or not isinstance(placed_list, list):
                    continue
                for index, placed in enumerate(placed_list):
                    if placed and placed.get("coordinates") and placed.get("createdAt"):
                        created_at = normalize_ts(placed["createdAt"]) or 0
                        expires_at = created_at + cooldown_ms
                        placement_id = placed.get("id") or str(index + 1)
                        all_items[f"{collectible_name} ({source_label} {placement_id})"] = {
                            "createdAt": created_at,
                            "readyAt": expires_at,
                            "expiresAt": expires_at,
                            "type": collectible_name,
                            "name": collectible_name,
                            "category": "boosts",
                            "amount": 1,
                        }

        all_items["__socialProjects"] = (((farm.get("socialFarming") or {}).get("villageProjects")) or {})
        all_items["__trades"] = farm.get("trades") or {}
        all_items["__sickAnimals"] = {
            "barn": (farm.get("barn") or {}).get("animals") or {},
            "henHouse": (farm.get("henHouse") or {}).get("animals") or {},
        }
        return all_items

    def process_items(self, all_items, mode="widget", current_time=None, lookahead_hours=NOTIFICATION_LOOKAHEAD_HOURS):
        current_time = current_time or now_ms()
        is_notification_mode = mode == "notifications"
        processed_items = []
        lookahead_limit_ms = current_time + lookahead_hours * HOUR_TO_MS
        for item_name, item_data in all_items.items():
            if item_name.startswith("__"):
                continue
            category = item_data.get("category")
            time_result = get_time_remaining(item_data, current_time)
            if time_result is None:
                continue
            if isinstance(time_result, dict) and time_result.get("isAnimal"):
                for remaining_seconds, is_love_time, emoji in [
                    (time_result["wakeTime"], False, get_item_emoji(item_data.get("name"), category, item_data)),
                    (time_result["loveTime"], True, "💖"),
                ]:
                    if remaining_seconds is None:
                        continue
                    ready_time = int(current_time + remaining_seconds * 1000)
                    if (not is_notification_mode) or (remaining_seconds > 0 and ready_time <= lookahead_limit_ms):
                        processed_items.append({
                            "name": item_data.get("name"),
                            "category": category,
                            "readyTime": ready_time,
                            "remainingSeconds": remaining_seconds,
                            "emoji": emoji,
                            "hasReward": item_data.get("hasReward", False) and not is_love_time,
                        })
                continue
            remaining_seconds = float(time_result)
            ready_time = int(current_time + remaining_seconds * 1000)
            if category == "vip_chest" and remaining_seconds < 0:
                ready_time = int(item_data.get("availableAt", ready_time))
            if is_notification_mode and (remaining_seconds <= 0 or ready_time > lookahead_limit_ms):
                continue
            processed_items.append({
                "name": item_data.get("name") or item_data.get("type"),
                "category": category,
                "readyTime": ready_time,
                "remainingSeconds": remaining_seconds,
                "count": item_data.get("amount", 1) if category in {"crab_trap", "cooking", "crafting"} else 1,
                "emoji": get_item_emoji(item_data.get("name") or item_data.get("type"), category, item_data),
                "hasReward": item_data.get("hasReward", False),
                "hasSwarm": item_data.get("hasSwarm", False),
                "action": item_data.get("action"),
                "isNFT": item_data.get("isNFT", False),
            })
        return processed_items

    def get_current_sick_animals_snapshot(self, all_items):
        snapshot = {}
        for animal_id, animal in (all_items.get("__sickAnimals", {}).get("barn") or {}).items():
            if animal.get("state") == "sick":
                snapshot[f"barn_{animal_id}"] = {"id": f"barn_{animal_id}", "type": animal.get("type")}
        for animal_id, animal in (all_items.get("__sickAnimals", {}).get("henHouse") or {}).items():
            if animal.get("state") == "sick":
                snapshot[f"henHouse_{animal_id}"] = {"id": f"henHouse_{animal_id}", "type": animal.get("type")}
        return snapshot

    def get_current_completed_trades_snapshot(self, all_items):
        snapshot = {}
        trades = all_items.get("__trades", {})
        for trade_id, listing in (trades.get("listings") or {}).items():
            if listing.get("fulfilledAt"):
                snapshot[f"listing_{trade_id}"] = {"id": trade_id, "type": "listing"}
        for trade_id, offer in (trades.get("offers") or {}).items():
            if offer.get("fulfilledAt"):
                snapshot[f"offer_{trade_id}"] = {"id": trade_id, "type": "offer"}
        return snapshot

    def get_current_social_projects_snapshot(self, all_items):
        snapshot = {}
        for project_name, limit in SOCIAL_PROJECT_LIMITS.items():
            project = (all_items.get("__socialProjects") or {}).get(project_name)
            if project and isinstance(project.get("cheers"), (int, float)) and project["cheers"] >= limit:
                snapshot[project_name] = {"name": project_name}
        return snapshot

    def get_current_power_snapshot(self, all_items):
        snapshot = {}
        current = now_ms()
        for item_name, item_data in all_items.items():
            if item_data.get("category") == "power" and item_data.get("nextAvailableAt") and item_name != "Tree Blitz":
                next_available_at_ms = normalize_ts(item_data["nextAvailableAt"]) or 0
                time_remaining_ms = next_available_at_ms - current
                if EIGHT_HOURS_MS < time_remaining_ms < TEN_HOURS_MS:
                    snapshot[item_name] = {"name": item_name, "nextAvailableAt": next_available_at_ms}
        return snapshot

    def get_current_pet_neglect_snapshot(self, all_items):
        snapshot = {}
        current = now_ms()
        lookahead_limit_ms = NOTIFICATION_LOOKAHEAD_HOURS * HOUR_TO_MS
        for item_data in all_items.values():
            if item_data.get("category") == "pet" and item_data.get("action") == "feed" and item_data.get("fedAt"):
                fed_at_ms = normalize_ts(item_data["fedAt"]) or 0
                neglect_days = item_data.get("neglectDays", 3)
                neglect_at_ms = fed_at_ms + neglect_days * 24 * 60 * 60 * 1000
                time_until_neglect_ms = neglect_at_ms - current
                if EIGHT_HOURS_MS < time_until_neglect_ms < lookahead_limit_ms:
                    pet_id = item_data.get("petName") or item_data.get("name") or item_data.get("type")
                    snapshot[pet_id] = {"name": pet_id, "fireDate": neglect_at_ms - EIGHT_HOURS_MS}
        return snapshot
