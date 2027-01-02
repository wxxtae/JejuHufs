"""Jeju menu scanner & bidirectional Ammiya <-> Jeju dialect dialogue engine.

Core 3-step consumer app flow:
1. Menu Board Scan (`scan_menu_board`): parses Jeju dialect menu items and gives
   a first-pass traffic light (red / yellow / green) + RAG suspect-ingredient
   questions tailored to each dish (e.g. 멸치국수 -> "돼지 육수 섞여요?").
2. Dish Selection: surfaces only the hidden haram/cooking-variable questions
   that cannot be known from a menu photo, with ready-to-tap Ammiya & Jeju cards.
3. Bidirectional Dialogue (`translate_dialogue_turn`):
   - Tourist (Arabic Ammiya / ID / MS / EN / KO) -> Jeju dialect / polite Korean
   - Merchant (Jeju dialect reply) -> clause-level safety analysis + Standard KO
     (via Qwen3-0.6B MLX or longest-first rule decoder) -> cause-specific Ammiya
     reply + live verdict update (strictly blocking uncertified `حلال`).
"""

from __future__ import annotations

import re
from typing import Any

from .halal_kb import (
    JEJU_FOOD_ITEMS,
    LANG_PROFILES,
    JejuFoodEntry,
    KitchenQuestion,
    evaluate_menu_input,
    normalize_jeju_text_rule,
)

# Extra menu items specifically for the menu scanner (including 멸치국수)
EXTRA_MENU_ITEMS: tuple[JejuFoodEntry, ...] = (
    JejuFoodEntry(
        id="myeolchi_guksu",
        jeju_term="멸치국수",
        aliases=("멸치국수", "멸치 국수", "잔치국수"),
        standard_ko="멸치 육수 국수",
        category="seafood_opportunity",
        mistranslation_trap="이름은 멸치국수지만 제주 고기국수집에서는 돼지 사골 육수를 섞거나 같은 국자를 쓰는 경우가 있음",
        explanation_ko="기본은 멸치 육수이지만, 제주 국수집에서는 고기국수(돼지 사골) 육수를 반반 섞거나 맛술·소고기 다시다를 쓰는 곳이 있어 확인이 필요합니다.",
        localized_notes={
            "ar_msa": "«ميولتشي غوكسو» نودلز بمرق سمك الأنشوجة — غالباً ما تكون مناسبة، لكن بعض مطاعم جيجو تمزج معها مرق الخنزير. تحقّق من المطبخ أولاً.",
            "ar_gulf": "«ميولتشي غوكسو» نودلز بمرقة سمك الأنشوجة — غالباً آمنة، بس في جيجو بعض المطاعم تخلط معاها مرق خنزير! اسأل المطبخ أول.",
            "ar_egypt": "«ميولتشي جوكسو» نودلز بشوربة سمك — غالباً تمام، بس في جيجو ساعات بيخلطوا معاها شوربة خنزير، فنسأل الأول.",
            "ar_levant": "«ميولتشي غوكسو» نودلز بمرقة سمك — بس بجيجو بعض المحلات بتخلط مرقة خنزير، خلّينا نسأل.",
            "id": "Myeolchi-guksu berkuah ikan teri, tetapi beberapa kedai di Jeju mencampur kaldu babi. Tanyakan dulu!",
            "ms": "Myeolchi-guksu ialah mi kuah bilis, namun sesetengah kedai Jeju mencampur stok babi. Sahkan dahulu!",
            "en": "Anchovy broth noodles — usually seafood-based, but Jeju noodle shops sometimes mix in pork bone broth.",
            "ko": "기본은 멸치 육수이지만 제주 국수집에서는 돼지 사골 육수를 섞거나 같은 솥을 쓰는지 확인하세요.",
        },
        questions=(
            KitchenQuestion(
                id="pork_broth",
                korean_card="이 멸치국수 육수에 돼지 육수가 섞여 들어가나요?",
                jeju_hint="사장님, 이 멸치국수 국물에 돗 육수(돼지 육수) 섞여 들엄수과?",
                risk_type="pork",
            ),
            KitchenQuestion(
                id="mirin",
                korean_card="양념장에 맛술(미림)이나 술이 들어가나요?",
                jeju_hint="사장님, 양념에 맛술이나 술 쪼끔이라도 놩수과?",
                risk_type="alcohol",
            ),
            KitchenQuestion(
                id="cross_contamination",
                korean_card="고기국수(돼지고기) 삶는 솥이나 국자를 같이 쓰나요?",
                jeju_hint="사장님, 돗고기 국수 삶는 솥이나 국자 같이 씀수과?",
                risk_type="cross_contamination",
            ),
        ),
    ),
)

ALL_MENU_ITEMS: tuple[JejuFoodEntry, ...] = JEJU_FOOD_ITEMS + EXTRA_MENU_ITEMS

# Ready-to-tap suspect-ingredient questions mapped by question id -> 7-language prompt
QUESTION_AMMIYA_MAP: dict[str, dict[str, str]] = {
    "pork_broth": {
        "ar_msa": "هل يحتوي هذا المرق على لحم خنزير أو عظام خنزير؟",
        "ar_gulf": "المرقة فيها لحم أو عظم خنزير؟",
        "ar_egypt": "هي الشوربة دي فيها لحم أو عظم خنزير؟",
        "ar_levant": "المرقة فيها لحم أو عظم خنزير؟",
        "id": "Apakah kuahnya memakai kaldu/daging babi?",
        "ms": "Adakah kuahnya mengandungi stok atau daging babi?",
        "en": "Does this broth contain any pork or pork bone stock?",
        "ko": "이 국물·육수에 돼지고기나 돼지 뼈가 들어가나요?",
    },
    "pork_topping": {
        "ar_msa": "هل يحتوي الطبق على قطع من لحم الخنزير في الأعلى أو الداخل؟",
        "ar_gulf": "فيه قطع لحم خنزير فوق الطبق أو داخله؟",
        "ar_egypt": "في قطع لحم خنزير فوق الأكلة أو جواها؟",
        "ar_levant": "في قطع لحم خنزير فوق الطبق أو جواته؟",
        "id": "Apakah ada potongan/topping daging babi di dalam atau di atasnya?",
        "ms": "Adakah hirisan atau inti daging babi di dalamnya?",
        "en": "Is there any pork meat used as a topping or filling?",
        "ko": "고명이나 안에 돼지고기(수육·다짐육)가 들어가나요?",
    },
    "lard": {
        "ar_msa": "هل يُدهن الصاج بشحم الخنزير أم بالزيت النباتي فقط؟",
        "ar_gulf": "تدهنون الصاج بشحم خنزير ولا زيت نباتي؟",
        "ar_egypt": "بتدهنوا الصاج بدهن خنزير ولا زيت نباتي عادي؟",
        "ar_levant": "بتدهنوا الصاج بدهن خنزير ولا زيت نباتي؟",
        "id": "Apakah wajannya dioles lemak babi atau minyak nabati?",
        "ms": "Adakah kuali disapu lemak babi atau minyak sayuran?",
        "en": "Is the griddle greased with pork fat (lard) or vegetable oil?",
        "ko": "구울 때 돼지기름(라드)을 쓰나요, 식용유만 쓰나요?",
    },
    "cooking_oil": {
        "ar_msa": "هل تستخدمون الزيت النباتي فقط أم تمزجون معه شحم الخنزير؟",
        "ar_gulf": "تستخدمون زيت نباتي بس ولا تخلطون معه شحم خنزير؟",
        "ar_egypt": "بتستعملوا زيت نباتي بس ولا بتخلطوا دهن خنزير؟",
        "ar_levant": "بتستخدموا زيت نباتي بس ولا في دهن خنزير؟",
        "id": "Apakah hanya memakai minyak nabati atau dicampur lemak babi?",
        "ms": "Adakah hanya minyak sayuran digunakan tanpa lemak babi?",
        "en": "Do you fry using only vegetable oil, or mix in pork lard?",
        "ko": "조리할 때 식용유만 쓰나요, 돼지기름을 섞나요?",
    },
    "mirin": {
        "ar_msa": "هل تحتوي الصلصة على كحول الطبخ (الميرين أو السوجو)؟",
        "ar_gulf": "الصلصة فيها كحول طبخ (ميرين أو سوجو)؟",
        "ar_egypt": "التتبيلة فيها كحول طبخ (ميرين أو سوجو)؟",
        "ar_levant": "الصلصة فيها كحول طبخ (ميرين أو سوجو)؟",
        "id": "Apakah bumbunya memakai mirin atau alkohol masak?",
        "ms": "Adakah sosnya mengandungi mirin atau alkohol masakan?",
        "en": "Does the sauce contain cooking alcohol (mirin or soju)?",
        "ko": "양념이나 조리할 때 맛술(미림)·소주가 들어가나요?",
    },
    "vinegar_alcohol": {
        "ar_msa": "هل يحتوي الخل أو التتبيلة على كحول أو جيلاتين؟",
        "ar_gulf": "الخل أو التتبيلة فيها كحول أو جيلاتين؟",
        "ar_egypt": "الخل أو التتبيلة فيهم كحول أو جيلاتين؟",
        "ar_levant": "الخل أو الصلصة فيهم كحول أو جيلاتين؟",
        "id": "Apakah cuka, saus, atau bahannya mengandung alkohol/gelatin?",
        "ms": "Adakah cuka, sos, atau ramuannya mengandungi alkohol/gelatin?",
        "en": "Does the vinegar, paste, or coating contain alcohol or gelatin?",
        "ko": "양념장·식초·원재료에 주정(알코올)이나 젤라틴이 들어가나요?",
    },
    "cross_contamination": {
        "ar_msa": "هل تُستخدم الشواية أو القدر نفسه لطهي لحم الخنزير؟",
        "ar_gulf": "تستخدمون نفس الشواية أو القدر للحم الخنزير؟",
        "ar_egypt": "بتستخدموا نفس الحلة أو الشواية للخنزير؟",
        "ar_levant": "بتستخدموا نفس الطنجرة أو الشواية للحم الخنزير؟",
        "id": "Apakah panci/panggangan dipakai bersama daging babi?",
        "ms": "Adakah periuk/pemanggang dikongsi dengan daging babi?",
        "en": "Do you share the same pot, grill, or frying oil with pork?",
        "ko": "돼지고기 조리하던 불판·솥·국자를 같이 쓰나요?",
    },
    "beef_dashida": {
        "ar_msa": "هل يحتوي المرق على توابل لحم البقر (داشيدا)؟",
        "ar_gulf": "فيه بهارات لحم بقر (داشيدا) بالمرقة؟",
        "ar_egypt": "في بهارات لحمة (داشيدا) في الشوربة؟",
        "ar_levant": "في بهارات لحم بقر (داشيدا) بالمرقة؟",
        "id": "Apakah memakai penyedap daging sapi (dashida)?",
        "ms": "Adakah menggunakan perasa daging lembu (dashida)?",
        "en": "Does the broth use beef seasoning (dashida)?",
        "ko": "육수에 소고기 다시다(육류 조미료)가 들어가나요?",
    },
    "ferment_alcohol": {
        "ar_msa": "هل يحتوي على تخمير كحولي أو نبيذ الأرز (ماكغولي)؟",
        "ar_gulf": "فيه تخمير كحولي أو نبيذ أرز (ماكغولي)؟",
        "ar_egypt": "هو ده متخمّر بمشروب رز كحولي أو خميرة كحولية؟",
        "ar_levant": "هاد متخمّر بنبيذ أرز (ماكغولي) أو فيه كحول؟",
        "id": "Apakah difermentasi dengan makgeolli atau ragi beralkohol?",
        "ms": "Adakah ia diperam dengan makgeolli atau mengandungi alkohol?",
        "en": "Is it fermented with makgeolli (rice wine) or alcohol?",
        "ko": "발효 과정에서 누룩이나 막걸리가 들어가나요?",
    },
}

