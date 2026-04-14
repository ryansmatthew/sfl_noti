SECOND_TO_MS = 1000
MINUTE_TO_MS = 60 * SECOND_TO_MS
HOUR_TO_MS = 60 * MINUTE_TO_MS
EIGHT_HOURS_MS = 8 * HOUR_TO_MS
TEN_HOURS_MS = 10 * HOUR_TO_MS
SECONDS_PER_DAY = 24 * 60 * 60
GROUPING_TOLERANCE_MINUTES = 1
NOTIFICATION_LOOKAHEAD_HOURS = 10
DEFAULT_HONEY_PRODUCTION_TIME = 24 * 60 * 60 * 1000

RESOURCE_RECOVERY_TIMES = {
    "Tree": 2 * 60 * 60,
    "Stone": 4 * 60 * 60,
    "Iron": 8 * 60 * 60,
    "Gold": 24 * 60 * 60,
    "Crimstone": 24 * 60 * 60,
    "Sunstone": 3 * 24 * 60 * 60,
    "Oil": 20 * 60 * 60,
}

CROPS_TIMES = {
    "Sunflower": {"harvestSeconds": 1 * 60},
    "Potato": {"harvestSeconds": 5 * 60},
    "Rhubarb": {"harvestSeconds": 10 * 60},
    "Pumpkin": {"harvestSeconds": 30 * 60},
    "Zucchini": {"harvestSeconds": 30 * 60},
    "Carrot": {"harvestSeconds": 60 * 60},
    "Yam": {"harvestSeconds": 60 * 60},
    "Cabbage": {"harvestSeconds": 2 * 60 * 60},
    "Broccoli": {"harvestSeconds": 2 * 60 * 60},
    "Soybean": {"harvestSeconds": 3 * 60 * 60},
    "Beetroot": {"harvestSeconds": 4 * 60 * 60},
    "Pepper": {"harvestSeconds": 4 * 60 * 60},
    "Cauliflower": {"harvestSeconds": 8 * 60 * 60},
    "Parsnip": {"harvestSeconds": 12 * 60 * 60},
    "Eggplant": {"harvestSeconds": 16 * 60 * 60},
    "Corn": {"harvestSeconds": 20 * 60 * 60},
    "Onion": {"harvestSeconds": 20 * 60 * 60},
    "Radish": {"harvestSeconds": 24 * 60 * 60},
    "Wheat": {"harvestSeconds": 24 * 60 * 60},
    "Turnip": {"harvestSeconds": 24 * 60 * 60},
    "Kale": {"harvestSeconds": 36 * 60 * 60},
    "Artichoke": {"harvestSeconds": 36 * 60 * 60},
    "Barley": {"harvestSeconds": 48 * 60 * 60},
}

FRUITS_TIMES = {
    "Tomato": {"plantSeconds": 2 * 60 * 60},
    "Lemon": {"plantSeconds": 4 * 60 * 60},
    "Blueberry": {"plantSeconds": 6 * 60 * 60},
    "Orange": {"plantSeconds": 8 * 60 * 60},
    "Apple": {"plantSeconds": 12 * 60 * 60},
    "Banana": {"plantSeconds": 12 * 60 * 60},
    "Celestine": {"plantSeconds": 6 * 60 * 60},
    "Lunara": {"plantSeconds": 12 * 60 * 60},
    "Duskberry": {"plantSeconds": 24 * 60 * 60},
}

FLOWERS_TIMES = {
    "Red Pansy": 1 * 24 * 60 * 60,
    "Yellow Pansy": 1 * 24 * 60 * 60,
    "Purple Pansy": 1 * 24 * 60 * 60,
    "White Pansy": 1 * 24 * 60 * 60,
    "Blue Pansy": 1 * 24 * 60 * 60,
    "Red Cosmos": 1 * 24 * 60 * 60,
    "Yellow Cosmos": 1 * 24 * 60 * 60,
    "Purple Cosmos": 1 * 24 * 60 * 60,
    "White Cosmos": 1 * 24 * 60 * 60,
    "Blue Cosmos": 1 * 24 * 60 * 60,
    "Prism Petal": 1 * 24 * 60 * 60,
    "Red Balloon Flower": 2 * 24 * 60 * 60,
    "Yellow Balloon Flower": 2 * 24 * 60 * 60,
    "Purple Balloon Flower": 2 * 24 * 60 * 60,
    "White Balloon Flower": 2 * 24 * 60 * 60,
    "Blue Balloon Flower": 2 * 24 * 60 * 60,
    "Red Daffodil": 2 * 24 * 60 * 60,
    "Yellow Daffodil": 2 * 24 * 60 * 60,
    "Purple Daffodil": 2 * 24 * 60 * 60,
    "White Daffodil": 2 * 24 * 60 * 60,
    "Blue Daffodil": 2 * 24 * 60 * 60,
    "Celestial Frostbloom": 2 * 24 * 60 * 60,
    "Red Carnation": 5 * 24 * 60 * 60,
    "Yellow Carnation": 5 * 24 * 60 * 60,
    "Purple Carnation": 5 * 24 * 60 * 60,
    "White Carnation": 5 * 24 * 60 * 60,
    "Blue Carnation": 5 * 24 * 60 * 60,
    "Red Lotus": 5 * 24 * 60 * 60,
    "Yellow Lotus": 5 * 24 * 60 * 60,
    "Purple Lotus": 5 * 24 * 60 * 60,
    "White Lotus": 5 * 24 * 60 * 60,
    "Blue Lotus": 5 * 24 * 60 * 60,
    "Primula Enigma": 5 * 24 * 60 * 60,
    "Red Edelweiss": 3 * 24 * 60 * 60,
    "Yellow Edelweiss": 3 * 24 * 60 * 60,
    "Purple Edelweiss": 3 * 24 * 60 * 60,
    "White Edelweiss": 3 * 24 * 60 * 60,
    "Blue Edelweiss": 3 * 24 * 60 * 60,
    "Red Gladiolus": 3 * 24 * 60 * 60,
    "Yellow Gladiolus": 3 * 24 * 60 * 60,
    "Purple Gladiolus": 3 * 24 * 60 * 60,
    "White Gladiolus": 3 * 24 * 60 * 60,
    "Blue Gladiolus": 3 * 24 * 60 * 60,
    "Red Lavender": 3 * 24 * 60 * 60,
    "Yellow Lavender": 3 * 24 * 60 * 60,
    "Purple Lavender": 3 * 24 * 60 * 60,
    "White Lavender": 3 * 24 * 60 * 60,
    "Blue Lavender": 3 * 24 * 60 * 60,
    "Red Clover": 3 * 24 * 60 * 60,
    "Yellow Clover": 3 * 24 * 60 * 60,
    "Purple Clover": 3 * 24 * 60 * 60,
    "White Clover": 3 * 24 * 60 * 60,
    "Blue Clover": 3 * 24 * 60 * 60,
}

