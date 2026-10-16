"""
MODULE TRA CỨU & SINH PHIÊN ÂM TIẾNG ANH CHUẨN MỰC (ENGLISH IPA PHONETIC ENGINE)
Hệ thống xử lý âm vị học IPA chuẩn Oxford/Cambridge cho toàn bộ thực thể thị giác,
hỗ trợ cụm từ ghép, từ đa âm tiết, nông sản nhiệt đới và tự động tạo phiên âm tức thời.
"""
import re
from typing import Optional, Dict

try:
    import eng_to_ipa as ipa_lib
except ImportError:
    ipa_lib = None

# =========================================================================
# 1. BẢNG PHIÊN ÂM IPA CHUẨN CHO TỪ VỰNG THỊ GIÁC & ĐẶC THÙ (CURATED IPA)
# Loại bỏ triệt để các lỗi nhận diện của thư viện (như durian*, enoki*, ...)
# =========================================================================
CURATED_ENGLISH_IPA: Dict[str, str] = {
    # Nấm & Sinh học (Fungi & Produce)
    "enoki": "eˈnoʊki",
    "enoki mushroom": "eˈnoʊki ˈmʌʃruːm",
    "mushroom": "ˈmʌʃruːm",
    "mushrooms": "ˈmʌʃruːmz",
    "fungus": "ˈfʌŋɡəs",
    "fungi": "ˈfʌndʒaɪ",
    "shiitake": "ʃiːˈtɑːkeɪ",
    "shiitake mushroom": "ʃiːˈtɑːkeɪ ˈmʌʃruːm",
    "cap": "kæp",
    "gill": "ɡɪl",
    "stem": "stem",
    "stalk": "stɔːk",

    # Trái cây nhiệt đới & Nông sản (Tropical Fruits & Produce)
    "durian": "ˈdʊəriən",
    "durian fruit": "ˈdʊəriən fruːt",
    "rambutan": "ræmˈbuːtən",
    "mangosteen": "ˈmæŋɡəstiːn",
    "dragon fruit": "ˈdræɡən fruːt",
    "jackfruit": "ˈdʒækfruːt",
    "custard apple": "ˈkʌstərd ˌæpl",
    "sugar apple": "ˈʃʊɡər ˌæpl",
    "soursop": "ˈsaʊərsɑːp",
    "passion fruit": "ˈpæʃn fruːt",
    "pomegranate": "ˈpɒmɪɡrænɪt",
    "persimmon": "pərˈsɪmən",
    "papaya": "pəˈpaɪə",
    "avocado": "ˌævəˈkɑːdoʊ",
    "guava": "ˈɡwɑːvə",
    "lychee": "ˈliːtʃiː",
    "longan": "ˈlɒŋɡən",
    "grapes": "ɡreɪps",
    "grape": "ɡreɪp",
    "cluster": "ˈklʌstər",
    "vine": "vaɪn",
    "berry": "ˈberi",
    "apple": "ˈæpl",
    "banana": "bəˈnænə",
    "orange": "ˈɔːrɪndʒ",
    "lemon": "ˈlemən",
    "lime": "laɪm",
    "watermelon": "ˈwɔːtərmelən",
    "melon": "ˈmelən",
    "cantaloupe": "ˈkæntəluːp",
    "coconut": "ˈkoʊkənʌt",
    "pineapple": "ˈpaɪnæpl",
    "mango": "ˈmæŋɡoʊ",
    "peach": "piːtʃ",
    "pear": "per",
    "plum": "plʌm",
    "cherry": "ˈtʃeri",
    "strawberry": "ˈstrɔːberi",
    "blueberry": "ˈbluːberi",
    "blackberry": "ˈblækberi",
    "raspberry": "ˈræzberi",
    "fig": "fɪɡ",
    "kiwi": "ˈkiːwiː",

    # Bộ phận hình thái của quả & cây (Anatomy & Parts)
    "thorn": "θɔːrn",
    "spike": "spaɪk",
    "flesh": "fleʃ",
    "pulp": "pʌlp",
    "rind": "raɪnd",
    "husk": "hʌsk",
    "seed": "siːd",
    "peel": "piːl",
    "slice": "slaɪs",
    "segment": "ˈseɡmənt",
    "core": "kɔːr",
    "skin": "skɪn",
    "fruit stem": "fruːt stem",
    "leaf": "liːf",
    "leaves": "liːvz",
    "petal": "ˈpetl",
    "branch": "bræntʃ",
    "root": "ruːt",
    "bark": "bɑːrk",
    "tree": "triː",
    "plant": "plænt",
    "flower": "ˈflaʊər",

    # Ẩm thực & Trứng (Culinary, Bread & Eggs)
    "bread": "bred",
    "egg": "eɡ",
    "boiled egg": "bɔɪld eɡ",
    "peeled egg": "piːld eɡ",
    "eggshell": "ˈeɡʃel",
    "egg shell": "ˈeɡ ʃel",
    "yolk": "joʊk",
    "egg yolk": "eɡ joʊk",
    "egg white": "eɡ waɪt",
    "egg slice": "eɡ slaɪs",
    "toast": "toʊst",
    "burger": "ˈbɜːrɡər",
    "hamburger": "ˈhæmbɜːrɡər",
    "sandwich": "ˈsænwɪtʃ",
    "pizza": "ˈpiːtsə",
    "cheese": "tʃiːz",
    "patty": "ˈpæti",
    "bun": "bʌn",
    "butter": "ˈbʌtər",
    "rice": "raɪs",
    "noodle": "ˈnuːdl",
    "noodles": "ˈnuːdlz",
    "soup": "suːp",
    "salad": "ˈsæləd",
    "beef": "biːf",
    "chicken": "ˈtʃɪkɪn",
    "pork": "pɔːrk",
    "fish": "fɪʃ",
    "seafood": "ˈsiːfuːd",
    "sauce": "sɔːs",
    "plate": "pleɪt",
    "bowl": "boʊl",
    "dish": "dɪʃ",
    "cup": "kʌp",
    "glass": "ɡlæs",
    "bottle": "ˈbɑːtl",
    "fork": "fɔːrk",
    "spoon": "spuːn",
    "knife": "naɪf",
    "chopsticks": "ˈtʃɑːpstɪks",
    "napkin": "ˈnæpkɪn",
    "tablecloth": "ˈteɪblklɔːθ",

    # Rau củ quả (Vegetables)
    "vegetable": "ˈvedʒtəbl",
    "vegetables": "ˈvedʒtəblz",
    "produce": "ˈprɒdjuːs",
    "broccoli": "ˈbrɒkəli",
    "cauliflower": "ˈkɒlɪflaʊər",
    "cabbage": "ˈkæbɪdʒ",
    "lettuce": "ˈletɪs",
    "spinach": "ˈspɪnɪtʃ",
    "cucumber": "ˈkjuːkʌmbər",
    "zucchini": "zuːˈkiːni",
    "carrot": "ˈkærət",
    "radish": "ˈrædɪʃ",
    "tomato": "təˈmeɪtoʊ",
    "potato": "pəˈteɪtoʊ",
    "sweet potato": "swiːt pəˈteɪtoʊ",
    "onion": "ˈʌnjən",
    "garlic": "ˈɡɑːrlɪk",
    "ginger": "ˈdʒɪndʒər",
    "chili": "ˈtʃɪli",
    "chili pepper": "ˈtʃɪli ˈpepər",
    "bell pepper": "bel ˈpepər",
    "eggplant": "ˈeɡplænt",
    "corn": "kɔːrn",
    "celery": "ˈseləri",
    "asparagus": "əˈspærəɡəs",
    "pumpkin": "ˈpʌmpkɪn",

    # Động vật (Fauna & Anatomy)
    "cat": "kæt",
    "dog": "dɔːɡ",
    "kitten": "ˈkɪtn",
    "puppy": "ˈpʌpi",
    "bird": "bɜːrd",
    "whisker": "ˈwɪskər",
    "paw": "pɔː",
    "claw": "klɔː",
    "fur": "fɜːr",
    "tail": "teɪl",
    "snout": "snaʊt",
    "muzzle": "ˈmʌzl",
    "beak": "biːk",
    "feather": "ˈfeðər",
    "fin": "fɪn",
    "lion": "ˈlaɪən",
    "tiger": "ˈtaɪɡər",
    "leopard": "ˈlepərd",
    "cheetah": "ˈtʃiːtə",
    "elephant": "ˈelɪfənt",
    "giraffe": "dʒəˈræf",
    "zebra": "ˈziːbrə",
    "bear": "ber",
    "rabbit": "ˈræbɪt",
    "hamster": "ˈhæmstər",
    "horse": "hɔːrs",
    "cow": "kaʊ",
    "sheep": "ʃiːp",
    "goat": "ɡoʊt",
    "duck": "dʌk",
    "chicken": "ˈtʃɪkɪn",

    # Đồ vật & Thiết bị (Objects & Workspace)
    "laptop": "ˈlæptɑːp",
    "keyboard": "ˈkiːbɔːrd",
    "screen": "skriːn",
    "mouse": "maʊs",
    "trackpad": "ˈtrækpæd",
    "webcam": "ˈwebkæm",
    "phone": "foʊn",
    "smartphone": "ˈsmɑːrtfoʊn",
    "backpack": "ˈbækpæk",
    "shoulder strap": "ˈʃoʊldər stræp",
    "zipper": "ˈzɪpər",
    "buckle": "ˈbʌkl",
    "pocket": "ˈpɑːkɪt",
    "chair": "tʃer",
    "desk": "desk",
    "table": "ˈteɪbl",
    "book": "bʊk",
    "notebook": "ˈnoʊtbʊk",
    "pen": "pen",
    "pencil": "ˈpensl",
    "car": "kɑːr",
    "bicycle": "ˈbaɪsɪkl",
    "motorcycle": "ˈmoʊtərsaɪkl",
    "motorbike": "ˈmoʊtərbaɪk",
    "wheel": "wiːl",
    "tire": "ˈtaɪər",
    "handlebar": "ˈhændlbɑːr",
    "pedal": "ˈpedl",
    "helmet": "ˈhelmɪt",
    "watch": "wɑːtʃ",
    "wrist watch": "rɪst wɑːtʃ",
    "clock": "klɑːk",
    "wallet": "ˈwɑːlɪt",
    "key": "kiː",
    "keys": "kiːz",
    "door": "dɔːr",
    "window": "ˈwɪndoʊ",
    "shoe": "ʃuː",
    "shoes": "ʃuːz",
    "sneaker": "ˈsniːkər",
    "sneakers": "ˈsniːkərz",
    "shirt": "ʃɜːrt",
    "t-shirt": "ˈtiːʃɜːrt",
    "jacket": "ˈdʒækɪt",
    "coat": "koʊt",
    "hat": "hæt",
    "cap": "kæp",
    "glasses": "ˈɡlæsɪz",
    "sunglasses": "ˈsʌnɡlæsɪz",
    "headphone": "ˈhedfoʊn",
    "headphones": "ˈhedfoʊnz",
    "earphones": "ˈɪəfoʊnz",
    "camera": "ˈkæmərə",
    "charger": "ˈtʃɑːrdʒər",
    "cable": "ˈkeɪbl",
    "box": "bɑːks",
    "package": "ˈpækɪdʒ",
    "bag": "bæɡ",

    # Khung cảnh & Phong cảnh (Scenes & Environment)
    "mountain": "ˈmaʊntn",
    "mountain range": "ˈmaʊntn reɪndʒ",
    "peak": "piːk",
    "summit": "ˈsʌmɪt",
    "slope": "sloʊp",
    "cliff": "klɪf",
    "valley": "ˈvæli",
    "ridge": "rɪdʒ",
    "rock": "rɑːk",
    "sky": "skaɪ",
    "cloud": "klaʊd",
    "clouds": "klaʊdz",
    "sun": "sʌn",
    "sunlight": "ˈsʌnlaɪt",
    "sea": "siː",
    "ocean": "ˈoʊʃn",
    "beach": "biːtʃ",
    "river": "ˈrɪvər",
    "lake": "leɪk",
    "forest": "ˈfɔːrɪst",
    "road": "roʊd",
    "street": "striːt",
    "building": "ˈbɪldɪŋ",
    "house": "haʊs",
    "room": "ruːm"
}