# Default dynamic merchant quick-reply options per intent (fallback when DeepSeek is unavailable)
DEFAULT_REPLY_OPTIONS_BY_INTENT: dict[str, tuple[dict[str, Any], ...]] = {
    "meat_type": (
        {
            "tone": "safe",
            "label_ko": "고기 없음 (해물·채소)",
            "reply_ko": "아니요, 고기는 안 들어가고 해물과 채소만 들어가요",
            "label_tourist": {
                "ar_msa": "بلا لحم (بحري وخضار)",
                "ar_gulf": "بدون لحم (بحري وخضار)",
                "ar_egypt": "من غير لحمة (بحري وخضار)",
                "ar_levant": "بلا لحمة (بحري وخضار)",
                "id": "Tanpa daging (seafood/sayur)",
                "ms": "Tanpa daging (makanan laut/sayur)",
                "en": "No meat (seafood/veg only)",
                "ko": "고기 없음 (해물·채소)",
            },
        },
        {
            "tone": "opt",
            "label_ko": "소고기·닭고기예요",
            "reply_ko": "돼지고기는 아니고 소고기나 닭고기가 들어가요",
            "label_tourist": {
                "ar_msa": "لحم بقر أو دجاج",
                "ar_gulf": "لحم بقر أو دجاج",
                "ar_egypt": "لحمة بقري أو فراخ",
                "ar_levant": "لحم بقر أو دجاج",
                "id": "Daging sapi / ayam",
                "ms": "Daging lembu / ayam",
                "en": "Beef or chicken",
                "ko": "소고기·닭고기예요",
            },
        },
        {
            "tone": "risk",
            "label_ko": "돼지고기예요",
            "reply_ko": "네, 돼지고기가 들어가요",
            "label_tourist": {
                "ar_msa": "لحم خنزير",
                "ar_gulf": "لحم خنزير",
                "ar_egypt": "لحم خنزير",
                "ar_levant": "لحم خنزير",
                "id": "Daging babi",
                "ms": "Daging babi",
                "en": "Pork",
                "ko": "돼지고기예요",
            },
        },
        {
            "tone": "opt",
            "label_ko": "고기 빼고 가능해요",
            "reply_ko": "고기는 빼고 해드릴 수 있어요",
            "label_tourist": {
                "ar_msa": "يمكن إزالة اللحم",
                "ar_gulf": "نقدر نشيل اللحم",
                "ar_egypt": "ممكن نشيل اللحمة",
                "ar_levant": "منقدر نشيل اللحمة",
                "id": "Bisa tanpa daging",
                "ms": "Boleh tanpa daging",
                "en": "Can leave meat out",
                "ko": "고기 빼고 가능해요",
            },
        },
    ),
    "pork_broth": (
        {
            "tone": "safe",
            "label_ko": "아니요, 돼지 안 들어가요",
            "reply_ko": "아니요, 돼지고기나 돼지 육수는 안 들어가요",
            "label_tourist": {
                "ar_msa": "لا، بلا خنزير",
                "ar_gulf": "لا، بدون خنزير",
                "ar_egypt": "لا، من غير خنزير",
                "ar_levant": "لا، بلا خنزير",
                "id": "Tidak ada babi",
                "ms": "Tiada babi",
                "en": "No pork or pork broth",
                "ko": "아니요, 돼지 안 들어가요",
            },
        },
        {
            "tone": "risk",
            "label_ko": "네, 돼지 육수 들어가요",
            "reply_ko": "네, 돼지 육수가 들어가요",
            "label_tourist": {
                "ar_msa": "نعم، فيه مرق خنزير",
                "ar_gulf": "إيه، فيه مرقة خنزير",
                "ar_egypt": "أيوة، فيه شوربة خنزير",
                "ar_levant": "إيه، فيه مرقة خنزير",
                "id": "Ya, pakai kaldu babi",
                "ms": "Ya, guna stok babi",
                "en": "Yes, pork broth used",
                "ko": "네, 돼지 육수 들어가요",
            },
        },
        {
            "tone": "opt",
            "label_ko": "다른 육수로 가능해요",
            "reply_ko": "돼지 육수 빼고 멸치 육수로 해드릴 수 있어요",
            "label_tourist": {
                "ar_msa": "يمكن استبدال المرق",
                "ar_gulf": "ممكن بمرقة ثانية",
                "ar_egypt": "ممكن بشوربة تانية",
                "ar_levant": "ممكن بمرقة تانية",
                "id": "Bisa ganti kuah",
                "ms": "Boleh tukar stok",
                "en": "Can swap broth",
                "ko": "다른 육수로 가능해요",
            },
        },
    ),
    "pork_topping": (
        {
            "tone": "safe",
            "label_ko": "아니요, 고명 없어요",
            "reply_ko": "아니요, 돼지고기 고명이나 다짐육은 안 들어가요",
            "label_tourist": {
                "ar_msa": "لا، بلا لحم خنزير",
                "ar_gulf": "لا، بدون لحم خنزير",
                "ar_egypt": "لا، من غير خنزير",
                "ar_levant": "لا، بلا خنزير",
                "id": "Tidak ada topping babi",
                "ms": "Tiada hirisan babi",
                "en": "No pork topping",
                "ko": "아니요, 고명 없어요",
            },
        },
        {
            "tone": "risk",
            "label_ko": "네, 돼지고기 들어가요",
            "reply_ko": "네, 돼지고기가 들어가요",
            "label_tourist": {
                "ar_msa": "نعم، يحتوي على خنزير",
                "ar_gulf": "إيه، فيه لحم خنزير",
                "ar_egypt": "أيوة، فيه خنزير",
                "ar_levant": "إيه، فيه خنزير",
                "id": "Ya, ada daging babi",
                "ms": "Ya, ada daging babi",
                "en": "Yes, contains pork",
                "ko": "네, 돼지고기 들어가요",
            },
        },
        {
            "tone": "opt",
            "label_ko": "고명 빼고 가능해요",
            "reply_ko": "돼지고기 고명은 빼고 해드릴 수 있어요",
            "label_tourist": {
                "ar_msa": "يمكن إزالته",
                "ar_gulf": "نقدر نشيله",
                "ar_egypt": "ممكن يتشال",
                "ar_levant": "منقدر نشيله",
                "id": "Bisa tanpa topping",
                "ms": "Boleh tanpa inti",
                "en": "Can omit pork",
                "ko": "고명 빼고 가능해요",
            },
        },
    ),
    "lard": (
        {
            "tone": "safe",
            "label_ko": "식용유만 써요",
            "reply_ko": "아니요, 돼지기름 안 쓰고 식용유만 써요",
            "label_tourist": {
                "ar_msa": "زيت نباتي فقط",
                "ar_gulf": "زيت نباتي بس",
                "ar_egypt": "زيت نباتي بس",
                "ar_levant": "زيت نباتي بس",
                "id": "Hanya minyak nabati",
                "ms": "Minyak sayuran sahaja",
                "en": "Vegetable oil only",
                "ko": "식용유만 써요",
            },
        },
        {
            "tone": "risk",
            "label_ko": "돼지기름(라드) 써요",
            "reply_ko": "네, 돼지기름(라드)을 써요",
            "label_tourist": {
                "ar_msa": "نعم، شحم خنزير",
                "ar_gulf": "إيه، شحم خنزير",
                "ar_egypt": "أيوة، دهن خنزير",
                "ar_levant": "إيه، دهن خنزير",
                "id": "Pakai lemak babi",
                "ms": "Guna lemak babi",
                "en": "Pork lard used",
                "ko": "돼지기름(라드) 써요",
            },
        },
        {
            "tone": "opt",
            "label_ko": "식용유로 따로 가능",
            "reply_ko": "식용유로만 따로 구워드릴 수 있어요",
            "label_tourist": {
                "ar_msa": "يمكن بزيت نباتي",
                "ar_gulf": "نقدر بزيت نباتي",
                "ar_egypt": "ممكن بزيت عادي",
                "ar_levant": "ممكن بزيت نباتي",
                "id": "Bisa pakai minyak nabati",
                "ms": "Boleh guna minyak sayur",
                "en": "Can cook in veg oil",
                "ko": "식용유로 따로 가능",
            },
        },
    ),
    "mirin": (
        {
            "tone": "safe",
            "label_ko": "아니요, 술 안 넣어요",
            "reply_ko": "아니요, 맛술이나 술은 안 들어가요",
            "label_tourist": {
                "ar_msa": "لا، بلا كحول طبخ",
                "ar_gulf": "لا، بدون كحول طبخ",
                "ar_egypt": "لا، من غير كحول",
                "ar_levant": "لا، بلا كحول طبخ",
                "id": "Tanpa alkohol masak",
                "ms": "Tiada alkohol masakan",
                "en": "No cooking alcohol",
                "ko": "아니요, 술 안 넣어요",
            },
        },
        {
            "tone": "risk",
            "label_ko": "네, 맛술 들어가요",
            "reply_ko": "네, 양념에 맛술이 들어가요",
            "label_tourist": {
                "ar_msa": "نعم، فيه ميرين",
                "ar_gulf": "إيه، فيه ميرين",
                "ar_egypt": "أيوة، فيه ميرين",
                "ar_levant": "إيه، فيه ميرين",
                "id": "Ya, pakai mirin",
                "ms": "Ya, guna mirin",
                "en": "Yes, mirin used",
                "ko": "네, 맛술 들어가요",
            },
        },
        {
            "tone": "opt",
            "label_ko": "술 빼고 가능해요",
            "reply_ko": "맛술 빼고 조리해드릴 수 있어요",
            "label_tourist": {
                "ar_msa": "يمكن بلا ميرين",
                "ar_gulf": "نقدر نشيل الميرين",
                "ar_egypt": "ممكن من غير ميرين",
                "ar_levant": "ممكن بلا ميرين",
                "id": "Bisa tanpa mirin",
                "ms": "Boleh tanpa mirin",
                "en": "Can omit mirin",
                "ko": "술 빼고 가능해요",
            },
        },
    ),
    "cross_contamination": (
        {
            "tone": "safe",
            "label_ko": "아니요, 따로 써요",
            "reply_ko": "아니요, 돼지고기 조리 도구와 따로 써요",
            "label_tourist": {
                "ar_msa": "أدوات منفصلة",
                "ar_gulf": "أدوات منفصلة",
                "ar_egypt": "أدوات منفصلة",
                "ar_levant": "أدوات منفصلة",
                "id": "Alat terpisah",
                "ms": "Alat berasingan",
                "en": "Separate cookware",
                "ko": "아니요, 따로 써요",
            },
        },
        {
            "tone": "risk",
            "label_ko": "네, 같이 써요",
            "reply_ko": "네, 돼지고기 조리하던 불판과 솥을 같이 써요",
            "label_tourist": {
                "ar_msa": "نعم، مشتركة",
                "ar_gulf": "إيه، مشتركة",
                "ar_egypt": "أيوة، مشتركة",
                "ar_levant": "إيه، مشتركة",
                "id": "Ya, dipakai bersama",
                "ms": "Ya, dikongsi",
                "en": "Yes, shared with pork",
                "ko": "네, 같이 써요",
            },
        },
        {
            "tone": "opt",
            "label_ko": "새 팬·따로 조리 가능",
            "reply_ko": "요청하시면 따로 조리해드릴 수 있어요",
            "label_tourist": {
                "ar_msa": "يمكن طهيه منفصلاً",
                "ar_gulf": "نقدر نطبخه لحاله",
                "ar_egypt": "ممكن يتعمل لوحده",
                "ar_levant": "ممكن ينطبخ لحاله",
                "id": "Bisa dimasak terpisah",
                "ms": "Boleh dimasak asing",
                "en": "Can cook separately",
                "ko": "새 팬·따로 조리 가능",
            },
        },
    ),
    "beef_dashida": (
        {
            "tone": "safe",
            "label_ko": "아니요, 해물 육수만",
            "reply_ko": "아니요, 소고기 다시다 안 쓰고 해물 육수만 써요",
            "label_tourist": {
                "ar_msa": "لا، مرق بحري فقط",
                "ar_gulf": "لا، مرقة بحرية بس",
                "ar_egypt": "لا، شوربة سمك بس",
                "ar_levant": "لا، مرقة بحرية بس",
                "id": "Tanpa dashida sapi",
                "ms": "Tiada dashida lembu",
                "en": "No beef seasoning",
                "ko": "아니요, 해물 육수만",
            },
        },
        {
            "tone": "opt",
            "label_ko": "네, 소고기 다시다",
            "reply_ko": "네, 소고기 다시다가 들어가요",
            "label_tourist": {
                "ar_msa": "نعم، توابل بقر",
                "ar_gulf": "إيه، بهارات بقر",
                "ar_egypt": "أيوة، بهارات لحمة",
                "ar_levant": "إيه، بهارات بقر",
                "id": "Ya, pakai dashida sapi",
                "ms": "Ya, guna dashida lembu",
                "en": "Yes, beef dashida",
                "ko": "네, 소고기 다시다",
            },
        },
        {
            "tone": "opt",
            "label_ko": "빼고 해드릴 수 있어요",
            "reply_ko": "다시다 빼고 해드릴 수 있어요",
            "label_tourist": {
                "ar_msa": "يمكن بدونه",
                "ar_gulf": "نقدر بدونه",
                "ar_egypt": "ممكن من غيره",
                "ar_levant": "ممكن بدونه",
                "id": "Bisa tanpa dashida",
                "ms": "Boleh tanpa dashida",
                "en": "Can omit seasoning",
                "ko": "빼고 해드릴 수 있어요",
            },
        },
    ),
    "spicy": (
        {
            "tone": "safe",
            "label_ko": "안 매워요",
            "reply_ko": "아니요, 안 매워요",
            "label_tourist": {
                "ar_msa": "غير حار",
                "ar_gulf": "مو حار",
                "ar_egypt": "مش حراق",
                "ar_levant": "مو حار",
                "id": "Tidak pedas",
                "ms": "Tidak pedas",
                "en": "Not spicy",
                "ko": "안 매워요",
            },
        },
        {
            "tone": "opt",
            "label_ko": "조금 매워요",
            "reply_ko": "조금 매운 편이에요",
            "label_tourist": {
                "ar_msa": "حار قليلاً",
                "ar_gulf": "حار شوي",
                "ar_egypt": "حراق شوية",
                "ar_levant": "حار شوي",
                "id": "Agak pedas",
                "ms": "Agak pedas",
                "en": "Mildly spicy",
                "ko": "조금 매워요",
            },
        },
        {
            "tone": "risk",
            "label_ko": "많이 매워요",
            "reply_ko": "많이 매운 편이에요",
            "label_tourist": {
                "ar_msa": "حار جداً",
                "ar_gulf": "حار وايد",
                "ar_egypt": "حراق أوي",
                "ar_levant": "حار كتير",
                "id": "Sangat pedas",
                "ms": "Sangat pedas",
                "en": "Very spicy",
                "ko": "많이 매워요",
            },
        },
        {
            "tone": "opt",
            "label_ko": "안 맵게 가능해요",
            "reply_ko": "안 맵게 해드릴 수 있어요",
            "label_tourist": {
                "ar_msa": "يمكن بلا فلفل",
                "ar_gulf": "نقدر نخليه مو حار",
                "ar_egypt": "ممكن مش حراق",
                "ar_levant": "ممكن بدون حد",
                "id": "Bisa tidak pedas",
                "ms": "Boleh kurang pedas",
                "en": "Can make mild",
                "ko": "안 맵게 가능해요",
            },
        },
    ),
    "seafood_allergy": (
        {
            "tone": "safe",
            "label_ko": "갑각류 안 들어가요",
            "reply_ko": "아니요, 새우나 게 같은 갑각류는 안 들어가요",
            "label_tourist": {
                "ar_msa": "بلا قشريات",
                "ar_gulf": "بدون قشريات",
                "ar_egypt": "من غير جمبري أو كابوريا",
                "ar_levant": "بلا قشريات",
                "id": "Tanpa kerang/udang",
                "ms": "Tiada kerang/udang",
                "en": "No shellfish",
                "ko": "갑각류 안 들어가요",
            },
        },
        {
            "tone": "risk",
            "label_ko": "네, 새우·게 들어가요",
            "reply_ko": "네, 새우나 게 같은 갑각류가 들어가요",
            "label_tourist": {
                "ar_msa": "نعم، فيه قشريات",
                "ar_gulf": "إيه، فيه قشريات",
                "ar_egypt": "أيوة، فيه قشريات",
                "ar_levant": "إيه، فيه قشريات",
                "id": "Ya, ada kerang/udang",
                "ms": "Ya, ada kerang/udang",
                "en": "Yes, has shellfish",
                "ko": "네, 새우·게 들어가요",
            },
        },
        {
            "tone": "opt",
            "label_ko": "빼고 해드릴 수 있어요",
            "reply_ko": "갑각류는 빼고 해드릴 수 있어요",
            "label_tourist": {
                "ar_msa": "يمكن إزالتها",
                "ar_gulf": "نقدر نشيلها",
                "ar_egypt": "ممكن يتشال",
                "ar_levant": "منقدر نشيلها",
                "id": "Bisa tanpa itu",
                "ms": "Boleh buang",
                "en": "Can leave it out",
                "ko": "빼고 해드릴 수 있어요",
            },
        },
    ),
    "remove_risk": (
        {
            "tone": "safe",
            "label_ko": "네, 빼고 가능해요",
            "reply_ko": "네, 빼고 해드릴 수 있어요",
            "label_tourist": {
                "ar_msa": "نعم، ممكن إزالته",
                "ar_gulf": "إيه، نقدر نشيله",
                "ar_egypt": "أيوة، ممكن نشيله",
                "ar_levant": "إيه، منقدر نشيله",
                "id": "Ya, bisa dihilangkan",
                "ms": "Ya, boleh buang",
                "en": "Yes, can leave out",
                "ko": "네, 빼고 가능해요",
            },
        },
        {
            "tone": "risk",
            "label_ko": "죄송해요, 못 빼요",
            "reply_ko": "이미 양념에 섞여 있어서 못 빼드려요",
            "label_tourist": {
                "ar_msa": "لا يمكن إزالته",
                "ar_gulf": "للأسف ما نقدر نشيله",
                "ar_egypt": "للأسف ما ينفعش",
                "ar_levant": "للأسف ما منقدر",
                "id": "Tidak bisa dihilangkan",
                "ms": "Tidak boleh buang",
                "en": "Cannot remove",
                "ko": "죄송해요, 못 빼요",
            },
        },
        {
            "tone": "opt",
            "label_ko": "원래 안 들어가요",
            "reply_ko": "아니요, 원래 안 들어가요",
            "label_tourist": {
                "ar_msa": "غير موجود أصلاً",
                "ar_gulf": "أصلاً مو موجود",
                "ar_egypt": "أصلاً مش موجود",
                "ar_levant": "أصلاً مو موجود",
                "id": "Memang tidak dipakai",
                "ms": "Memang tiada",
                "en": "Not used anyway",
                "ko": "원래 안 들어가요",
            },
        },
    ),
    "general_ingredients": (
        {
            "tone": "safe",
            "label_ko": "해물·채소만 들어가요",
            "reply_ko": "해산물과 채소만 들어가고 돼지고기와 술은 안 써요",
            "label_tourist": {
                "ar_msa": "بحري وخضار فقط",
                "ar_gulf": "بحري وخضار بس",
                "ar_egypt": "بحري وخضار بس",
                "ar_levant": "بحري وخضار بس",
                "id": "Hanya seafood & sayur",
                "ms": "Makanan laut & sayur sahaja",
                "en": "Seafood & veg only",
                "ko": "해물·채소만 들어가요",
            },
        },
        {
            "tone": "opt",
            "label_ko": "소고기·닭고기 포함",
            "reply_ko": "돼지고기는 아니고 소고기나 닭고기가 들어가요",
            "label_tourist": {
                "ar_msa": "يحتوي على بقر/دجاج",
                "ar_gulf": "فيه لحم بقر أو دجاج",
                "ar_egypt": "فيه لحمة أو فراخ",
                "ar_levant": "فيه بقر أو دجاج",
                "id": "Ada sapi/ayam",
                "ms": "Ada lembu/ayam",
                "en": "Contains beef/chicken",
                "ko": "소고기·닭고기 포함",
            },
        },
        {
            "tone": "risk",
            "label_ko": "돼지고기·맛술 포함",
            "reply_ko": "네, 돼지고기나 맛술이 들어가요",
            "label_tourist": {
                "ar_msa": "فيه خنزير أو كحول طبخ",
                "ar_gulf": "فيه خنزير أو ميرين",
                "ar_egypt": "فيه خنزير أو ميرين",
                "ar_levant": "فيه خنزير أو ميرين",
                "id": "Ada babi/mirin",
                "ms": "Ada babi/mirin",
                "en": "Has pork or mirin",
                "ko": "돼지고기·맛술 포함",
            },
        },
        {
            "tone": "opt",
            "label_ko": "빼고 조절 가능해요",
            "reply_ko": "의심 재료는 빼고 해드릴 수 있어요",
            "label_tourist": {
                "ar_msa": "يمكن تعديل المكوّنات",
                "ar_gulf": "نقدر نعدّل المكونات",
                "ar_egypt": "ممكن نعدّل المكونات",
                "ar_levant": "منقدر نعدّل المكونات",
                "id": "Bisa disesuaikan",
                "ms": "Boleh diubah suai",
                "en": "Can customize",
                "ko": "빼고 조절 가능해요",
            },
        },
    ),
}
DEFAULT_REPLY_OPTIONS_BY_INTENT["cooking_oil"] = DEFAULT_REPLY_OPTIONS_BY_INTENT["lard"]
DEFAULT_REPLY_OPTIONS_BY_INTENT["vinegar_alcohol"] = DEFAULT_REPLY_OPTIONS_BY_INTENT["mirin"]
DEFAULT_REPLY_OPTIONS_BY_INTENT["ferment_alcohol"] = DEFAULT_REPLY_OPTIONS_BY_INTENT["mirin"]