GREENHOUSE_TIMES = {
    "Rice": {"harvestSeconds": 32 * 60 * 60},
    "Olive": {"harvestSeconds": 44 * 60 * 60},
    "Grape": {"harvestSeconds": 12 * 60 * 60},
}

MUSHROOMS_TIMES = {
    "Mushroom": 16 * 60 * 60,
}

POWER_COOLDOWN_TIMES = {
    "Instant Growth": 72 * 60 * 60,
    "Tree Blitz": 24 * 60 * 60,
    "Barnyard Rouse": 120 * 60 * 60,
    "Greenhouse Guru": 96 * 60 * 60,
    "Instant Gratification": 96 * 60 * 60,
    "Petal Blessed": 96 * 60 * 60,
    "Grease Lightning": 96 * 60 * 60,
}

EXPIRY_COOLDOWNS = {
    "Fox Shrine": 7 * 24 * 60 * 60 * 1000,
    "Hound Shrine": 7 * 24 * 60 * 60 * 1000,
    "Boar Shrine": 7 * 24 * 60 * 60 * 1000,
    "Sparrow Shrine": 7 * 24 * 60 * 60 * 1000,
    "Toucan Shrine": 7 * 24 * 60 * 60 * 1000,
    "Collie Shrine": 7 * 24 * 60 * 60 * 1000,
    "Badger Shrine": 7 * 24 * 60 * 60 * 1000,
    "Stag Shrine": 7 * 24 * 60 * 60 * 1000,
    "Mole Shrine": 7 * 24 * 60 * 60 * 1000,
    "Bear Shrine": 7 * 24 * 60 * 60 * 1000,
    "Tortoise Shrine": 7 * 24 * 60 * 60 * 1000,
    "Moth Shrine": 7 * 24 * 60 * 60 * 1000,
    "Bantam Shrine": 7 * 24 * 60 * 60 * 1000,
    "Legendary Shrine": 24 * 60 * 60 * 1000,
    "Obsidian Shrine": 14 * 24 * 60 * 60 * 1000,
    "Trading Shrine": 30 * 24 * 60 * 60 * 1000,
}

COOKING_BUILDINGS = {
    "Fire Pit": "Fire Pit",
    "Kitchen": "Kitchen",
    "Bakery": "Bakery",
    "Deli": "Deli",
    "Smoothie Shack": "Smoothie Shack",
    "Fish Market": "Fish Market",
}

SOCIAL_PROJECT_LIMITS = {
    "Big Banana": 200,
    "Advanced Cooking Pot": 100,
    "Big Orange": 25,
    "Big Apple": 50,
    "Expert Cooking Pot": 50,
    "Basic Cooking Pot": 10,
}

DEFAULT_CATEGORY_FILTERS = {
    "animal": True,
    "resource": True,
    "tree": True,
    "stone": True,
    "iron": True,
    "gold": True,
    "crimstone": True,
    "sunstone": True,
    "oil": True,
    "crop": True,
    "fruit": True,
    "flower": True,
    "beehive": True,
    "greenhouse": True,
    "mushroom": False,
    "crafting": True,
    "cooking": True,
    "composter": True,
    "power": True,
    "boosts": True,
    "crop_machine": True,
    "floating_island": False,
    "lava_pit": True,
    "crab_trap": True,
    "daily": True,
    "vip_chest": False,
    "bud_box": False,
    "pet": True,
    "pet_caress": True,
    "pet_feed": True,
    "pet_neglect": True,
    "sick_animal": True,
    "power_notification": True,
    "trades": False,
    "social_projects": True,
    "chicken": True,
    "chickenLove": True,
    "cow": True,
    "cowLove": True,
    "sheep": True,
    "sheepLove": True,
}

BUD_ORDER = [
    "Plaza",
    "Woodlands",
    "Cave",
    "Sea",
    "Castle",
    "Port",
    "Retreat",
    "Saphiro",
    "Snow",
    "Beach",
]