def clean_ipa_token(token: str) -> str:
    """Loại bỏ dấu sao lỗi (*) và ký tự nhiễu của thư viện eng_to_ipa"""
    if not token:
        return ""
    return token.replace("*", "").strip()


def get_single_word_ipa(word: str) -> str:
    """Tra cứu hoặc sinh IPA cho một từ đơn"""
    w = word.strip().lower()
    if not w:
        return ""

    if w in CURATED_ENGLISH_IPA:
        return CURATED_ENGLISH_IPA[w]

    if ipa_lib:
        try:
            converted = ipa_lib.convert(w)
            if converted:
                cleaned = clean_ipa_token(converted)
                if cleaned:
                    return cleaned
        except Exception:
            pass

    return w


def get_english_ipa(word: str) -> str:
    """
    Sinh phiên âm tiếng Anh IPA chuẩn mực dạng /.../ cho bất kỳ từ vựng hoặc cụm từ nào.
    1. Kiểm tra trực tiếp bảng phiên âm chuẩn (Curated IPA Dictionary).
    2. Nếu là cụm từ (có dấu cách hoặc gạch nối), xử lý từng từ đơn và kết hợp mượt mà.
    3. Nếu từ đơn chưa có trong bảng, sử dụng thuật toán chuyển đổi âm vị học và loại bỏ ký tự lỗi.
    """
    if not word or not str(word).strip():
        return ""

    raw_clean = str(word).strip().lower()

    # 1. Tra cứu trực tiếp bảng chuẩn
    if raw_clean in CURATED_ENGLISH_IPA:
        return f"/{CURATED_ENGLISH_IPA[raw_clean]}/"

    # 2. Xử lý cụm từ phân tách bởi khoảng trắng hoặc dấu gạch ngang
    tokens = re.split(r'[\s\-]+', raw_clean)
    if len(tokens) > 1:
        ipa_parts = []
        for tok in tokens:
            if tok:
                tok_ipa = get_single_word_ipa(tok)
                ipa_parts.append(tok_ipa)
        if ipa_parts:
            combined = " ".join(ipa_parts)
            return f"/{combined}/"

    # 3. Từ đơn
    single_ipa = get_single_word_ipa(raw_clean)
    return f"/{single_ipa}/" if single_ipa else f"/{raw_clean}/"