def _scrub_halal_claim(text: str) -> str:
    return re.sub(r"(حلال|halal|할랄)", "—", (text or "").strip(), flags=re.IGNORECASE)


def default_reply_options_for_intent(intent: str, target_lang: str = "ar_gulf") -> list[dict[str, str]]:
    """Return tailored fallback merchant quick-reply options for a question intent."""
    if target_lang not in LANG_PROFILES:
        target_lang = "ar_gulf"
    raw_opts = DEFAULT_REPLY_OPTIONS_BY_INTENT.get(intent) or DEFAULT_REPLY_OPTIONS_BY_INTENT["general_ingredients"]
    out: list[dict[str, str]] = []
    for opt in raw_opts:
        labels = opt["label_tourist"]
        tourist_lbl = labels.get(target_lang) or labels.get("en") or opt["label_ko"]
        out.append(
            {
                "tone": opt["tone"],
                "label_ko": opt["label_ko"],
                "label_tourist": _scrub_halal_claim(tourist_lbl),
                "reply_ko": opt["reply_ko"],
            }
        )
    return out


def _sanitize_reply_options(
    raw_options: Any,
    fallback_intent: str,
    target_lang: str,
) -> tuple[list[dict[str, str]], str]:
    """Validate 2-4 model-generated options, falling back only if malformed/empty."""
    if isinstance(raw_options, list):
        cleaned: list[dict[str, str]] = []
        valid_tones = {"safe", "opt", "risk"}
        for entry in raw_options[:4]:
            if not isinstance(entry, dict):
                continue
            label_ko = str(entry.get("label_ko") or "").strip()
            reply_ko = str(entry.get("reply_ko") or label_ko).strip()
            if not label_ko or not reply_ko:
                continue
            tone = str(entry.get("tone") or "opt").strip().lower()
            if tone not in valid_tones:
                tone = "opt"
            label_tourist = _scrub_halal_claim(str(entry.get("label_tourist") or label_ko))
            cleaned.append(
                {
                    "tone": tone,
                    "label_ko": label_ko[:40],
                    "label_tourist": label_tourist[:60],
                    "reply_ko": reply_ko[:120],
                }
            )
        if 2 <= len(cleaned) <= 4:
            return cleaned, "model"
    return default_reply_options_for_intent(fallback_intent, target_lang), "fallback"


