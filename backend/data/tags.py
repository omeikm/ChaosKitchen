
from models.ingredient import IngredientTag


TAGS = [
    # Appearance
    IngredientTag("appearance_black", "Black", "appearance", "Black in color."),
    IngredientTag("appearance_white", "White", "appearance", "White in color."),
    IngredientTag("appearance_red", "Red", "appearance", "Red in color."),
    IngredientTag("appearance_green", "Green", "appearance", "Green in color."),
    IngredientTag("appearance_blue", "Blue", "appearance", "Blue in color."),
    IngredientTag("appearance_yellow", "Yellow", "appearance", "Yellow in color."),
    IngredientTag("appearance_golden", "Golden", "appearance", "Golden or metallic gold in color."),
    IngredientTag("appearance_translucent", "Translucent", "appearance", "Allows light to pass through."),
    IngredientTag("appearance_glowing", "Glowing", "appearance", "Emits visible light."),
    IngredientTag("appearance_moving", "Moving", "appearance", "Moves or changes position on its own."),

    # Origin
    IngredientTag("origin_seafood", "Seafood", "origin", "Originates from marine or aquatic animals."),
    IngredientTag("origin_meat", "Meat", "origin", "Comes from mammals."),
    IngredientTag("origin_poultry", "Poultry", "origin", "Comes from birds commonly used as food."),
    IngredientTag("origin_vegetable", "Vegetable", "origin", "Comes from edible plant parts."),
    IngredientTag("origin_fruit", "Fruit", "origin", "Comes from edible fruits."),
    IngredientTag("origin_grain", "Grain", "origin", "Comes from cereal grains or similar crops."),
    IngredientTag("origin_dairy", "Dairy", "origin", "Comes from milk or milk products."),
    IngredientTag("origin_egg", "Egg", "origin", "Comes from eggs."),
    IngredientTag("origin_fungi", "Fungi", "origin", "Comes from fungi."),
    IngredientTag("origin_fantasy", "Fantastical", "origin", "Has a fictional or supernatural origin."),

    # Flavor
    IngredientTag("flavor_sweet", "Sweet", "flavor", "Has a sweet taste."),
    IngredientTag("flavor_sour", "Sour", "flavor", "Has a sour taste."),
    IngredientTag("flavor_bitter", "Bitter", "flavor", "Has a bitter taste."),
    IngredientTag("flavor_salty", "Salty", "flavor", "Has a salty taste."),
    IngredientTag("flavor_spicy", "Spicy", "flavor", "Has a spicy taste."),
    IngredientTag("flavor_umami", "Umami", "flavor", "Has a savory umami taste."),
    IngredientTag("flavor_minty", "Minty", "flavor", "Has a mint-like taste."),
    IngredientTag("flavor_smoky", "Smoky", "flavor", "Has a smoky taste."),
    IngredientTag("flavor_fermented", "Fermented", "flavor", "Has a fermented taste."),
    IngredientTag("flavor_tasteless", "Tasteless", "flavor", "Has little or no taste."),

    # Texture
    IngredientTag("texture_crispy", "Crispy", "texture", "Has a crispy texture."),
    IngredientTag("texture_soft", "Soft", "texture", "Has a soft texture."),
    IngredientTag("texture_chewy", "Chewy", "texture", "Has a chewy texture."),
    IngredientTag("texture_creamy", "Creamy", "texture", "Has a smooth and creamy texture."),
    IngredientTag("texture_slimy", "Slimy", "texture", "Has a slippery or slimy texture."),
    IngredientTag("texture_liquid", "Liquid", "texture", "Is liquid at room temperature."),
    IngredientTag("texture_gelatinous", "Gelatinous", "texture", "Has a jelly-like texture."),
    IngredientTag("texture_fibrous", "Fibrous", "texture", "Has a stringy or fibrous texture."),
    IngredientTag("texture_brittle", "Brittle", "texture", "Breaks easily into pieces."),
    IngredientTag("texture_powdery", "Powdery", "texture", "Has a fine, powder-like texture."),

    # Effect
    IngredientTag("effect_healing", "Healing", "effect", "Can heal injuries or restore health."),
    IngredientTag("effect_poisonous", "Poisonous", "effect", "Can cause poisoning or harmful effects."),
    IngredientTag("effect_sleep_inducing", "Sleep-inducing", "effect", "Can induce sleep."),
    IngredientTag("effect_hallucinogenic", "Hallucinogenic", "effect", "Can cause hallucinations."),
    IngredientTag("effect_energy_boost", "Energy Boost", "effect", "Can increase energy or alertness."),
    IngredientTag("effect_regeneration", "Regeneration", "effect", "Can regenerate damaged tissue or body parts."),
    IngredientTag("effect_explosive", "Explosive", "effect", "Can cause explosions."),
    IngredientTag("effect_time_manipulation", "Time Manipulation", "effect", "Can alter the flow or perception of time."),
    IngredientTag("effect_transformation", "Transformation", "effect", "Can transform the eater or other objects."),
    IngredientTag("effect_memory_altering", "Memory Altering", "effect", "Can alter or erase memories."),
]


TAG_MAP = {tag.id: tag for tag in TAGS}
