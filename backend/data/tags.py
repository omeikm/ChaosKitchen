
from models.ingredient import IngredientTag


TAGS = [
    # Appearance
    IngredientTag("appearance_black", "黑色", "appearance", "外觀呈黑色。"),
    IngredientTag("appearance_white", "白色", "appearance", "外觀呈白色。"),
    IngredientTag("appearance_red", "紅色", "appearance", "外觀呈紅色。"),
    IngredientTag("appearance_green", "綠色", "appearance", "外觀呈綠色。"),
    IngredientTag("appearance_blue", "藍色", "appearance", "外觀呈藍色。"),
    IngredientTag("appearance_yellow", "黃色", "appearance", "外觀呈黃色。"),
    IngredientTag("appearance_golden", "金色", "appearance", "呈金色或具有金屬光澤。"),
    IngredientTag("appearance_translucent", "半透明", "appearance", "可讓光線穿透。"),
    IngredientTag("appearance_glowing", "發光", "appearance", "會散發肉眼可見的光。"),
    IngredientTag("appearance_moving", "自行移動", "appearance", "會自行移動或變換位置。"),

    # Origin
    IngredientTag("origin_seafood", "海鮮", "origin", "來自海洋或水生動物。"),
    IngredientTag("origin_meat", "肉類", "origin", "來自哺乳動物。"),
    IngredientTag("origin_poultry", "禽肉", "origin", "來自常見的食用鳥類。"),
    IngredientTag("origin_vegetable", "蔬菜", "origin", "來自可食用的植物部位。"),
    IngredientTag("origin_fruit", "水果", "origin", "來自可食用的果實。"),
    IngredientTag("origin_grain", "穀物", "origin", "來自穀類或相近作物。"),
    IngredientTag("origin_dairy", "乳製品", "origin", "來自牛奶或乳製加工品。"),
    IngredientTag("origin_egg", "蛋類", "origin", "來自蛋。"),
    IngredientTag("origin_fungi", "真菌", "origin", "來自真菌類。"),
    IngredientTag("origin_fantasy", "奇幻", "origin", "具有虛構或超自然來源。"),

    # Flavor
    IngredientTag("flavor_sweet", "甜味", "flavor", "帶有甜味。"),
    IngredientTag("flavor_sour", "酸味", "flavor", "帶有酸味。"),
    IngredientTag("flavor_bitter", "苦味", "flavor", "帶有苦味。"),
    IngredientTag("flavor_salty", "鹹味", "flavor", "帶有鹹味。"),
    IngredientTag("flavor_spicy", "辛辣", "flavor", "帶有辛辣味。"),
    IngredientTag("flavor_umami", "鮮味", "flavor", "帶有鮮美的鮮味。"),
    IngredientTag("flavor_minty", "薄荷味", "flavor", "帶有薄荷般的氣味或味道。"),
    IngredientTag("flavor_smoky", "煙燻味", "flavor", "帶有煙燻味。"),
    IngredientTag("flavor_fermented", "發酵味", "flavor", "帶有發酵風味。"),
    IngredientTag("flavor_tasteless", "無味", "flavor", "幾乎沒有味道。"),

    # Texture
    IngredientTag("texture_crispy", "酥脆", "texture", "口感酥脆。"),
    IngredientTag("texture_soft", "柔軟", "texture", "口感柔軟。"),
    IngredientTag("texture_chewy", "有嚼勁", "texture", "口感有嚼勁。"),
    IngredientTag("texture_creamy", "綿滑", "texture", "口感細滑綿密。"),
    IngredientTag("texture_slimy", "黏滑", "texture", "觸感濕滑黏膩。"),
    IngredientTag("texture_liquid", "液態", "texture", "常溫下呈液態。"),
    IngredientTag("texture_gelatinous", "膠質", "texture", "口感近似果凍或膠質。"),
    IngredientTag("texture_fibrous", "纖維", "texture", "帶有絲狀或纖維質地。"),
    IngredientTag("texture_brittle", "易碎", "texture", "容易碎裂成小塊。"),
    IngredientTag("texture_powdery", "粉末", "texture", "呈細緻粉末狀。"),

    # Effect
    IngredientTag("effect_healing", "治癒", "effect", "能治療傷勢或恢復健康。"),
    IngredientTag("effect_poisonous", "劇毒", "effect", "可能造成中毒或有害效果。"),
    IngredientTag("effect_sleep_inducing", "催眠", "effect", "能使人入睡。"),
    IngredientTag("effect_hallucinogenic", "幻覺", "effect", "能引發幻覺。"),
    IngredientTag("effect_energy_boost", "提神", "effect", "能提升活力或警覺。"),
    IngredientTag("effect_regeneration", "再生", "effect", "能再生受損組織或身體部位。"),
    IngredientTag("effect_explosive", "爆裂", "effect", "可能引發爆炸。"),
    IngredientTag("effect_time_manipulation", "操控時間", "effect", "能改變時間流動或時間感知。"),
    IngredientTag("effect_transformation", "變形", "effect", "能轉變食用者或其他物體。"),
    IngredientTag("effect_memory_altering", "改變記憶", "effect", "能改變或消除記憶。"),
]


TAG_MAP = {tag.id: tag for tag in TAGS}