# Web-search grounded real Jeju restaurant menus (no double middle-dots for Hallmark rule 63)
SAMPLE_MENU_BOARDS: list[dict[str, Any]] = [
    {
        "id": "woojin",
        "shop_name": "우진해장국 (제주시)",
        "area": "제주시 서사로",
        "raw_menu": "고사리육개장 11,000\n몸국 11,000\n녹두빈대떡 17,000",
    },
    {
        "id": "sunok",
        "shop_name": "순옥이네명가 (도두동)",
        "area": "제주시 도공로",
        "raw_menu": "전복물회 18,000\n성게미역국(구살국) 16,000\n전복뚝배기 16,000\n전복죽 15,000",
    },
    {
        "id": "jamae_noodle",
        "shop_name": "자매국수 동문국수",
        "area": "제주시 항골남길",
        "raw_menu": "고기국수 10,000\n비빔국수 10,000\n멸치국수 8,000\n돔베고기 30,000\n보말칼국수 11,000",
    },
    {
        "id": "olle_galchi",
        "shop_name": "올레 갈치향토식당",
        "area": "서귀포 올레시장",
        "raw_menu": "갈치조림 18,000\n객주리조림 30,000\n각재기국 11,000\n고등어구이 15,000\n옥돔구이 25,000",
    },
    {
        "id": "dongmun_snack",
        "shop_name": "동문시장 떡간식",
        "area": "제주시 동문시장",
        "raw_menu": "수애(제주순대) 7,000\n빙떡 1,500\n오메기떡(10개) 11,000\n상애떡 4,000\n쉰다리 4,000",
    },
    {
        "id": "black_pork",
        "shop_name": "연동 흑돼지 구이집",
        "area": "제주시 연동",
        "raw_menu": "흑돼지 오겹살 22,000\n멜젓(추가) 2,000\n김치찌개(돼지) 9,000\n된장찌개 8,000\n계란찜 5,000",
    },
]

MERCHANT_SAMPLE_REPLIES: list[dict[str, str]] = [
    {
        "label": "안심 답변 (멸치만)",
        "jeju": "아니, 멸치랑 다시마만 놩 끓여신디 돗 육수 안 들엄수다!",
    },
    {
        "label": "위험 답변 (돼지 혼합)",
        "jeju": "우리 집은 고기국수 돗뼈 육수 쪼끔 섞언 끓임수다.",
    },
    {
        "label": "혼합 위험 (맛술 포함)",
        "jeju": "돗고기는 안 들엄수다, 맛술은 쪼끔 놩수다.",
    },
    {
        "label": "조건부 (빼고 가능)",
        "jeju": "원래 맛술 쪼끔 들어가긴 햄수다. 빼곡 맑게 해줄 수 이수다!",
    },
    {
        "label": "안심 답변 (식용유만)",
        "jeju": "우리 집 빙떡은 돗기름 안 씀수다, 식용유만 씀수다.",
    },
]


def _match_menu_entry(line: str) -> JejuFoodEntry | None:
    for entry in ALL_MENU_ITEMS:
        if any(alias in line for alias in entry.aliases):
            return entry
    return None


def scan_menu_board(
    raw_menu_text: str,
    target_lang: str = "ar_gulf",
    strictness: str = "standard",
    translator_fn: Any = None,
) -> dict[str, Any]:
    """Step 1: Parse a photographed/pasted Jeju menu board into tappable dish cards."""
    if target_lang not in LANG_PROFILES:
        target_lang = "ar_gulf"
    lang = LANG_PROFILES[target_lang]

    lines = [ln.strip() for ln in raw_menu_text.splitlines() if ln.strip()]
    items: list[dict[str, Any]] = []

    for idx, line in enumerate(lines, start=1):
        price_match = re.search(r"(\d{1,3}(?:,\d{3})+|\d{4,6})\s*원?", line)
        price = price_match.group(0) if price_match else ""
        dish_text = re.sub(r"(\d{1,3}(?:,\d{3})+|\d{4,6})\s*원?", "", line).strip(" -·:/")

        entry = _match_menu_entry(dish_text)
        # Hard pork keyword check even if menu entry is custom (e.g. 김치찌개(돼지))
        hard_pork_kw = any(k in dish_text for k in ("돼지", "흑돼지", "오겹살", "삼겹살", "라드", "돈지"))

        if entry and not (hard_pork_kw and entry.category != "hidden_pork"):
            if entry.category == "hidden_pork":
                traffic = "red"
                suggested_questions: list[dict[str, str]] = []
            else:
                traffic = "yellow"
                suggested_questions = [
                    {
                        "id": q.id,
                        "risk_type": q.risk_type,
                        "tourist_text": QUESTION_AMMIYA_MAP.get(q.id, {}).get(target_lang, q.korean_card),
                        "merchant_korean": q.korean_card,
                        "merchant_jeju": q.jeju_hint,
                        "reply_options": default_reply_options_for_intent(q.id, target_lang),
                    }
                    for q in entry.questions
                ]

            items.append(
                {
                    "index": idx,
                    "id": entry.id,
                    "raw_line": line,
                    "menu_name": dish_text or entry.jeju_term,
                    "price": price,
                    "jeju_term": entry.jeju_term,
                    "standard_ko": entry.standard_ko,
                    "traffic_light": traffic,
                    "mistranslation_trap": entry.mistranslation_trap,
                    "localized_summary": entry.localized_notes[target_lang],
                    "suggested_questions": suggested_questions,
                }
            )
        else:
            model_tr: str | None = None
            tr_source = "jeju_food_kb_rule"
            if translator_fn is not None and dish_text:
                try:
                    std_out, src_out = translator_fn(dish_text)
                    if std_out and std_out.strip():
                        model_tr = std_out.strip()
                        tr_source = src_out or "jeju_model"
                except Exception:
                    model_tr = None
            eval_res = evaluate_menu_input(
                dish_text,
                strictness=strictness,
                target_lang=target_lang,
                model_translation=model_tr,
            )
            items.append(
                {
                    "index": idx,
                    "id": f"custom_{idx}",
                    "raw_line": line,
                    "menu_name": dish_text,
                    "price": price,
                    "jeju_term": dish_text,
                    "standard_ko": eval_res["normalized_korean"],
                    "translation_source": tr_source,
                    "traffic_light": eval_res["traffic_light"],
                    "mistranslation_trap": (
                        "제주어 모델 정규화 후 돼지고기 원재료 감지 — 섭취 불가"
                        if eval_res["traffic_light"] == "red" and model_tr
                        else "메뉴명에 돼지고기 원재료 명시 — 섭취 불가"
                        if eval_res["traffic_light"] == "red"
                        else "DB 미등록 메뉴 — 추측하지 않고 주방 확인 질문 자동 생성"
                    ),
                    "localized_summary": eval_res["localized_output"]["notes"][0],
                    "suggested_questions": [
                        {
                            "id": q["id"],
                            "risk_type": q["risk_type"],
                            "tourist_text": QUESTION_AMMIYA_MAP.get(q["id"], {}).get(target_lang, q["korean_card"]),
                            "merchant_korean": q["korean_card"],
                            "merchant_jeju": q["jeju_hint"],
                            "reply_options": default_reply_options_for_intent(q["id"], target_lang),
                        }
                        for q in eval_res["kitchen_questions"]
                    ],
                }
            )

    counts = {
        "red": sum(1 for it in items if it["traffic_light"] == "red"),
        "yellow": sum(1 for it in items if it["traffic_light"] == "yellow"),
        "green": sum(1 for it in items if it["traffic_light"] == "green"),
    }
    safe_alternatives = [
        {
            "index": it["index"] - 1,
            "id": it["id"],
            "menu_name": it["menu_name"],
            "standard_ko": it["standard_ko"],
            "traffic_light": it["traffic_light"],
        }
        for it in items
        if it["traffic_light"] != "red"
    ]

    return {
        "target_lang": {
            "code": lang["code"],
            "name": lang["name"],
            "dir": lang["dir"],
            "lang_attr": lang["lang_attr"],
        },
        "summary_counts": counts,
        "safe_alternatives": safe_alternatives,
        "halal_claim_blocked": True,
        "disclaimer": lang["disclaimer"],
        "items": items,
    }


def _detect_tourist_intent(text: str) -> str:
    """Minimal offline fallback intent classifier (never hijacks open meat questions)."""
    lowered = text.lower()
    if any(k in lowered for k in ("بدون", "شيل", "tanpa", "omit", "remove", "without", "빼고", "빼달", "빼줄")):
        return "remove_risk"
    if any(
        k in lowered
        for k in (
            "أي نوع",
            "اي نوع",
            "ما نوع",
            "شو نوع",
            "ايه نوع",
            "إيه نوع",
            "نوع اللحم",
            "نوع اللحمة",
            "what kind of meat",
            "which meat",
            "what meat",
            "jenis daging",
            "어떤 고기",
            "무슨 고기",
            "고기 종류",
        )
    ):
        return "meat_type"
    if any(k in lowered for k in ("حار", "سبايسي", "فلفل", "pedas", "spicy", "맵", "안 맵", "덜 맵", "순한")):
        return "spicy"
    if any(k in lowered for k in ("حساسية", "قشريات", "روبيان", "alergi", "allergy", "shellfish", "알레르기", "새우", "갑각류")):
        return "seafood_allergy"
    if any(k in lowered for k in ("شحم", "دهن", "زيت", "صاج", "lemak", "lard", "oil", "기름", "라드")):
        return "lard"
    if any(k in lowered for k in ("كحول", "ميرين", "سوجو", "خل", "جيلاتين", "تخمير", "ماكغولي", "mirin", "alkohol", "alcohol", "gelatin", "맛술", "미림", "소주", "술", "주정", "젤라틴", "막걸리")):
        return "mirin"
    if any(k in lowered for k in ("شواية", "قدر", "حلة", "طنجرة", "مقلاة", "panci", "periuk", "grill", "pot", "shared", "불판", "같이", "교차", "국자", "솥")):
        return "cross_contamination"
    if any(k in lowered for k in ("داشيدا", "بقر", "بهارات لحم", "dashida", "lembu", "beef", "다시다", "소고기")):
        return "beef_dashida"
    if any(k in lowered for k in ("خنزير", "babi", "pork", "돼지", "돗", "육수", "broth")):
        return "pork_broth"
    return "general_ingredients"


def _analyze_merchant_reply(standard_ko: str, raw_jeju: str) -> tuple[str, str]:
    """Clause-level safety analyzer for Jeju/Korean merchant replies.

    Splits mixed replies (e.g. "돗고기는 안 들엄수다, 맛술은 쪼끔 놩수다") so a
    negation in clause 1 never masks a confirmed risk in clause 2.
    """
    combined = normalize_jeju_text_rule(raw_jeju) if raw_jeju else standard_ko
    # Merge decoded standard Korean if it came from MLX model with extra fidelity
    if standard_ko and standard_ko != raw_jeju:
        text_for_clauses = standard_ko
    else:
        text_for_clauses = combined

    # Conditional customization offered -> yellow (never when merchant refuses customization)
    refusal_markers = ("못 ", "못해", "못드", "못 빼", "못빼", "안 돼", "안 되", "안 뒈", "어렵", "어려", "불가")
    has_refusal = any(r in text_for_clauses or r in combined for r in refusal_markers)
    if not has_refusal and any(
        k in text_for_clauses or k in combined
        for k in ("빼고", "빼곡", "빼줄", "빼서", "빼달", "따로 해줄", "안 넣고 해줄", "빼고 해줄 수 있어요")
    ):
        return ("yellow", "can_customize")

    # Non-dietary sold-out / menu-availability reply must NEVER be misclassified as "safe"
    sold_out_kw = ("다 팔", "품절", "매진", "떨어졌", "다 나갔")
    if any(k in text_for_clauses or k in combined for k in sold_out_kw):
        return ("yellow", "needs_followup")

    # Split into clauses on punctuation or contrast conjunctions
    clauses = [
        c.strip()
        for c in re.split(r"[,.;!?\n]+|(?:는데|지만|근데|그러나|대신)\s*", text_for_clauses)
        if c.strip()
    ]
    if not clauses:
        clauses = [text_for_clauses]

    pork_kw = ("돼지고기", "돼지뼈", "돼지 육수", "돼지", "돗고기", "돗궤기", "돗뼈", "돗 육수", "도새기")
    lard_kw = ("돼지기름", "돼지비계", "돗기름", "돗비계", "라드", "돈지")
    alcohol_kw = ("맛술", "미림", "소주", "술", "막걸리", "누룩", "주정", "알코올")
    non_pork_meat_kw = ("소고기", "쇠고기", "한우", "닭고기", "닭", "양고기", "오리고기")
    cross_kw = (
        "같이 씁",
        "같이 씀",
        "같이 써",
        "같이 쓰",
        "같이 삶",
        "같이 굽",
        "같은 불판",
        "같은 솥",
        "같은 기름",
        "고기국수랑",
        "돼지고기랑",
    )

    neg_markers = (
        "안 들어",
        "안 들었",
        "안 들엄",
        "안 넣",
        "안 씁",
        "안 씀",
        "안 써",
        "안 쓰",
        "안 놩",
        "하나도 안",
        "아니요",
        "아니고",
        "아니",
        "없습",
        "없어",
        "없수다",
        "식용유만",
        "카놀라유로만",
        "멸치만",
        "멸치랑 다시마만",
        "해물만",
        "생선만",
    )
    pos_risk_markers = ("들어가", "들었", "넣었", "넣습", "넣어", "섞어", "섞였", "씁니다", "써요", "굽어요", "굽습", "조금", "쪼끔", "네,", "네 ")
    explicit_neg_verbs = ("안 들어", "안 들었", "안 넣", "안 씁", "안 씀", "안 써", "안 쓰", "없")

    detected_risks: list[str] = []
    saw_non_pork_meat = False
    whole_norm = re.sub(r"[.!?,~\s]+", " ", text_for_clauses).strip()
    saw_generic_yes = (
        "네, 들어가요" in text_for_clauses
        or whole_norm in ("네", "예", "들어가요", "네 들어가요", "예 들어가요")
    )
    saw_explicit_safe = False

    for cl in clauses:
        has_neg = any(n in cl for n in neg_markers)
        has_pos = any(p in cl for p in pos_risk_markers) and not any(v in cl for v in explicit_neg_verbs)
        has_explicit_neg = any(v in cl for v in explicit_neg_verbs)

        if any(k in cl for k in cross_kw) and not has_neg:
            detected_risks.append("cross")
        elif any(k in cl for k in lard_kw):
            if has_neg and not has_pos:
                saw_explicit_safe = True
            else:
                detected_risks.append("lard")
        elif any(k in cl for k in alcohol_kw):
            if has_neg and not has_pos:
                saw_explicit_safe = True
            else:
                detected_risks.append("alcohol")
        elif any(k in cl for k in pork_kw):
            # Handle contrastive clause like "돼지고기는 아니고 소고기나 닭고기가 들어가요"
            if any(m in cl for m in non_pork_meat_kw) and any(c in cl for c in ("아니고", "아니라", "말고")):
                saw_non_pork_meat = True
            elif has_neg and not has_pos:
                saw_explicit_safe = True
            else:
                detected_risks.append("pork")
        elif any(k in cl for k in non_pork_meat_kw):
            if has_explicit_neg and not has_pos:
                saw_explicit_safe = True
            else:
                saw_non_pork_meat = True
        elif cl.strip() == "들어가요" and not has_neg:
            saw_generic_yes = True
        elif has_neg:
            saw_explicit_safe = True

    if "cross" in detected_risks:
        return ("red", "confirmed_cross")
    if "pork" in detected_risks:
        return ("red", "confirmed_pork")
    if "lard" in detected_risks:
        return ("red", "confirmed_lard")
    if "alcohol" in detected_risks:
        return ("red", "confirmed_alcohol")
    if saw_non_pork_meat:
        return ("yellow", "confirmed_non_pork_meat")
    if saw_generic_yes:
        return ("red", "confirmed_pork")
    if saw_explicit_safe:
        return ("green", "confirmed_free")
    return ("yellow", "needs_followup")


MERCHANT_REPLY_TEMPLATES: dict[str, dict[str, str]] = {
    "confirmed_free": {
        "ar_msa": "أكّد صاحب المطعم عدم استخدام لحم الخنزير أو كحول الطبخ — يمكنك الطلب باطمئنان.",
        "ar_gulf": "صاحب المطعم أكد: ما فيه لحم خنزير ولا كحول طبخ — تقدر تطلب وأنت مرتاح!",
        "ar_egypt": "صاحب المطعم أكد إنه من غير لحم خنزير ولا كحول طبخ — اطلب وأنت مطمّن!",
        "ar_levant": "صاحب المطعم أكد: ما فيه لحم خنزير ولا كحول طبخ — فيك تطلب وأنت مرتاح!",
        "id": "Pemilik mengonfirmasi: tidak memakai babi maupun alkohol masak — aman sesuai filter Anda!",
        "ms": "Peniaga mengesahkan: tiada babi dan tiada alkohol masakan — selamat untuk dipesan!",
        "en": "Merchant confirmed: no pork or cooking alcohol is used — safe to order for your criteria!",
        "ko": "주방 확인 완료: 돼지고기와 조리용 술이 들어가지 않아 안심하고 주문할 수 있습니다.",
    },
    "confirmed_pork": {
        "ar_msa": "تنبيه: أكّد صاحب المطعم احتواء الطبق على لحم أو مرق خنزير — يُنصح بتجنّبه واختيار طبق بحري آخر.",
        "ar_gulf": "تنبيه: صاحب المطعم أكد إن الطبق فيه لحم أو مرق خنزير — تجنّبه واختار خيار بحري ثاني.",
        "ar_egypt": "خد بالك: صاحب المطعم أكد إن الأكلة فيها لحم أو شوربة خنزير — بلاش منها واختار سمك أحسن.",
        "ar_levant": "انتبه: صاحب المطعم أكد إن الطبق فيه لحم أو مرقة خنزير — تجنّبه واختار خيار بحري تاني.",
        "id": "Peringatan: pemilik mengonfirmasi hidangan mengandung daging atau kaldu babi — sebaiknya hindari.",
        "ms": "Amaran: peniaga mengesahkan hidangan mengandungi daging atau stok babi — elakkan.",
        "en": "Warning: the merchant confirmed pork meat or pork broth is used — best to avoid this dish.",
        "ko": "주의: 주방 확인 결과 돼지고기 또는 돼지 육수가 들어갑니다. 다른 해산물 메뉴를 선택하세요.",
    },
    "confirmed_alcohol": {
        "ar_msa": "تنبيه: على الرغم من خلوّه من لحم الخنزير، أكّد المطبخ إضافة كحول الطبخ (الميرين أو السوجو) — يُرجى الانتباه وفق معيارك.",
        "ar_gulf": "تنبيه: حتى لو بدون لحم خنزير، صاحب المطعم قال إن فيه كحول طبخ (ميرين أو سوجو) — انتبه حسب معيارك!",
        "ar_egypt": "خد بالك: حتى لو من غير خنزير، صاحب المطعم قال فيه كحول طبخ (ميرين أو سوجو) — بلاش لو بتتجنبه!",
        "ar_levant": "انتبه: حتى لو بدون لحم خنزير، صاحب المطعم قال فيه كحول طبخ (ميرين أو سوجو) — انتبه حسب معيارك!",
        "id": "Peringatan: meski tanpa babi, dapur memakai alkohol masak (mirin/soju) — hindari jika Anda menghindarinya.",
        "ms": "Amaran: walaupun tanpa babi, dapur menggunakan alkohol masakan (mirin/soju) — sila elakkan.",
        "en": "Warning: even without pork, the kitchen confirmed cooking alcohol (mirin/soju) is added.",
        "ko": "주의: 돼지고기는 없지만 조리용 술(맛술·미림·소주)이 들어가는 것으로 확인되었습니다.",
    },
    "confirmed_lard": {
        "ar_msa": "تنبيه: يستخدم المطبخ شحم الخنزير (اللارد) في الطهي أو دهن الصاج — يُنصح بتجنّب هذا الطبق.",
        "ar_gulf": "تنبيه: المطبخ يستخدم شحم خنزير (لارد) في الطبخ أو دهن الصاج — تجنّب هذا الطبق.",
        "ar_egypt": "خد بالك: المطبخ بيستعمل دهن خنزير في القلي أو على الصاج — الأفضل تبعد عنه.",
        "ar_levant": "انتبه: المطبخ بيستخدم دهن خنزير بالقلي أو عالصاج — تجنّب هاد الطبق.",
        "id": "Peringatan: dapur memakai lemak babi (lard) untuk memasak/mengoles wajan — sebaiknya hindari.",
        "ms": "Amaran: dapur menggunakan lemak babi (lard) semasa memasak — sila elakkan.",
        "en": "Warning: the kitchen confirmed pork fat (lard) is used for cooking or greasing the griddle.",
        "ko": "주의: 조리나 철판 코팅에 돼지기름(라드)을 사용하는 것으로 확인되었습니다.",
    },
    "confirmed_cross": {
        "ar_msa": "تنبيه: يستخدم المطبخ الشواية أو القدر نفسه لطهي لحم الخنزير — يوجد احتمال للتلوث المتبادل.",
        "ar_gulf": "تنبيه: المطبخ يستخدم نفس الشواية أو القدر للحم الخنزير — فيه احتمال تلوث متبادل.",
        "ar_egypt": "خد بالك: المطبخ بيستخدم نفس الحلة أو الشواية للخنزير — ممكن يحصل تلوث.",
        "ar_levant": "انتبه: المطبخ بيستخدم نفس الطنجرة أو الشواية للحم الخنزير — في احتمال تلوث متبادل.",
        "id": "Peringatan: panci atau panggangan dipakai bersama daging babi — ada risiko kontaminasi silang.",
        "ms": "Amaran: periuk atau pemanggang dikongsi dengan daging babi — risiko pencemaran silang.",
        "en": "Warning: the same pot, grill, or oil is shared with pork — cross-contamination risk.",
        "ko": "주의: 돼지고기 조리 도구(불판·솥·국자)를 함께 사용하여 교차오염 우려가 있습니다.",
    },
    "can_customize": {
        "ar_msa": "خبر سار: أفاد صاحب المطعم بإمكانية تحضير الطبق دون كحول الطبخ أو المكوّن المشبوه عند الطلب.",
        "ar_gulf": "خبر حلو: صاحب المطعم قال يقدر يجهّزه لك بدون كحول طبخ أو الإضافة المشبوهة لو طلبت!",
        "ar_egypt": "خبر حلو: صاحب المطعم قال ممكن يعملهولك من غير كحول طبخ أو الإضافة دي لو طلبت مخصوص!",
        "ar_levant": "خبر حلو: صاحب المطعم قال بيقدر يعمله بدون كحول طبخ أو الإضافة المشبوهة إذا طلبت!",
        "id": "Kabar baik: pemilik mengatakan bisa memasaknya tanpa mirin/bahan berisiko jika diminta!",
        "ms": "Berita baik: peniaga boleh menyediakannya tanpa mirin/bahan berisiko atas permintaan!",
        "en": "Good news: the merchant says they can prepare it without cooking alcohol or the risky ingredient on request!",
        "ko": "조절 가능: 요청 시 맛술 등 의심 재료를 빼고 조리해 줄 수 있다고 확인되었습니다.",
    },
    "confirmed_non_pork_meat": {
        "ar_msa": "أفاد صاحب المطعم بعدم استخدام لحم الخنزير واستخدام لحم بقر أو دجاج أو لحم آخر — يُرجى التحقق من شهادة الذبح لأن المطعم غير معتمد رسمياً.",
        "ar_gulf": "صاحب المطعم قال ما فيه لحم خنزير، يستخدم لحم بقر أو دجاج أو لحم ثاني — تأكد من مصدر الذبح لأن المطعم بدون شهادة رسمية.",
        "ar_egypt": "صاحب المطعم قال إنه مش لحم خنزير، فيه لحمة بقري أو فراخ أو لحمة تانية — اتأكد من الذبح عشان مفيش شهادة رسمية.",
        "ar_levant": "صاحب المطعم قال ما فيه خنزير، فيه لحم بقر أو دجاج أو لحم تاني — تأكد من طريقة الذبح لأن المطعم مو معتمد رسمياً.",
        "id": "Pemilik menyatakan tidak memakai babi, tetapi memakai daging sapi/ayam/lainnya — status penyembelihan belum terverifikasi.",
        "ms": "Peniaga menyatakan tiada babi, tetapi menggunakan daging lembu/ayam/lain — status sembelihan belum disahkan.",
        "en": "Merchant says no pork is used, only beef, chicken, or another meat — slaughter certification is not verified.",
        "ko": "돼지고기는 아니지만 소고기·닭고기 등 다른 육류가 들어갑니다. 도축 인증 여부는 확인되지 않았습니다.",
    },
    "needs_followup": {
        "ar_msa": "يحتاج ردّ صاحب المطعم إلى مزيد من التوضيح — يُرجى السؤال مباشرة عمّا إذا كان يحتوي على لحم خنزير أو كحول.",
        "ar_gulf": "رد صاحب المطعم يحتاج تأكيد زيادة — اسأله مباشرة إذا فيه لحم خنزير أو كحول.",
        "ar_egypt": "رد صاحب المطعم لسه مش واضح كفاية — اسأله تاني عن لحم الخنزير والكحول.",
        "ar_levant": "جواب صاحب المطعم بدّه توضيح بسيط — تأكد منه عن لحم الخنزير والكحول.",
        "id": "Jawaban dapur belum sepenuhnya jelas — konfirmasi kembali soal babi dan alkohol masak.",
        "ms": "Jawapan peniaga perlukan pengesahan lanjut — tanya semula mengenai babi dan alkohol.",
        "en": "Merchant's reply needs one more check — please confirm pork and cooking alcohol explicitly.",
        "ko": "답변이 명확하지 않습니다. 돼지고기·돼지 육수·맛술 사용 여부를 다시 한 번 확인해 주세요.",
    },
}


def translate_dialogue_turn(
    speaker: str,
    text: str,
    target_lang: str = "ar_gulf",
    dish_name: str = "",
    tone: str = "jeju",
    model_translation: str | None = None,
    translation_source: str | None = None,
    free_translator_fn: Any = None,
    question_context: str = "",
    tourist_model_fn: Any = None,
    merchant_model_fn: Any = None,
) -> dict[str, Any]:
    """Step 3: Bidirectional Ammiya <-> Jeju dialect dialogue turn (model-first + safety guardrails)."""
    if target_lang not in LANG_PROFILES:
        target_lang = "ar_gulf"
    lang = LANG_PROFILES[target_lang]
    cleaned = text.strip()

    if speaker == "tourist":
        fallback_intent = _detect_tourist_intent(cleaned)
        # 1) Model-first structured tourist turn (DeepSeek via OpenGateway)
        if tourist_model_fn is not None and cleaned:
            try:
                model_out = tourist_model_fn(cleaned, target_lang, dish_name)
                if isinstance(model_out, dict):
                    ko_m = str(model_out.get("merchant_korean") or "").strip()
                    if ko_m:
                        jeju_m = str(model_out.get("merchant_jeju") or ko_m).strip() or ko_m
                        intent_m = str(model_out.get("detected_intent") or fallback_intent).strip() or fallback_intent
                        reply_opts, opts_src = _sanitize_reply_options(
                            model_out.get("reply_options"),
                            intent_m,
                            target_lang,
                        )
                        return {
                            "speaker": "tourist",
                            "original_text": cleaned,
                            "detected_intent": intent_m,
                            "merchant_display": jeju_m if tone == "jeju" else ko_m,
                            "merchant_korean": ko_m,
                            "merchant_jeju": jeju_m,
                            "reply_options": reply_opts,
                            "reply_options_source": opts_src,
                            "free_translation_used": True,
                            "translation_source": "opengateway_deepseek",
                            "target_lang": {
                                "code": lang["code"],
                                "dir": lang["dir"],
                                "lang_attr": lang["lang_attr"],
                            },
                            "halal_claim_blocked": True,
                        }
            except Exception:
                pass

        # 2) Free-text translator fallback for ALL tourist inputs (not only general_ingredients)
        if free_translator_fn is not None and cleaned:
            try:
                free_ko = free_translator_fn(cleaned, target_lang, "ko")
                if free_ko and free_ko.strip():
                    ko_free = free_ko.strip()
                    intent_free = _detect_tourist_intent(f"{cleaned} {ko_free}")
                    return {
                        "speaker": "tourist",
                        "original_text": cleaned,
                        "detected_intent": intent_free,
                        "merchant_display": ko_free,
                        "merchant_korean": ko_free,
                        "merchant_jeju": ko_free,
                        "reply_options": default_reply_options_for_intent(intent_free, target_lang),
                        "reply_options_source": "fallback",
                        "free_translation_used": True,
                        "translation_source": "free_translator",
                        "target_lang": {
                            "code": lang["code"],
                            "dir": lang["dir"],
                            "lang_attr": lang["lang_attr"],
                        },
                        "halal_claim_blocked": True,
                    }
            except Exception:
                pass

        # 3) Minimal offline/rule fallback
        intent = fallback_intent
        prefix_ko = f"사장님, {dish_name}에 " if dish_name else "사장님, 이 음식에 "
        intent_to_ko = {
            "meat_type": f"{prefix_ko}어떤 종류의 고기가 들어가나요?",
            "pork_broth": f"{prefix_ko}돼지고기나 돼지 육수가 들어가나요?",
            "lard": f"{prefix_ko}돼지기름(라드)을 쓰나요, 식용유만 쓰나요?",
            "mirin": f"{prefix_ko}맛술(미림)이나 술이 들어가나요?",
            "cross_contamination": f"{prefix_ko}돼지고기 조리하는 불판·솥을 같이 쓰나요?",
            "beef_dashida": f"{prefix_ko}소고기 다시다가 들어가나요?",
            "remove_risk": f"{prefix_ko}돼지고기나 맛술을 빼고 조리해 주실 수 있나요?",
            "spicy": f"{prefix_ko}매운 편인가요? 안 맵게도 가능한가요?",
            "seafood_allergy": f"{prefix_ko}새우·게 같은 갑각류 재료가 들어가나요?",
            "general_ingredients": f"{prefix_ko}들어가는 주요 재료와 양념을 알려주실 수 있나요? ({cleaned[:28]})",
        }
        intent_to_jeju = {
            "meat_type": f"{prefix_ko}어떤 고기 들엄수과?",
            "pork_broth": f"{prefix_ko}돗고기나 돗 육수 들엄수과?",
            "lard": f"{prefix_ko}돗기름 씀수과, 식용유만 씀수과?",
            "mirin": f"{prefix_ko}맛술이나 술 쪼끔이라도 놩수과?",
            "cross_contamination": f"{prefix_ko}돗고기 굽던 판이나 솥 같이 씀수과?",
            "beef_dashida": f"{prefix_ko}소고기 다시다 들엄수과?",
            "remove_risk": f"{prefix_ko}돗고기나 맛술 빼곡 해줄 수 이수과?",
            "spicy": f"{prefix_ko}하영 매움수과? 안 맵게도 됨수과?",
            "seafood_allergy": f"{prefix_ko}새우나 깅이 같은 갑각류 들엄수과?",
            "general_ingredients": f"{prefix_ko}어떤 재료랑 양념 들엄수과? ({cleaned[:28]})",
        }
        ko_out = intent_to_ko[intent]
        jeju_out = intent_to_jeju[intent]
        return {
            "speaker": "tourist",
            "original_text": cleaned,
            "detected_intent": intent,
            "merchant_display": jeju_out if tone == "jeju" else ko_out,
            "merchant_korean": ko_out,
            "merchant_jeju": jeju_out,
            "reply_options": default_reply_options_for_intent(intent, target_lang),
            "reply_options_source": "fallback",
            "free_translation_used": False,
            "translation_source": "rule_fallback",
            "target_lang": {
                "code": lang["code"],
                "dir": lang["dir"],
                "lang_attr": lang["lang_attr"],
            },
            "halal_claim_blocked": True,
        }

    # speaker == "merchant": Qwen3 decode (or rule) -> hard safety guardrail + DeepSeek contextual reply
    decoded_ko = model_translation or normalize_jeju_text_rule(cleaned)
    guard_verdict, reason_code = _analyze_merchant_reply(decoded_ko, cleaned)
    verdict = guard_verdict
    ammiya_reply: str | None = None
    literal_translation: str | None = None
    reply_generation_source = "rule_template_fallback"

    if merchant_model_fn is not None and decoded_ko:
        try:
            model_reply = merchant_model_fn(decoded_ko, target_lang, question_context, dish_name)
            if isinstance(model_reply, dict):
                cand_reply = str(model_reply.get("tourist_reply") or "").strip()
                if cand_reply:
                    ammiya_reply = _scrub_halal_claim(cand_reply)
                    cand_lit = str(model_reply.get("literal_translation") or "").strip()
                    if cand_lit:
                        literal_translation = _scrub_halal_claim(cand_lit)
                    cand_light = str(model_reply.get("traffic_light") or "").strip().lower()
                    valid_lights = {"green", "yellow", "red"}
                    if guard_verdict == "red":
                        verdict = "red"
                    elif reason_code in ("can_customize", "confirmed_non_pork_meat"):
                        verdict = "red" if cand_light == "red" else "yellow"
                    elif guard_verdict == "yellow" and reason_code == "needs_followup":
                        verdict = cand_light if cand_light in valid_lights else "yellow"
                    elif guard_verdict == "green":
                        verdict = cand_light if cand_light in ("yellow", "red") else "green"
                    reply_generation_source = "opengateway_deepseek"
        except Exception:
            ammiya_reply = None

    if ammiya_reply is None:
        ammiya_reply = MERCHANT_REPLY_TEMPLATES[reason_code][target_lang]
        if free_translator_fn is not None and target_lang != "ko" and decoded_ko:
            try:
                lit = free_translator_fn(decoded_ko, "ko", target_lang)
                if lit and lit.strip():
                    literal_translation = _scrub_halal_claim(lit)
            except Exception:
                literal_translation = None

    return {
        "speaker": "merchant",
        "original_jeju": cleaned,
        "decoded_korean": decoded_ko,
        "translation_source": (
            translation_source or "mlx_qwen3_0.6b" if model_translation else "jeju_food_kb_rule"
        ),
        "reply_generation_source": reply_generation_source,
        "updated_traffic_light": verdict,
        "reason_code": reason_code,
        "tourist_reply": ammiya_reply,
        "literal_translation": literal_translation,
        "disclaimer": lang["disclaimer"],
        "target_lang": {
            "code": lang["code"],
            "name": lang["name"],
            "dir": lang["dir"],
            "lang_attr": lang["lang_attr"],
        },
        "halal_claim_blocked": True,
    }
