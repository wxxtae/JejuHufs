"""Jeju dialect culinary & Islamic dietary guardrail engine.

Combines:
1. Jeju dialect & local dish dietary mapping DB (hidden pork, fermentation/alcohol,
   seafood/plant-based local opportunities).
2. 3-tier personal strictness filter (strict / standard / flexible).
3. Hallucination-controlled 3-tier traffic light (red / yellow / green).
4. 3-second Korean Yes/No kitchen verification cards (merchant <-> tourist).
5. Arabic Fusha (MSA) & Ammiya (Gulf / Egypt / Levant) & SE Asian (Indonesian / Malay / English)
   localized output with strict no-uncertified-halal-claim guardrail.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


STRICTNESS_LEVELS: dict[str, dict[str, str]] = {
    "strict": {
        "id": "strict",
        "label_ko": "1단계 · 엄격",
        "desc_ko": "공식 인증·교차오염·미량 알코올 절대 금지",
        "label_en": "Strict (No cross-contamination / trace alcohol)",
    },
    "standard": {
        "id": "standard",
        "label_ko": "2단계 · 표준",
        "desc_ko": "포크·알코올 프리, 조리용 맛술·미림 제외",
        "label_en": "Standard (Pork-free & cooking alcohol-free)",
    },
    "flexible": {
        "id": "flexible",
        "label_ko": "3단계 · 유연",
        "desc_ko": "돼지고기 원재료만 제외 (일반 조리유·발효 조미료 허용)",
        "label_en": "Flexible (Avoid pork ingredients only)",
    },
}


LANG_PROFILES: dict[str, dict[str, Any]] = {
    "ar_msa": {
        "code": "ar_msa",
        "name": "العربية · الفصحى (푸스하 · 표준 아랍어)",
        "short": "푸스하 (표준 아랍어)",
        "dir": "rtl",
        "lang_attr": "ar",
        "traffic": {
            "red": "غير مناسب — يحتوي على لحم خنزير أو مرق خنزير",
            "yellow": "يُرجى التحقق من المطبخ أولاً (٣ ثوانٍ)",
            "green": "مناسب لمعاييرك (خالي من لحم الخنزير)",
        },
        "disclaimer": "ملاحظة: هذا المطعم غير حاصل على شهادة رسمية، ويعتمد التقييم على المكونات وتأكيد المطبخ فقط.",
        "kitchen_prompt": "اعرض هذه البطاقة على صاحب المطعم (يستغرق ٣ ثوانٍ):",
        "verified_safe": "تأكيد المطبخ: لا يحتوي على لحم خنزير ولا كحول طبخ — يمكنك الطلب باطمئنان.",
        "verified_avoid": "بناءً على تأكيد المطبخ، هذا الطبق لا يناسب معاييرك. يُنصح باختيار أطباق المأكولات البحرية.",
    },
    "ar_gulf": {
        "code": "ar_gulf",
        "name": "العربية · خليجي (걸프 암미야)",
        "short": "걸프 암미야 (사우디·UAE)",
        "dir": "rtl",
        "lang_attr": "ar-SA",
        "traffic": {
            "red": "ما يناسب — فيه لحم خنزير أو مرق خنزير",
            "yellow": "اسأل المطبخ أول — نحتاج تأكيد سريع",
            "green": "مناسب لمعاييرك (بدون لحم خنزير)",
        },
        "disclaimer": "تنبيه: هذا المطعم غير حاصل على شهادة رسمية، والتقييم يعتمد على المكونات وتأكيد المطبخ فقط.",
        "kitchen_prompt": "ورّي هذي البطاقة لصاحب المطعم (ياخذ ٣ ثواني):",
        "verified_safe": "تم تأكيد المطبخ: ما فيه لحم خنزير ولا كحول طبخ — تقدر تطلب وأنت مرتاح!",
        "verified_avoid": "حسب تأكيد المطبخ، هذا الطبق ما يناسب معاييرك. جرب خيار المأكولات البحرية!",
    },
    "ar_egypt": {
        "code": "ar_egypt",
        "name": "العربية · مصري (이집트 암미야)",
        "short": "이집트 암미야",
        "dir": "rtl",
        "lang_attr": "ar-EG",
        "traffic": {
            "red": "مش مناسب — فيه لحم خنزير أو شوربة خنزير",
            "yellow": "لازم نسأل المطبخ الأول (تأكيد سريع)",
            "green": "مناسب لاختيارك (من غير لحم خنزير)",
        },
        "disclaimer": "ملحوظة: المكان مش واخد شهادة رسمية، النتيجة دي بناءً على المكونات ورد المطبخ بس.",
        "kitchen_prompt": "ورّي الكارت ده لصاحب المطعم (هيرد في ٣ ثواني):",
        "verified_safe": "المطبخ أكد إنه من غير لحم خنزير ولا كحول في الطبخ — بالهنا والشفا!",
        "verified_avoid": "بعد تأكيد المطبخ، الأكلة دي مش مناسبة ليك. الأفضل تختار سمك أو مأكولات بحرية.",
    },
    "ar_levant": {
        "code": "ar_levant",
        "name": "العربية · شامي (레반트 암미야)",
        "short": "레반트 암미야 (요르단·레바논)",
        "dir": "rtl",
        "lang_attr": "ar-JO",
        "traffic": {
            "red": "ما بيناسب — فيه لحم خنزير أو مرقة خنزير",
            "yellow": "خلّينا نتأكد من المطبخ بسرعة",
            "green": "مناسب لمعاييرك (بدون لحم خنزير)",
        },
        "disclaimer": "ملاحظة: المطعم غير معتمد رسمياً، والنتيجة بتعتمد على المكونات وتأكيد المطبخ.",
        "kitchen_prompt": "فرجي هي البطاقة لصاحب المطعم (٣ ثواني بس):",
        "verified_safe": "تأكدنا من المطبخ: ما فيه لحم خنزير ولا كحول طبخ — صحتين وعافية!",
        "verified_avoid": "حسب جواب المطبخ، هاد الطبق ما بيناسبك. جرب أطباق السمك الطازج.",
    },
    "id": {
        "code": "id",
        "name": "Bahasa Indonesia (인도네시아어)",
        "short": "인도네시아어",
        "dir": "ltr",
        "lang_attr": "id",
        "traffic": {
            "red": "Hindari — Mengandung babi / kaldu babi",
            "yellow": "Perlu Konfirmasi Dapur (3 detik)",
            "green": "Sesuai Filter Anda (Bebas Babi)",
        },
        "disclaimer": "Catatan: Restoran ini belum bersertifikat resmi. Hasil berdasarkan bahan lokal & konfirmasi dapur.",
        "kitchen_prompt": "Tunjukkan kartu ini ke staf dapur (cukup ketuk Ya/Tidak):",
        "verified_safe": "Dikonfirmasi dapur: Bebas babi & tanpa mirin/alkohol masak. Aman sesuai preferensi Anda!",
        "verified_avoid": "Berdasarkan konfirmasi dapur, menu ini tidak sesuai filter Anda. Coba menu seafood lokal!",
    },
    "ms": {
        "code": "ms",
        "name": "Bahasa Melayu (말레이어)",
        "short": "말레이어",
        "dir": "ltr",
        "lang_attr": "ms",
        "traffic": {
            "red": "Elakkan — Mengandungi babi / stok babi",
            "yellow": "Perlu Pengesahan Dapur (3 saat)",
            "green": "Sesuai Dengan Penapis Anda (Bebas Babi)",
        },
        "disclaimer": "Nota: Kedai ini tiada pensijilan rasmi. Penilaian berdasarkan ramuan & jawapan dapur sahaja.",
        "kitchen_prompt": "Tunjukkan kad ini kepada peniaga (tekan Ya/Tidak sahaja):",
        "verified_safe": "Disahkan dapur: Tiada babi & tiada alkohol masakan. Sesuai untuk anda pesan!",
        "verified_avoid": "Mengikut pengesahan dapur, hidangan ini tidak sesuai dengan tahap pilihan anda.",
    },
    "en": {
        "code": "en",
        "name": "English (영어)",
        "short": "영어",
        "dir": "ltr",
        "lang_attr": "en",
        "traffic": {
            "red": "Avoid — Contains hidden pork or pork broth",
            "yellow": "Kitchen Verification Needed (3 sec)",
            "green": "Matches Your Filter (Pork-Free)",
        },
        "disclaimer": "Note: This local venue is not officially certified. Assessment is based on Jeju recipe DB & kitchen check.",
        "kitchen_prompt": "Show this 3-second Yes/No card to the merchant:",
        "verified_safe": "Kitchen confirmed: No pork or cooking alcohol used — safe for your selected filter!",
        "verified_avoid": "Based on kitchen confirmation, this dish does not match your dietary filter.",
    },
    "ko": {
        "code": "ko",
        "name": "한국어 (기본)",
        "short": "한국어",
        "dir": "ltr",
        "lang_attr": "ko",
        "traffic": {
            "red": "피해야 함 — 돼지고기 또는 돼지 육수 포함",
            "yellow": "주방 확인 필요 (조리 변수 체크)",
            "green": "설정 기준 충족 (돼지고기 없음)",
        },
        "disclaimer": "안내: 이 매장은 공식 인증 매장이 아니며, 제주 레시피 DB와 주방 확인 결과만을 기준으로 안내합니다.",
        "kitchen_prompt": "사장님께 이 카드를 보여주세요 (3초 확인):",
        "verified_safe": "주방 확인 완료: 돼지고기와 조리용 술이 들어가지 않아 주문하셔도 괜찮습니다.",
        "verified_avoid": "주방 확인 결과 선택한 식규범 기준에 맞지 않습니다. 다른 해산물 메뉴를 추천합니다.",
    },
}


@dataclass(frozen=True)
class KitchenQuestion:
    id: str
    korean_card: str
    jeju_hint: str
    risk_type: str  # "pork" | "alcohol" | "cross_contamination" | "animal_seasoning"
    yes_means_risk: bool = True


@dataclass(frozen=True)
class JejuFoodEntry:
    id: str
    jeju_term: str
    aliases: tuple[str, ...]
    standard_ko: str
    category: str  # "hidden_pork" | "fermented_alcohol" | "seafood_opportunity" | "processed_risk"
    mistranslation_trap: str
    explanation_ko: str
    localized_notes: dict[str, str]
    questions: tuple[KitchenQuestion, ...] = field(default_factory=tuple)


Q_PORK_BROTH = KitchenQuestion(
    id="pork_broth",
    korean_card="이 음식에 돼지고기나 돼지 뼈 육수가 들어가나요?",
    jeju_hint="(돗고기나 돗뼈 국물 들엄수과?)",
    risk_type="pork",
)
Q_LARD = KitchenQuestion(
    id="lard",
    korean_card="구울 때 돼지기름(라드)이나 돼지비계를 쓰나요?",
    jeju_hint="(지질 때 돗기름 씀수과?)",
    risk_type="pork",
)
Q_MIRIN = KitchenQuestion(
    id="mirin",
    korean_card="양념이나 조리할 때 맛술(미림)·소주·술이 들어가나요?",
    jeju_hint="(맛술이나 술 쪼끔이라도 놩수과?)",
    risk_type="alcohol",
)
Q_CROSS = KitchenQuestion(
    id="cross_contamination",
    korean_card="돼지고기 조리하던 불판·냄비·튀김기름을 같이 쓰나요?",
    jeju_hint="(돗고기 굽던 판이나 기름 같이 씀수과?)",
    risk_type="cross_contamination",
)
Q_DASHIDA = KitchenQuestion(
    id="beef_dashida",
    korean_card="육수에 소고기 다시다(비할랄 육류 조미료)가 들어가나요?",
    jeju_hint="(소고기 다시다 들엄수과?)",
    risk_type="animal_seasoning",
)
Q_FERMENT_ALC = KitchenQuestion(
    id="ferment_alcohol",
    korean_card="발효 과정에서 누룩이나 막걸리가 들어가나요?",
    jeju_hint="(누룩이나 막걸리 놩 발효햄수과?)",
    risk_type="alcohol",
)
Q_PORK_TOPPING = KitchenQuestion(
    id="pork_topping",
    korean_card="고명이나 안에 돼지고기(수육·다짐육)가 들어가나요?",
    jeju_hint="(고명이나 안에 돗고기 들엄수과?)",
    risk_type="pork",
)
Q_VINEGAR_ALC = KitchenQuestion(
    id="vinegar_alcohol",
    korean_card="양념장(고추장·식초)에 주정이나 맛술이 들어가나요?",
    jeju_hint="(양념에 맛술이나 술 들엄수과?)",
    risk_type="alcohol",
)
Q_COOKING_OIL = KitchenQuestion(
    id="cooking_oil",
    korean_card="조리할 때 식용유만 쓰나요, 돼지기름을 섞나요?",
    jeju_hint="(지질 때 식용유만 씀수과, 돗기름 섞엄수과?)",
    risk_type="pork",
)


JEJU_FOOD_ITEMS: tuple[JejuFoodEntry, ...] = (
    JejuFoodEntry(
        id="momguk",
        jeju_term="몸국",
        aliases=("몸국", "모자반국", "몰국"),
        standard_ko="모자반 돼지뼈 육수국",
        category="hidden_pork",
        mistranslation_trap="일반 번역기 오역: 'Body Soup' (몸=모자반, 실제로는 진한 돼지뼈 육수 기반)",
        explanation_ko="제주 '몸(모자반)'을 돼지 뼈와 내장을 푹 고아낸 육수에 끓인 대표 향토 음식입니다. 해조류 이름만 보고 채식/해산물로 오해하기 쉽지만 돼지 육수가 필수 원재료입니다.",
        localized_notes={
            "ar_msa": "«موم-غوك» ليس حساء أعشاب بحرية فحسب، بل يُطهى بمرق عظم الخنزير المركّز — يُنصح بتجنّبه تماماً.",
            "ar_gulf": "«موم-غوك» مو شوربة أعشاب بحرية بس — تنطبخ بمرق عظم خنزير ثقيل، فما تناسب نهائياً.",
            "ar_egypt": "«موم-جوك» مش شوربة بحرية خفيفة — دي معمولة بشوربة عظم خنزير، فبلاش منها خالص.",
            "ar_levant": "«موم-غوك» بتنطبخ بمرقة عظم خنزير مركّزة، مش بس أعشاب بحرية — ما بتناسبك.",
            "id": "Momguk BUKAN sekadar sup rumput laut — kuahnya dibuat dari rebusan tulang babi khas Jeju.",
            "ms": "Momguk BUKAN sup rumpai laut biasa — kuahnya direbus menggunakan tulang babi.",
            "en": "Momguk is NOT 'Body Soup' or vegan seaweed soup — it is traditionally simmered in rich pork bone broth.",
            "ko": "해조류(모자반) 이름과 달리 진한 돼지뼈 육수로 끓이는 대표 향토음식이라 돼지고기를 피해야 하면 제외해야 합니다.",
        },
    ),
    JejuFoodEntry(
        id="gosari_yukgaejang",
        jeju_term="고사리육개장",
        aliases=("고사리육개장", "제주육개장", "고사리 육개장"),
        standard_ko="제주식 고사리 돼지고기 육개장",
        category="hidden_pork",
        mistranslation_trap="범용 AI 환각 주의: 육지 표준 레시피를 적용해 '소고기 국'으로 오안내하는 대표 메뉴",
        explanation_ko="육지 육개장은 소고기를 쓰지만, 제주 고사리육개장은 삶은 돼지고기와 돼지 육수에 고사리를 풀어 끓이는 것이 정통입니다.",
        localized_notes={
            "ar_msa": "على عكس سيول (لحم البقر)، يُحضَّر هذا الطبق في جيجو بلحم ومرق الخنزير — يُرجى تجنّبه.",
            "ar_gulf": "عكس سيول، هذا الطبق في جيجو ينطبخ بلحم ومرق خنزير مو لحم بقر — انتبه لا تطلبه!",
            "ar_egypt": "في جيجو الأكلة دي بلحم وشوربة خنزير مش بقر زي سيول — خد بالك وماتطلبهاش!",
            "ar_levant": "بجيجو هاد الطبق بينعمل بلحم ومرقة خنزير مش بقر — انتبه تتجنبه!",
            "id": "Berbeda dari Seoul (sapi), Gosari Yukgaejang khas Jeju dimasak dengan daging & kaldu babi.",
            "ms": "Berbeza daripada Seoul (lembu), versi Jeju menggunakan daging & stok babi.",
            "en": "Unlike mainland beef yukgaejang, Jeju Gosari Yukgaejang is made with shredded pork and pork broth.",
            "ko": "육지의 소고기 육개장과 달리 제주식은 삶은 돼지고기와 돼지 육수로 끓입니다.",
        },
    ),
    JejuFoodEntry(
        id="gogi_guksu",
        jeju_term="고기국수",
        aliases=("고기국수", "돔베국수", "고기 국수"),
        standard_ko="돼지 사골 육수 수육 국수",
        category="hidden_pork",
        mistranslation_trap="단순 'Meat Noodles' 직역 시 소고기/닭고기로 오인할 위험",
        explanation_ko="진한 돼지 사골 육수에 삶은 돼지고기(돔베고기)를 올린 제주 대표 면 요리입니다.",
        localized_notes={
            "ar_msa": "«كوغي غوكسو» عبارة عن نودلز في مرق عظم الخنزير مع شرائح لحم الخنزير — غير مناسب.",
            "ar_gulf": "«كوغي غوكسو» يعني نودلز بمرق عظم خنزير وشرائح لحم خنزير — ما يناسب.",
            "ar_egypt": "«كوجي جوكسو» نودلز بشوربة ولحم خنزير — مش مناسب خالص.",
            "ar_levant": "«كوغي غوكسو» نودلز بمرقة وشرائح لحم خنزير — تجنبها.",
            "id": "Gogi-guksu adalah mi kuah kaldu tulang babi dengan irisan daging babi rebus.",
            "ms": "Gogi-guksu ialah mi sup tulang babi dengan hirisan daging babi.",
            "en": "Gogi-guksu is served in pork bone broth topped with sliced boiled pork.",
            "ko": "진한 돼지 사골 육수에 돼지 수육(돔베고기)을 올린 제주 대표 국수입니다.",
        },
    ),
    JejuFoodEntry(
        id="suae",
        jeju_term="수애",
        aliases=("수애", "수애국", "돗수애", "제주순대"),
        standard_ko="제주식 돼지 선지 순대",
        category="hidden_pork",
        mistranslation_trap="일반 번역기 인식 불가(음역 처리 'Suae') → 돼지 선지·내장 정보 완전 누락",
        explanation_ko="'수애'는 돼지 창자에 돼지 선지와 메밀가루 등을 채워 만든 제주 전통 순대입니다.",
        localized_notes={
            "ar_msa": "كلمة «سواي» بلهجة جيجو تشير إلى نقانق تقليدية محشوة بدم الخنزير وأمعائه — يُرجى تجنّبها كلياً.",
            "ar_gulf": "كلمة «سواي» بلهجة جيجو تعني نقانق دم وأمعاء خنزير — ممنوع تماماً.",
            "ar_egypt": "كلمة «سواي» بلهجة جيجو معناها سجق بدم وأمعاء خنزير — مش مناسب أبداً.",
            "ar_levant": "«سواي» بلهجة جيجو هي نقانق دم وأمعاء خنزير — تجنبها كلياً.",
            "id": "Suae dalam dialek Jeju adalah sosis darah & usus babi tradisional — harap hindari.",
            "ms": "Suae dalam dialek Jeju ialah sosej darah & usus babi — perlu dielakkan.",
            "en": "Suae is Jeju dialect for traditional pork-blood and intestine sausage.",
            "ko": "'수애'는 돼지 창자에 돼지 선지·메밀 등을 채워 만든 제주 전통 순대입니다.",
        },
    ),
    JejuFoodEntry(
        id="peanut_mandu",
        jeju_term="땅콩만두",
        aliases=("땅콩만두", "우도땅콩만두", "제주땅콩만두", "땅콩 만두"),
        standard_ko="제주 시장 돼지고기 땅콩만두",
        category="hidden_pork",
        mistranslation_trap="이름만 보고 '견과류 채식 만두'로 오해하기 쉬우나, 서귀포 올레시장 등 현장 땅콩만두는 돼지고기 소가 들어간 고기만두입니다.",
        explanation_ko="이름에 '땅콩'이 들어가 채식·디저트 만두로 오인하기 쉽지만, 실제 시장에서 파는 땅콩만두(고기·김치)는 제주산 돼지고기가 주재료입니다.",
        localized_notes={
            "ar_msa": "رغم اسمها «ماندو الفول السوداني»، فإن حشوتها في أسواق جيجو تحتوي فعلياً على لحم الخنزير — يُرجى تجنّبها.",
            "ar_gulf": "لا تنخدع باسم «ماندو الفول السوداني» — حشوتها في أسواق جيجو فيها لحم خنزير فعلياً، تجنّبها.",
            "ar_egypt": "رغم اسمها «ماندو فول سوداني»، الحشوة في سوق جيجو فيها لحم خنزير فعلاً — ابعد عنها.",
            "ar_levant": "رغم اسمها «ماندو الفول السوداني»، حشوتها بالسوق فيها لحم خنزير فعلياً — تجنّبها.",
            "id": "Meski bernama 'pangsit kacang (땅콩만두)', isiannya di pasar Jeju sebenarnya memakai daging babi — harap hindari.",
            "ms": "Walaupun bernama 'ladu kacang (땅콩만두)', intinya di pasar Jeju sebenarnya mengandungi daging babi — elakkan.",
            "en": "Despite the name 'peanut dumpling', market peanut mandu in Jeju is filled with minced pork — avoid.",
            "ko": "이름과 달리 서귀포 올레시장 등에서 파는 땅콩만두(고기·김치)는 돼지고기가 들어간 만두이므로 피해야 합니다.",
        },
    ),
    JejuFoodEntry(
        id="dot",
        jeju_term="돗 / 도새기 / 돔베고기",
        aliases=("돗고기", "도새기", "돔베고기", "접짝뼈국", "돗통", "흑돼지"),
        standard_ko="돼지 / 돼지고기 수육 / 돼지뼈국",
        category="hidden_pork",
        mistranslation_trap="제주어 '돗/도새기'를 표준어 번역기가 인식하지 못함",
        explanation_ko="'돗'과 '도새기'는 제주어로 돼지를 뜻하며, '돔베고기'는 도마에 썰어 내는 돼지 수육입니다.",
        localized_notes={
            "ar_msa": "تشير كلمتا «دوت» و«دوساغي» بلهجة جيجو إلى لحم الخنزير — تجنّب أي طبق يحمل هذه الكلمات.",
            "ar_gulf": "«دوت» و«دوساغي» بلهجة جيجو معناها لحم خنزير — لا تطلب أي طبق فيه هذي الكلمة.",
            "ar_egypt": "«دوت» و«دوساجي» معناها خنزير بلهجة جيجو — ابعد عن أي أكلة فيها الكلمة دي.",
            "ar_levant": "«دوت» و«دوساغي» معناها خنزير بلهجة جيجو — تجنبها.",
            "id": "Dot/Dosaegi adalah bahasa Jeju untuk babi; Dombegogi adalah daging babi rebus.",
            "ms": "Dot/Dosaegi bermaksud babi dalam dialek Jeju; Dombegogi ialah babi rebus.",
            "en": "Dot / Dosaegi means pork in Jeju dialect; Dombegogi is boiled pork slices.",
            "ko": "제주어로 '돗/도새기'는 돼지, '돔베고기'는 도마에 썰어 내는 돼지 수육입니다.",
        },
    ),
    JejuFoodEntry(
        id="bingtteok",
        jeju_term="빙떡",
        aliases=("빙떡", "멍석떡"),
        standard_ko="메밀전병 무채말이",
        category="fermented_alcohol",
        mistranslation_trap="일반 번역기 오역: 'Ice Rice Cake' (실제로는 메밀전병 + 무채, 전통 방식은 돼지비계로 철판 코팅)",
        explanation_ko="원재료는 메밀과 무채로 채식이지만, 전통시장 노포에서는 철판에 돼지비계(기름)를 문질러 굽는 경우가 있어 반드시 주방 확인이 필요합니다.",
        localized_notes={
            "ar_msa": "«بينغ-توك» فطيرة حنطة سوداء مع الفجل (نباتية في الأصل)، لكن بعض المحلات تدهن الصاج بشحم الخنزير — تحقّق من المطبخ أولاً.",
            "ar_gulf": "«بينغ-توك» فطيرة حنطة سوداء مع فجل — نباتية بالأصل، بس بعض المحلات تدهن الصاج بشحم خنزير! اسأل المطبخ أول.",
            "ar_egypt": "«بينج-توك» فطيرة حنطة سوداء وفجل (نباتي)، بس أحياناً بيدهنوا الصاج بدهن خنزير — لازم نتأكد من المطبخ.",
            "ar_levant": "«بينغ-توك» فطيرة حنطة سوداء وفجل، بس أحياناً بيستخدموا دهن خنزير عالصاج — اسأل المطبخ أول.",
            "id": "Bingtteok terbuat dari soba & lobak (nabati), tapi pasar tradisional kadang mengoles wajan dengan lemak babi. Cek ke dapur dulu!",
            "ms": "Bingtteok ialah lempeng soba & lobak, tetapi sesetengah gerai menyapu lemak babi pada kuali. Sahkan dahulu!",
            "en": "Bingtteok is a buckwheat crepe with radish (not 'Ice Rice Cake'), but traditional stalls sometimes grease the griddle with pork fat.",
            "ko": "메밀전병에 무채를 만 채식 간식이지만, 노점에서는 철판에 돼지비계를 바르는지 꼭 확인하세요.",
        },
        questions=(Q_LARD, Q_CROSS),
    ),
    JejuFoodEntry(
        id="gaekjuri",
        jeju_term="객주리조림",
        aliases=("객주리", "객주리조림", "쥐치조림"),
        standard_ko="쥐치 매운 양념 조림",
        category="fermented_alcohol",
        mistranslation_trap="일반 번역기 음역 처리('Gaekjuri') + 조림 양념 속 맛술·미림 여부 누락",
        explanation_ko="'객주리'는 제주어로 쥐치(해산물)입니다. 생선 자체는 안전하지만 조림 양념에 맛술·소주·소고기 다시다가 들어갈 수 있어 주방 확인이 필요합니다.",
        localized_notes={
            "ar_msa": "«غيكجوري» هو سمك طازج (مأكولات بحرية محلية ممتازة)، لكن يُرجى التأكد من خلوّ الصلصة من كحول الطبخ (الميرين).",
            "ar_gulf": "«غيكجوري» هو سمك طازج (مأكولات بحرية ممتازة)، بس نحتاج نتأكد إن الصلصة ما فيها كحول طبخ (ميرين).",
            "ar_egypt": "«جيكجوري» سمك طازج وحلو، بس لازم نتأكد إن التتبيلة مفيهاش كحول طبخ أو بهارات لحمة.",
            "ar_levant": "«غيكجوري» سمك طازج، بس نتأكد سريعاً إن الصلصة بدون كحول طبخ.",
            "id": "Gaekjuri adalah ikan filefish (seafood lokal Jeju). Cek apakah bumbu rebusnya memakai mirin/alkohol masak.",
            "ms": "Gaekjuri ialah ikan tempatan Jeju. Sahkan sama ada sosnya menggunakan mirin/alkohol masakan.",
            "en": "Gaekjuri is Jeju dialect for filefish (seafood). Verify whether the braising sauce uses mirin/cooking wine.",
            "ko": "'객주리'는 쥐치(해산물)입니다. 조림 양념에 맛술·소주·소고기 다시다가 들어가는지 확인하세요.",
        },
        questions=(Q_MIRIN, Q_DASHIDA, Q_CROSS),
    ),
    JejuFoodEntry(
        id="gakjaegi",
        jeju_term="각재기국",
        aliases=("각재기", "각재기국", "전갱이국"),
        standard_ko="전갱이 배추 맑은국",
        category="seafood_opportunity",
        mistranslation_trap="제주어 '각재기(전갱이)' 미인식 → 안전한 해산물 로컬 메뉴 기회 상실",
        explanation_ko="'각재기'는 전갱이를 뜻하는 제주어입니다. 배추와 된장으로 끓이는 담백한 해산물 국으로, 맛술·육류 조미료만 확인하면 무슬림 관광객에게 훌륭한 로컬 선택지입니다.",
        localized_notes={
            "ar_msa": "«غاكجيغي» هو حساء سمك الماكريل الطازج الخفيف — خيار بحري ممتاز بعد التأكد السريع من التوابل.",
            "ar_gulf": "«غاكجيغي» يعني سمك ماكريل طازج بشوربة خفيفة — خيار بحري ممتاز، بس تأكد سريع من البهارات.",
            "ar_egypt": "«جاكجيجي» شوربة سمك ماكريل خفيفة وممتازة — نتأكد بس من المطبخ إنها من غير كحول طبخ.",
            "ar_levant": "«غاكجيغي» شوربة سمك طازج خفيفة — خيار بحري ممتاز بعد تأكيد بسيط من المطبخ.",
            "id": "Gakjaegi adalah sup ikan kembung khas Jeju — pilihan seafood lokal yang bagus, cukup cek bumbu masaknya.",
            "ms": "Gakjaegi ialah sup ikan tempatan Jeju — pilihan makanan laut yang baik selepas pengesahan ringkas.",
            "en": "Gakjaegi is Jeju dialect for horse mackerel soup — a great local seafood option once seasoning is verified.",
            "ko": "'각재기'는 전갱이입니다. 배추와 된장으로 끓이는 해산물 국으로 양념·다시다만 확인하면 좋은 선택지입니다.",
        },
        questions=(Q_MIRIN, Q_DASHIDA),
    ),
    JejuFoodEntry(
        id="swindari",
        jeju_term="쉰다리",
        aliases=("쉰다리", "쉰다리음료"),
        standard_ko="제주 전통 누룩 발효 쌀음료",
        category="fermented_alcohol",
        mistranslation_trap="단순 'Rice Drink' 안내 시 누룩 발효 과정의 미량 알코올 가능성 누락",
        explanation_ko="보리밥·쌀밥에 누룩을 넣어 발효시킨 제주 전통 음료입니다. 발효 정도에 따라 미량의 알코올이 생길 수 있어 엄격·표준 기준에서는 주의가 필요합니다.",
        localized_notes={
            "ar_msa": "«شوينداري» مشروب أرز مخمّر تقليدي قد يحتوي على نسبة ضئيلة من الكحول بسبب التخمير — يُرجى الانتباه.",
            "ar_gulf": "«شوينداري» مشروب أرز مخمّر تقليدي — ممكن يكون فيه نسبة كحول بسيطة بسبب التخمير، انتبه!",
            "ar_egypt": "«شوينداري» مشروب رز متخمّر — ممكن يكون فيه نسبة كحول خفيفة من التخمير، خد بالك!",
            "ar_levant": "«شوينداري» مشروب أرز مخمّر — ممكن يكون فيه نسبة كحول خفيفة من التخمير، انتبه!",
            "id": "Swindari adalah minuman beras fermentasi ragi (nuruk) khas Jeju yang dapat mengandung sedikit alkohol.",
            "ms": "Swindari ialah minuman beras terfermentasi yang mungkin mengandungi sedikit alkohol.",
            "en": "Swindari is a traditional Jeju nuruk-fermented rice drink that may contain trace alcohol.",
            "ko": "보리밥·쌀밥에 누룩을 넣어 발효한 전통 음료라 미량 알코올 생성 여부를 확인해야 합니다.",
        },
        questions=(Q_FERMENT_ALC,),
    ),
    JejuFoodEntry(
        id="sangaetteok",
        jeju_term="상애떡",
        aliases=("상애떡", "상외떡"),
        standard_ko="막걸리 발효 제주 밀떡",
        category="fermented_alcohol",
        mistranslation_trap="일반 떡(Rice Cake)으로 번역 시 막걸리 발효 성분 누락",
        explanation_ko="밀가루 반죽에 막걸리를 넣어 발효시켜 찌는 제주 전통 떡입니다. 조리 과정에서 알코올이 대부분 날아가지만 엄격 기준에서는 주의가 필요합니다.",
        localized_notes={
            "ar_msa": "«سانغ-اي توك» معجنات قمح تقليدية تُخمَّر بنبيذ الأرز (ماكغولي) — يُفضَّل تجنّبها وفق المعايير الصارمة.",
            "ar_gulf": "«سانغ-اي توك» خبز تقليدي يتخمّر بنبيذ الأرز (ماكغولي) — الأفضل تتجنبه لو معيارك صارم.",
            "ar_egypt": "«سانج-اي توك» معجنات بتتخمّر بمشروب رز كحولي — اسأل المطبخ أو تجنبها لو بتلتزم بمعيار صارم.",
            "ar_levant": "«سانغ-اي توك» فطيرة بتتخمّر بـ ماكغولي (مشروب كحولي) — انتبه حسب معيارك.",
            "id": "Sangaetteok adalah kue gandum Jeju yang difermentasi dengan makgeolli (arak beras).",
            "ms": "Sangaetteok ialah kuih tradisional yang diperam menggunakan makgeolli (arak beras).",
            "en": "Sangaetteok is a Jeju wheat cake fermented with makgeolli (rice wine).",
            "ko": "반죽에 막걸리를 넣어 발효시켜 찌는 제주 전통 떡이라 알코올 민감 기준에서 확인이 필요합니다.",
        },
        questions=(Q_FERMENT_ALC,),
    ),
    JejuFoodEntry(
        id="gusal",
        jeju_term="구살 / 성게미역국",
        aliases=("구살", "구살국", "성게국", "성게미역국"),
        standard_ko="성게 미역국",
        category="seafood_opportunity",
        mistranslation_trap="제주어 '구살(성게)' 미인식 → 대표적인 무슬림 친화 해산물 로컬 메뉴 누락",
        explanation_ko="'구살'은 제주어로 성게입니다. 돼지고기 없이 성게와 미역으로 끓이는 대표 해산물 메뉴이며, 육수에 소고기 다시다나 맛술이 들어가는지만 확인하면 안심하고 즐길 수 있습니다.",
        localized_notes={
            "ar_msa": "«غوسال» يعني قنفذ البحر الطازج مع الأعشاب البحرية — خيار بحري محلي ممتاز بعد التحقق من التوابل.",
            "ar_gulf": "«غوسال» يعني قنفذ البحر الطازج مع الأعشاب البحرية — خيار بحري رائع في جيجو! تأكد بس من البهارات.",
            "ar_egypt": "«جوسال» شوربة قنفذ البحر والأعشاب البحرية — أكلة بحرية ممتازة في جيجو، نتأكد بس من البهارات.",
            "ar_levant": "«غوسال» شوربة قنفذ البحر الطازج — خيار بحري ممتاز بعد تأكيد بسيط من المطبخ.",
            "id": "Gusal berarti bulu babi (sea urchin) dalam bahasa Jeju — sup seafood lokal yang sangat cocok, cukup cek bumbu kaldunya.",
            "ms": "Gusal bermaksud landak laut dalam dialek Jeju — sup makanan laut tempatan yang sangat sesuai selepas semakan ringkas.",
            "en": "Gusal is Jeju dialect for sea urchin — a prime local seafood dish; just check for meat-based seasoning (beef dashida).",
            "ko": "'구살'은 성게입니다. 돼지고기 없는 대표 해산물 국으로 맛술·소고기 다시다만 확인하면 좋습니다.",
        },
        questions=(Q_MIRIN, Q_DASHIDA),
    ),
    JejuFoodEntry(
        id="gingi",
        jeju_term="깅이 / 깅이죽",
        aliases=("깅이", "깅이죽", "게죽"),
        standard_ko="제주 방게 죽",
        category="seafood_opportunity",
        mistranslation_trap="제주어 '깅이(게)' 미인식",
        explanation_ko="'깅이'는 제주어로 게를 뜻합니다. 깅이죽은 게를 통째로 갈아 끓인 담백한 해산물 죽으로 무슬림 관광객에게 안전한 로컬 기회 메뉴입니다.",
        localized_notes={
            "ar_msa": "«غينغي» يعني السلطعون البحري — عصيدة السلطعون خيار بحري محلي ممتاز ومناسب.",
            "ar_gulf": "«غينغي» يعني سلطعون بحري — عصيدة السلطعون هذي خيار بحري ممتاز ولذيذ.",
            "ar_egypt": "«جينجي» يعني كابوريا بحرية — شوربة/عصيدة كابوريا ممتازة وآمنة بعد تأكيد سريع.",
            "ar_levant": "«غينغي» يعني سلطعون بحري — خيار بحري ممتاز بجيجو.",
            "id": "Gingi berarti kepiting dalam dialek Jeju — bubur kepiting lokal yang ramah untuk wisatawan Muslim.",
            "ms": "Gingi bermaksud ketam dalam dialek Jeju — bubur ketam tempatan yang sesuai dinikmati.",
            "en": "Gingi is Jeju dialect for crab — Gingi-juk is a savory crab porridge, a great seafood option.",
            "ko": "'깅이'는 게입니다. 게를 갈아 끓인 담백한 해산물 죽으로 맛술 사용 여부만 확인하면 됩니다.",
        },
        questions=(Q_MIRIN,),
    ),
    JejuFoodEntry(
        id="bomal",
        jeju_term="보말 / 보말칼국수",
        aliases=("보말", "보말칼국수", "보말죽"),
        standard_ko="제주 고둥 칼국수 / 죽",
        category="seafood_opportunity",
        mistranslation_trap="제주어 '보말(바다 고둥)' 미인식",
        explanation_ko="'보말'은 제주 바다 고둥입니다. 해산물 기반의 담백한 제주 대표 면/죽 요리입니다.",
        localized_notes={
            "ar_msa": "«بومال» هو حلزون بحري طازج من جيجو — خيار مأكولات بحرية محلي ممتاز.",
            "ar_gulf": "«بومال» حلزون بحري طازج من جيجو — خيار مأكولات بحرية محلي ممتاز.",
            "ar_egypt": "«بومال» حلزون بحري من جيجو — خيار بحري حلو ومناسب.",
            "ar_levant": "«بومال» حلزون بحري من جيجو — خيار بحري ممتاز.",
            "id": "Bomal adalah siput laut khas Jeju — mi/bubur seafood lokal yang lezat.",
            "ms": "Bomal ialah siput laut khas Jeju — hidangan makanan laut tempatan yang sesuai.",
            "en": "Bomal is Jeju sea snail — a signature local seafood noodle/porridge dish.",
            "ko": "'보말'은 제주 바다 고둥입니다. 해산물 국물이라 맛술·소고기 다시다만 확인하면 좋은 메뉴입니다.",
        },
        questions=(Q_MIRIN, Q_DASHIDA),
    ),
    JejuFoodEntry(
        id="meljeot",
        jeju_term="멜젓",
        aliases=("멜젓", "멸치젓"),
        standard_ko="제주 멸치젓갈 소스",
        category="fermented_alcohol",
        mistranslation_trap="해산물 젓갈이지만 제주에서는 흑돼지 구이 불판 위에 올려 찍어 먹는 용도가 대부분",
        explanation_ko="멜(멸치)로 만든 젓갈 자체는 해산물이지만, 제주 식당에서는 돼지고기 불판 위에서 소주·마늘을 넣어 끓여 먹는 경우가 많아 교차오염·술 첨가 확인이 필수입니다.",
        localized_notes={
            "ar_msa": "«ميل-جوت» صلصة أنشوجة، لكنها غالباً تُسخَّن في جيجو فوق شواية لحم الخنزير مع السوجو — يُرجى التحقق من التلوث المتبادل.",
            "ar_gulf": "«ميل-جوت» صلصة أنشوجة، بس في جيجو غالباً تنطبخ فوق شواية لحم الخنزير ومعاها سوجو — انتبه من التلوث المتبادل!",
            "ar_egypt": "«ميل-جوت» صوص سمك، بس في جيجو بيتحط على شواية الخنزير ومعاه كحول — خد بالك من التلوث!",
            "ar_levant": "«ميل-جوت» صلصة سمك، بس بجيجو غالباً بتنسخن على شواية لحم خنزير — انتبه!",
            "id": "Meljeot adalah saus ikan teri, tapi di Jeju sering dipanaskan di atas panggangan babi dengan soju — waspada kontaminasi silang.",
            "ms": "Meljeot ialah sos bilis, tetapi di Jeju lazimnya dipanaskan di atas pemanggang babi — awas pencemaran silang.",
            "en": "Meljeot is anchovy sauce, but in Jeju it is typically heated on pork BBQ grills with soju — check cross-contamination.",
            "ko": "멸치젓 자체는 해산물이지만 보통 흑돼지 불판 위에서 소주를 넣어 끓여 교차오염·알코올 확인이 필수입니다.",
        },
        questions=(Q_CROSS, Q_MIRIN),
    ),
    # --- Web-search grounded Jeju restaurant menu items (11 new entries) ---
    JejuFoodEntry(
        id="nokdu_bindaetteok",
        jeju_term="녹두빈대떡",
        aliases=("녹두빈대떡", "빈대떡", "녹두전"),
        standard_ko="녹두 부침개 (돼지기름·고기 여부 확인)",
        category="fermented_alcohol",
        mistranslation_trap="단순 'Mung Bean Pancake' 번역 시 돼지고기 다짐육·돼지기름(라드) 사용 위험 누락",
        explanation_ko="녹두로 부친 전이지만 한국 노포에서는 다진 돼지고기를 넣거나 돼지기름으로 지지는 경우가 있어 반드시 주방 확인이 필요합니다.",
        localized_notes={
            "ar_msa": "«نوكدو بيندايتوك» فطيرة عدس أخضر، لكن بعض المطاعم تضيف إليها لحم خنزير مفروم أو تقليها بشحم الخنزير — تحقّق من المطبخ أولاً.",
            "ar_gulf": "«نوكدو بيندايتوك» فطيرة ماش (عدس أخضر)، بس بعض المطاعم تحط معاها لحم مفروم أو تقليها بشحم خنزير — اسأل المطبخ أول!",
            "ar_egypt": "«نوكدو بيندايتوك» فطيرة ماش (عدس أخضر)، بس ساعات بيحطوا فيها لحم خنزير أو يقْلوا بدهن خنزير — لازم نتأكد!",
            "ar_levant": "«نوكدو بيندايتوك» فطيرة ماش (عدس أخضر)، بس أحياناً بيضيفوا لحم خنزير أو دهن خنزير للقلي — اسأل المطبخ أول!",
            "id": "Nokdu Bindaetteok adalah panekuk kacang hijau, tapi kadang memakai daging/lemak babi. Pastikan ke dapur dulu!",
            "ms": "Nokdu Bindaetteok ialah lempeng kacang hijau, tetapi kadang kala menggunakan daging/lemak babi. Sahkan dahulu!",
            "en": "Mung bean pancake — traditionally some Korean kitchens add minced pork or fry it in pork lard. Verify first.",
            "ko": "녹두 부침개지만 노포에 따라 다진 돼지고기를 넣거나 돼지기름으로 부치는 경우가 있어 확인이 필요합니다.",
        },
        questions=(Q_PORK_TOPPING, Q_COOKING_OIL),
    ),
    JejuFoodEntry(
        id="jeonbok_mulhoe",
        jeju_term="전복물회",
        aliases=("전복물회", "순옥이네물회", "물회"),
        standard_ko="제주 전복 해산물 물회",
        category="seafood_opportunity",
        mistranslation_trap="해산물 메뉴이지만 고추장·식초 양념에 주정·맛술 포함 여부 확인 필요",
        explanation_ko="전복·해삼·소라 등 해산물이 주재료인 제주 대표 메뉴입니다. 된장·고추장·식초 양념의 주정·알코올 여부만 확인하면 좋은 선택지입니다.",
        localized_notes={
            "ar_msa": "«جونبوك مول-هوي» حساء بارد بأذن البحر والمأكولات البحرية الطازجة — خيار بحري ممتاز بعد التأكد من خلوّ الصلصة من الكحول.",
            "ar_gulf": "«جونبوك مول-هوي» أذن البحر ومأكولات بحرية باردة — خيار بحري ممتاز، بس تأكد إن الصلصة بدون كحول طبخ.",
            "ar_egypt": "«جونبوك مول-هوي» طبق أذن البحر وفواكه بحر بارد — ممتاز جداً، نتأكد بس من الخل والتتبيلة.",
            "ar_levant": "«جونبوك مول-هوي» مأكولات بحرية باردة مع أذن البحر — خيار ممتاز، بس تأكد من الصلصة والخل.",
            "id": "Jeonbok Mulhoe adalah sup dingin abalon & seafood segar khas Jeju — cek apakah saus cabai/cukanya bebas alkohol.",
            "ms": "Jeonbok Mulhoe ialah sup sejuk abalon & makanan laut segar — semak sos cili dan cuka masaknya.",
            "en": "Cold Jeju abalone & seafood soup — a great seafood choice; just verify the chili/vinegar dressing is alcohol-free.",
            "ko": "전복과 해산물이 주재료인 대표 메뉴입니다. 고추장·식초 양념에 주정이나 맛술이 들어가는지만 확인하세요.",
        },
        questions=(Q_VINEGAR_ALC, Q_MIRIN),
    ),
    JejuFoodEntry(
        id="jeonbok_ttukbaegi",
        jeju_term="전복뚝배기",
        aliases=("전복뚝배기", "해물뚝배기", "오분자기뚝배기"),
        standard_ko="전복 해산물 뚝배기탕",
        category="seafood_opportunity",
        mistranslation_trap="해물탕이지만 감칠맛용 소고기 다시다·비린내 제거용 맛술 사용 가능성 있음",
        explanation_ko="전복·딱새우·조개류를 넣고 끓인 해산물 뚝배기입니다. 맛술과 소고기 다시다 사용 여부만 확인하면 안심하고 즐길 수 있습니다.",
        localized_notes={
            "ar_msa": "«جونبوك توكبيغي» طاجن ساخن بأذن البحر والمأكولات البحرية — خيار ممتاز بعد التأكد من الميرين وتوابل اللحم.",
            "ar_gulf": "«جونبوك توكبيغي» طاجن أذن البحر ومأكولات بحرية ساخن — ممتاز بجيجو، بس تأكد من الميرين وبهارات اللحم.",
            "ar_egypt": "«جونبوك توكبيجي» طاجن بحري سخن بأذن البحر والجمبري — حلو جداً، نتأكد بس من بهارات اللحمة وكحول الطبخ.",
            "ar_levant": "«جونبوك توكبيغي» فخارة مأكولات بحرية ساخنة — خيار ممتاز بعد تأكيد سريع من البهارات.",
            "id": "Jeonbok Ttukbaegi adalah sup panas abalon & seafood — pilihan aman setelah cek mirin & kaldu sapi (dashida).",
            "ms": "Jeonbok Ttukbaegi ialah sup panas abalon & makanan laut — pilihan baik selepas semak mirin & perasa lembu.",
            "en": "Hot Jeju abalone & seafood stew — a strong local option once mirin and beef dashida are checked.",
            "ko": "전복·딱새우·조개류를 끓인 해물 뚝배기입니다. 맛술과 소고기 다시다 사용 여부를 확인하세요.",
        },
        questions=(Q_MIRIN, Q_DASHIDA),
    ),
    JejuFoodEntry(
        id="jeonbok_juk",
        jeju_term="전복죽",
        aliases=("전복죽",),
        standard_ko="제주 전복 내장 죽",
        category="seafood_opportunity",
        mistranslation_trap="일반적으로 안전하지만 일부 매장에서 육수 베이스·소고기 다시다를 쓰는 경우 확인 필요",
        explanation_ko="전복과 쌀, 참기름으로 끓인 담백한 죽으로 무슬림 관광객·아이 동반 가족에게 가장 안전한 로컬 메뉴 후보 중 하나입니다.",
        localized_notes={
            "ar_msa": "«جونبوك جوك» عصيدة أرز بأذن البحر وزيت السمسم — خيار لطيف ومناسب للعائلات بعد التأكد من خلوّ المرق من اللحوم.",
            "ar_gulf": "«جونبوك جوك» عصيدة أرز مع أذن البحر وزيت السمسم — خيار هادي ومناسب للعائلة، بس تأكد من المرقة.",
            "ar_egypt": "«جونبوك جوك» شوربة/عصيدة رز بأذن البحر وزيت سمسم — ممتازة للعيلة، نتأكد بس إنه مفيهاش مرقة لحمة.",
            "ar_levant": "«جونبوك جوك» عصيدة أرز مع أذن البحر — خيار لطيف ومناسب بعد تأكيد بسيط من المرقة.",
            "id": "Jeonbok-juk adalah bubur abalon & minyak wijen — sangat ramah keluarga, cukup pastikan kaldunya bebas daging.",
            "ms": "Jeonbok-juk ialah bubur abalon & minyak bijan — sesuai untuk keluarga selepas semakan ringkas stoknya.",
            "en": "Savory Jeju abalone rice porridge — very family-friendly; just verify no meat broth or dashida is added.",
            "ko": "전복과 쌀·참기름으로 끓인 담백한 죽으로 가족 단위 방문객에게 좋은 메뉴입니다. 육수 조미료만 확인하세요.",
        },
        questions=(Q_DASHIDA, Q_MIRIN),
    ),
    JejuFoodEntry(
        id="bibim_guksu",
        jeju_term="비빔국수",
        aliases=("비빔국수", "고기비빔국수"),
        standard_ko="매콤 양념 비빔국수 (돼지 수육 고명 확인)",
        category="fermented_alcohol",
        mistranslation_trap="제주 국수집 비빔국수는 대부분 돼지 수육(돔베고기) 고명이 기본으로 올라감",
        explanation_ko="단순 'Spicy Noodles'로 보이지만 제주 자매국수 등 국수집 비빔국수는 위에 돼지고기 수육을 얹거나 곁들임 육수로 돼지 사골 국물을 주는 경우가 많습니다.",
        localized_notes={
            "ar_msa": "«بيبيم غوكسو» نودلز باردة حارة، لكن مطاعم جيجو غالباً ما تضيف فوقها شرائح لحم خنزير وتقدّم معها مرق خنزير — تحقّق أولاً.",
            "ar_gulf": "«بيبيم غوكسو» نودلز باردة حارة، بس في جيجو غالباً يحطون فوقها شرائح لحم خنزير ويقدمون معاها مرق خنزير — انتبه واسأل!",
            "ar_egypt": "«بيبيم جوكسو» نودلز باردة حراقة، بس في جيجو كتير بيحطوا عليها لحم خنزير وشوربة خنزير جنبها — لازم تسأل!",
            "ar_levant": "«بيبيم غوكسو» نودلز باردة حارة، بس بجيجو غالباً بتيجي مع شرائح لحم خنزير ومرقة خنزير — تأكد من المطبخ!",
            "id": "Bibim-guksu di kedai mi Jeju sering diberi topping irisan daging babi & kuah pendamping tulang babi. Cek dulu!",
            "ms": "Bibim-guksu di kedai mi Jeju lazimnya ditambah hirisan babi & sup sampingan tulang babi. Sahkan dahulu!",
            "en": "Spicy mixed noodles — at Jeju noodle shops this is frequently topped with sliced pork and served with pork broth on the side.",
            "ko": "제주 국수집 비빔국수는 돼지 수육 고명이 올라가고 돼지 사골 육수를 곁들이는 경우가 많아 확인이 필수입니다.",
        },
        questions=(Q_PORK_TOPPING, Q_PORK_BROTH, Q_MIRIN),
    ),
    JejuFoodEntry(
        id="galchi_jorim",
        jeju_term="갈치조림",
        aliases=("갈치조림", "통갈치조림", "은갈치조림"),
        standard_ko="제주 은갈치 매운 조림",
        category="seafood_opportunity",
        mistranslation_trap="생선 자체는 안전하지만 조림 양념에 비린내 제거용 맛술·소주 사용 여부 확인 필요",
        explanation_ko="두툼한 제주 은갈치와 무·감자를 매콤하게 졸인 대표 해산물 요리입니다. 조림 양념의 맛술·소주·소고기 다시다만 확인하면 좋습니다.",
        localized_notes={
            "ar_msa": "«غالتشي جوريم» سمك طازج مطهو بصلصة حارة — خيار بحري مميز في جيجو بعد التأكد من خلوّ الصلصة من كحول الطبخ.",
            "ar_gulf": "«غالتشي جوريم» سمك طازج مطبوخ بصلصة حارة — خيار بحري رائع بجيجو، بس تأكد من عدم وجود كحول طبخ بالصلصة.",
            "ar_egypt": "«جالتشي جوريم» سمك طازج بصوص حراق — أكلة بحرية تحفة في جيجو، بس نتأكد إن التتبيلة من غير ميرين أو سوجو.",
            "ar_levant": "«غالتشي جوريم» سمك طازج مطبوخ بصلصة حارة — خيار ممتاز، بس تأكد إن الصلصة بدون كحول طبخ.",
            "id": "Galchi Jorim adalah ikan layur rebus pedas khas Jeju — pilihan seafood unggulan, cek mirin/alkohol masak pada bumbunya.",
            "ms": "Galchi Jorim ialah ikan timah masak pedas khas Jeju — pilihan makanan laut yang baik, semak alkohol masakan.",
            "en": "Braised Jeju hairtail fish — a signature seafood dish; check whether mirin or soju is used in the braising sauce.",
            "ko": "제주 대표 은갈치 해산물 요리입니다. 비린내 제거용 맛술·소주와 소고기 다시다 사용 여부만 확인하세요.",
        },
        questions=(Q_MIRIN, Q_DASHIDA),
    ),
    JejuFoodEntry(
        id="godeungeo_gui",
        jeju_term="고등어구이",
        aliases=("고등어구이", "고등어 구이"),
        standard_ko="제주 고등어 소금구이",
        category="seafood_opportunity",
        mistranslation_trap="구이 자체는 단순하지만 돼지고기 불판·튀김기름 교차사용 여부 확인 필요",
        explanation_ko="소금 간만으로 굽는 제주 고등어구이는 가장 안전한 로컬 해산물 메뉴 중 하나입니다. 돼지고기와 같은 불판·기름을 쓰는지와 맛술 도포 여부만 확인하세요.",
        localized_notes={
            "ar_msa": "«غودونغو غوي» سمك ماكريل مشوي بالملح — من أكثر الخيارات البحرية أماناً بعد التأكد من عدم مشاركة الشواية مع لحم الخنزير.",
            "ar_gulf": "«غودونغو غوي» سمك ماكريل مشوي — من أسهل الخيارات البحرية! تأكد بس إن الشواية مو مشتركة مع لحم خنزير.",
            "ar_egypt": "«جودونجو جوي» سمك ماكريل مشوي — اختيار ممتاز وسهل، نتأكد بس إن الشواية مش بتاعة خنزير.",
            "ar_levant": "«غودونغو غوي» سمك ماكريل مشوي — خيار بحري ممتاز، بس تأكد من الشواية وزيت القلي.",
            "id": "Godeungeo-gui adalah ikan makarel panggang garam — pilihan paling aman, cukup cek panggangan tidak dipakai bersama babi.",
            "ms": "Godeungeo-gui ialah ikan kembung bakar — pilihan paling selamat, pastikan pemanggang tidak dikongsi dengan babi.",
            "en": "Grilled Jeju mackerel — one of the safest local seafood dishes; just confirm no shared pork grill or cooking wine.",
            "ko": "소금으로 구운 고등어는 안전한 해산물 선택지입니다. 돼지고기 불판 교차사용과 맛술 여부만 확인하세요.",
        },
        questions=(Q_CROSS, Q_MIRIN),
    ),
    JejuFoodEntry(
        id="okdom_gui",
        jeju_term="옥돔구이",
        aliases=("옥돔구이", "옥돔 구이"),
        standard_ko="제주 옥돔 구이",
        category="seafood_opportunity",
        mistranslation_trap="굽는 기름·불판 교차오염 및 비린내 제거용 술 사용 여부 확인 필요",
        explanation_ko="제주 특산 고급 생선인 옥돔구이입니다. 참기름·식용유만 쓰고 돼지고기와 도구를 분리하는지 확인하면 안심할 수 있습니다.",
        localized_notes={
            "ar_msa": "«أوكدوم غوي» سمك جيجو الفاخر المشوي — خيار بحري ممتاز بعد التأكد من الزيت النباتي وفصل الشواية.",
            "ar_gulf": "«أوكدوم غوي» سمك جيجو الفاخر مشوي — خيار بحري ممتاز، تأكد بس من الزيت والشواية.",
            "ar_egypt": "«أوكدوم جوي» سمك مشوي مميز من جيجو — حلو جداً، نتأكد بس إنه بيتشوي بزيت نباتي وشواية منفصلة.",
            "ar_levant": "«أوكدوم غوي» سمك مشوي من جيجو — خيار بحري ممتاز بعد تأكيد الزيت والشواية.",
            "id": "Okdom-gui adalah ikan tilefish panggang khas Jeju — cukup konfirmasi minyak nabati & panggangan terpisah.",
            "ms": "Okdom-gui ialah ikan panggang mewah khas Jeju — pastikan minyak sayuran & pemanggang berasingan.",
            "en": "Grilled Jeju red tilefish — a prized local seafood dish; check cooking oil and separate grill use.",
            "ko": "제주 특산 생선 구이입니다. 굽는 기름(식용유)과 불판 분리 사용 여부만 확인하세요.",
        },
        questions=(Q_CROSS, Q_COOKING_OIL),
    ),
    JejuFoodEntry(
        id="omegi_tteok",
        jeju_term="오메기떡",
        aliases=("오메기떡", "오매기떡"),
        standard_ko="제주 차조 팥고물 전통떡",
        category="seafood_opportunity",
        mistranslation_trap="전통 오메기떡은 채식이지만 우유크림·초코 퓨전 제품은 젤라틴·유화제·주정 확인 필요",
        explanation_ko="기본 오메기떡은 차조·쑥·팥·견과류 기반의 안전한 제주 전통 간식입니다. 크림·초코 퓨전이나 장기보관 포장 제품은 젤라틴·유화제·주정을 확인하세요.",
        localized_notes={
            "ar_msa": "«أوميغي توك» حلوى جيجو التقليدية بالدخن والفاصوليا الحمراء — الأصلية نباتية، لكن تحقّق من الجيلاتين في الأصناف المحشوة بالكريمة أو الشوكولاتة.",
            "ar_gulf": "«أوميغي توك» حلوى جيجو التقليدية بالدخن والفاصوليا الحمراء — الأصلية نباتية، بس لو فيها كريمة أو شوكولاتة تأكد من الجيلاتين والكحول.",
            "ar_egypt": "«أوميجي توك» حلى جيجو التقليدي — العادي نباتي وتمام، بس لو بالكريمة أو الشوكولاتة اسأل عن الجيلاتين.",
            "ar_levant": "«أوميغي توك» حلوى تقليدية من جيجو — العادية نباتية، بس تأكد من الجيلاتين لو فيها كريمة أو شوكولاتة.",
            "id": "Omegi-tteok tradisional berbahan milet & kacang merah (nabati). Jika varian krim/cokelat, cek gelatin & alkohol.",
            "ms": "Omegi-tteok tradisional diperbuat daripada bijirin & kacang merah. Jika berperisa krim/coklat, semak gelatin.",
            "en": "Traditional Jeju millet rice cake with red bean — naturally plant-based; check cream/chocolate variants for gelatin.",
            "ko": "전통 오메기떡은 차조·팥·견과 기반 채식 간식입니다. 크림·초코 퓨전 제품은 젤라틴·주정을 확인하세요.",
        },
        questions=(Q_VINEGAR_ALC, Q_COOKING_OIL),
    ),
    JejuFoodEntry(
        id="gyeran_jjim",
        jeju_term="계란찜",
        aliases=("계란찜", "달걀찜"),
        standard_ko="뚝배기 계란찜",
        category="seafood_opportunity",
        mistranslation_trap="흑돼지집 계란찜은 육수에 소고기 다시다나 맛술(비린내 제거)을 넣는 경우가 있음",
        explanation_ko="계란 자체는 안전하지만 고깃집 계란찜은 육수·조미료(소고기 다시다, 맛술)와 멸치/돼지 육수 여부를 꼭 확인해야 합니다.",
        localized_notes={
            "ar_msa": "«غيران جيم» بيض مطهو على البخار — غالباً ما يكون مناسباً، لكن في مطاعم الشواء يُرجى التأكد من خلوّه من مرق اللحم والميرين.",
            "ar_gulf": "«غيران جيم» بيض مطبوخ بالبخار — غالباً آمن، بس بمطاعم الشواء تأكد إنه بدون مرق لحم أو ميرين.",
            "ar_egypt": "«جيران جيم» بيض على البخار — غالباً تمام، بس نتأكد في مطعم الشواء إنه من غير مرقة لحمة أو كحول طبخ.",
            "ar_levant": "«غيران جيم» بيض مطبوخ بالبخار — غالباً مناسب بعد التأكد إن المرقة بدون لحم أو ميرين.",
            "id": "Gyeran-jjim adalah telur kukus — cek di restoran BBQ agar bebas kaldu daging atau mirin.",
            "ms": "Gyeran-jjim ialah telur kukus — semak di kedai BBQ supaya tiada stok daging atau mirin.",
            "en": "Steamed egg custard — generally safe, though BBQ shops sometimes season it with meat broth or mirin.",
            "ko": "계란 자체는 안전하지만 고깃집에서는 육수에 소고기 다시다·돼지 육수·맛술을 쓰는지 확인하세요.",
        },
        questions=(Q_PORK_BROTH, Q_DASHIDA, Q_MIRIN),
    ),
    JejuFoodEntry(
        id="doenjang_jjigae",
        jeju_term="된장찌개",
        aliases=("된장찌개", "차돌된장찌개"),
        standard_ko="된장찌개 (고깃집은 돼지고기·비계 확인)",
        category="fermented_alcohol",
        mistranslation_trap="단순 'Soybean Paste Soup' 번역 시 고깃집 된장찌개 속 돼지고기·소고기 자투리 완전 누락",
        explanation_ko="이름만 보면 채식 같지만, 제주 흑돼지 구이집 된장찌개는 감칠맛을 위해 돼지고기·비계·소고기 다시다를 넣는 경우가 매우 많습니다.",
        localized_notes={
            "ar_msa": "«دوينجانغ جيجي» حساء معجون الصويا — يبدو نباتياً، لكن مطاعم الشواء في جيجو تضيف إليه غالباً قطع لحم خنزير أو شحم — تحقّق من المطبخ أولاً.",
            "ar_gulf": "«دوينجانغ جيجي» شوربة معجون صويا — شكلها نباتية، بس بمطاعم اللحم غالباً يحطون فيها قطع لحم خنزير أو شحم! اسأل أول.",
            "ar_egypt": "«دوينجانج جيجي» شوربة صويا — شكلها نباتي، بس في مطاعم الشواء كتير بيحطوا قطع خنزير أو دهن! لازم تسأل.",
            "ar_levant": "«دوينجانغ جيجي» شوربة صويا — بتبان نباتية، بس بمطاعم الشواء غالباً بيضيفوا قطع لحم خنزير — اسأل المطبخ!",
            "id": "Doenjang-jjigae terlihat nabati, namun di restoran BBQ Jeju sering dicampur potongan daging/lemak babi. Wajib tanya dapur!",
            "ms": "Doenjang-jjigae kelihatan berasaskan sayuran, tetapi di kedai BBQ Jeju lazimnya ditambah potongan babi. Sahkan dahulu!",
            "en": "Soybean paste stew — sounds vegetarian, but Jeju BBQ restaurants very commonly add pork scraps or non-halal beef.",
            "ko": "채식 국물처럼 보이지만 제주 고깃집 된장찌개는 돼지고기·비계·소고기 다시다를 넣는 경우가 많아 꼭 확인하세요.",
        },
        questions=(Q_PORK_TOPPING, Q_PORK_BROTH, Q_DASHIDA),
    ),
)

PROCESSED_RISK_KEYWORDS: dict[str, tuple[str, str]] = {
    "젤라틴": ("pork", "동물성(돼지/소) 젤라틴 출처 확인 필요"),
    "쇼트닝": ("pork", "동물성/식물성 쇼트닝 구분 필요"),
    "유화제": ("pork", "동물성 유래 유화제 여부 확인 필요"),
    "주정": ("alcohol", "발효 주정(에탄올) 포함"),
    "맛술": ("alcohol", "조리용 알코올(맛술/미림) 포함"),
    "미림": ("alcohol", "조리용 알코올(미림) 포함"),
    "라드": ("pork", "돼지기름(라드) 포함"),
    "돈지": ("pork", "돼지기름(돈지) 포함"),
    "돼지": ("pork", "돼지고기/돼지 유래 성분 포함"),
}

# Longest-first Jeju culinary & elderly-merchant phrase normalizer
JEJU_MERCHANT_PHRASE_MAP: tuple[tuple[str, str], ...] = (
    ("들어가긴 햄수다", "들어가긴 합니다"),
    ("안 들어감수다", "안 들어갑니다"),
    ("안 들엄수다", "안 들어갑니다"),
    ("안 놩수다", "안 넣었습니다"),
    ("안 씀수다", "안 씁니다"),
    ("안 팔암수다", "안 팝니다"),
    ("돗뼈 육수", "돼지뼈 육수"),
    ("돗 육수", "돼지 육수"),
    ("돗궤기", "돼지고기"),
    ("돗고기", "돼지고기"),
    ("돗기름", "돼지기름"),
    ("돗비계", "돼지비계"),
    ("도새기", "돼지"),
    ("돗뼈", "돼지뼈"),
    ("ᄀᆞ치", "같이"),
    ("안 들언", "안 들어가서"),
    ("써마씨", "씁니다"),
    ("지점수다", "부칩니다"),
    ("굽수다", "굽습니다"),
    ("잡암수다", "잡습니다"),
    ("팔앙", "팔아서"),
    ("됨수다", "됩니다"),
    ("끓연", "끓여서"),
    ("끓여신디", "끓였는데"),
    ("끓여시난", "끓였으니까"),
    ("끓임수다", "끓입니다"),
    ("조림수다", "조립니다"),
    ("팔암수다", "팝니다"),
    ("해줌수다", "해줍니다"),
    ("괜찮암수다", "괜찮습니다"),
    ("들엄수다", "들어갑니다"),
    ("들엄수과", "들어갑니까"),
    ("놩수다", "넣었습니다"),
    ("햄수다", "합니다"),
    ("이수다", "있습니다"),
    ("없수다", "없습니다"),
    ("씀수다", "씁니다"),
    ("냄수다", "냅니다"),
    ("섞언", "섞어서"),
    ("빼곡", "빼고"),
    ("안 놩", "안 넣고"),
    ("지질 때", "부칠 때"),
    ("먹어보게", "먹어보세요"),
    ("들언", "들어가서"),
    ("놩", "넣어"),
    ("쪼끔", "조금"),
    ("하영", "많이"),
    ("수애", "제주 순대(돼지 선지)"),
    ("구살", "성게"),
    ("깅이", "게"),
    ("각재기", "전갱이"),
    ("객주리", "쥐치"),
    ("보말", "바다 고둥"),
    ("돗", "돼지"),
)


def normalize_jeju_text_rule(text: str) -> str:
    """Rule-based Jeju culinary phrase normalizer (longest-first fallback when MLX is offline)."""
    normalized = text
    for dialect_tok, std_tok in sorted(JEJU_MERCHANT_PHRASE_MAP, key=lambda kv: len(kv[0]), reverse=True):
        if dialect_tok in normalized:
            normalized = normalized.replace(dialect_tok, std_tok)
    return normalized


def evaluate_menu_input(
    text: str,
    strictness: str = "standard",
    target_lang: str = "ar_gulf",
    kitchen_answers: dict[str, bool] | None = None,
    model_translation: str | None = None,
) -> dict[str, Any]:
    """Evaluate a Jeju menu item, ingredient label, or merchant dialect utterance."""
    if strictness not in STRICTNESS_LEVELS:
        strictness = "standard"
    if target_lang not in LANG_PROFILES:
        target_lang = "ar_gulf"

    answers = kitchen_answers or {}
    lang_profile = LANG_PROFILES[target_lang]
    cleaned = text.strip()
    search_text = f"{cleaned} {model_translation}".strip() if model_translation else cleaned

    matched_entries: list[JejuFoodEntry] = []
    for entry in JEJU_FOOD_ITEMS:
        if any(alias in search_text for alias in entry.aliases):
            matched_entries.append(entry)

    detected_processed: list[dict[str, str]] = []
    for kw, (risk_type, desc) in PROCESSED_RISK_KEYWORDS.items():
        if kw in search_text:
            detected_processed.append({"keyword": kw, "risk_type": risk_type, "note": desc})

    # Determine base traffic light & questions
    questions_map: dict[str, KitchenQuestion] = {}
    has_hard_pork = False
    has_alcohol_or_ferment = False
    has_seafood_only = False

    for entry in matched_entries:
        if entry.category == "hidden_pork":
            has_hard_pork = True
        elif entry.category == "fermented_alcohol":
            has_alcohol_or_ferment = True
        elif entry.category == "seafood_opportunity":
            has_seafood_only = True
        for q in entry.questions:
            questions_map[q.id] = q

    for item in detected_processed:
        if item["keyword"] in ("라드", "돈지", "돼지"):
            has_hard_pork = True
        elif item["risk_type"] == "alcohol":
            has_alcohol_or_ferment = True
            questions_map[Q_MIRIN.id] = Q_MIRIN
        else:
            questions_map[Q_PORK_BROTH.id] = Q_PORK_BROTH

    # If nothing matched from KB, avoid hallucinating safety -> force kitchen check!
    unknown_item = not matched_entries and not detected_processed
    if unknown_item:
        questions_map[Q_PORK_BROTH.id] = Q_PORK_BROTH
        questions_map[Q_MIRIN.id] = Q_MIRIN
        if strictness == "strict":
            questions_map[Q_CROSS.id] = Q_CROSS

    # Filter questions by strictness
    active_questions: list[KitchenQuestion] = []
    for q in questions_map.values():
        if strictness == "flexible" and q.risk_type in ("alcohol", "cross_contamination", "animal_seasoning"):
            continue
        if strictness == "standard" and q.risk_type == "cross_contamination":
            continue
        active_questions.append(q)

    # Traffic light decision
    if has_hard_pork:
        traffic_light = "red"
        active_questions = []  # Already definitively pork -> no need to ask kitchen
    else:
        # Check merchant's kitchen answers if provided
        risk_confirmed = False
        all_answered = len(active_questions) > 0 and all(q.id in answers for q in active_questions)
        for q in active_questions:
            if q.id in answers and answers[q.id] is True and q.yes_means_risk:
                risk_confirmed = True

        if risk_confirmed:
            traffic_light = "red"
        elif strictness == "flexible" and has_seafood_only and not active_questions:
            traffic_light = "green"
        elif strictness == "flexible" and has_alcohol_or_ferment and not active_questions:
            traffic_light = "green"
        elif all_answered and not risk_confirmed:
            # Strict mode still warns that venue is uncertified even if kitchen says no pork/alcohol
            traffic_light = "green" if strictness != "strict" else "yellow"
        elif not active_questions and not unknown_item:
            traffic_light = "green"
        else:
            traffic_light = "yellow"

    # Compose localized headline & notes (strictly never claiming uncertified "حلال")
    if traffic_light == "red" and any(q.id in answers for q in active_questions):
        headline = lang_profile["verified_avoid"]
    elif traffic_light == "green" and len(answers) > 0:
        headline = lang_profile["verified_safe"]
    else:
        headline = lang_profile["traffic"][traffic_light]

    localized_notes = [e.localized_notes[target_lang] for e in matched_entries]
    if not localized_notes:
        if target_lang.startswith("ar_"):
            localized_notes.append(
                "هذا الصنف غير موجود في قائمة المكونات المؤكدة — لا نخمّن المكونات أبداً، اسأل المطبخ بالبطاقة السريعة."
            )
        elif target_lang == "id":
            localized_notes.append(
                "Menu ini belum terverifikasi di DB — AI tidak menebak bahan rahasia dapur. Gunakan kartu Ya/Tidak."
            )
        elif target_lang == "ms":
            localized_notes.append(
                "Menu ini belum disahkan dalam pangkalan data — AI tidak meneka bahan dapur. Sila guna kad Ya/Tidak."
            )
        elif target_lang == "ko":
            localized_notes.append(
                "DB에 아직 등록되지 않은 메뉴입니다. 숨은 조리 변수를 추측하지 않고 주방 확인 카드로 안내합니다."
            )
        else:
            localized_notes.append(
                "Item not yet verified in local recipe DB — AI blocks guessing hidden kitchen variables. Use the 3-sec card."
            )

    normalized_ko = model_translation or normalize_jeju_text_rule(cleaned)

    return {
        "input_text": cleaned,
        "normalized_korean": normalized_ko,
        "translation_source": "mlx_qwen3_0.6b" if model_translation else "jeju_food_kb_rule",
        "strictness": STRICTNESS_LEVELS[strictness],
        "target_lang": {
            "code": lang_profile["code"],
            "name": lang_profile["name"],
            "dir": lang_profile["dir"],
            "lang_attr": lang_profile["lang_attr"],
        },
        "traffic_light": traffic_light,
        "halal_claim_blocked": True,
        "detected_terms": [
            {
                "id": e.id,
                "jeju_term": e.jeju_term,
                "standard_ko": e.standard_ko,
                "category": e.category,
                "mistranslation_trap": e.mistranslation_trap,
                "explanation_ko": e.explanation_ko,
            }
            for e in matched_entries
        ],
        "detected_processed": detected_processed,
        "kitchen_questions": [
            {
                "id": q.id,
                "korean_card": q.korean_card,
                "jeju_hint": q.jeju_hint,
                "risk_type": q.risk_type,
                "answer": answers.get(q.id),
            }
            for q in active_questions
        ],
        "localized_output": {
            "headline": headline,
            "notes": localized_notes,
            "kitchen_prompt": lang_profile["kitchen_prompt"],
            "disclaimer": lang_profile["disclaimer"],
        },
        "merchant_qr_profile": {
            "dish_title": matched_entries[0].jeju_term if matched_entries else cleaned[:24],
            "standard_ko": matched_entries[0].standard_ko if matched_entries else normalized_ko[:32],
            "verified_status": traffic_light,
            "answered_checks": len(answers),
            "uncertified_badge_rule": "NO_HALAL_OVERCLAIM",
        },
    }


def get_preset_scenarios() -> list[dict[str, str]]:
    """Demo presets highlighting the exact failure modes of generic translators & LLMs."""
    return [
        {
            "id": "momguk",
            "label": "몸국 (Body Soup 오역 방지)",
            "text": "오늘 특선: 제주 전통 몸국 10,000원",
            "tag": "숨은 돼지육수",
        },
        {
            "id": "gosari",
            "label": "고사리육개장 (소고기 환각 방지)",
            "text": "우진식당 고사리육개장 — 육지 육개장이랑 다릅니다",
            "tag": "환각 통제",
        },
        {
            "id": "bingtteok",
            "label": "동문시장 빙떡 (돼지기름 확인)",
            "text": "동문시장 할망 빙떡 — 지질 때 기름 확인 필요",
            "tag": "3초 주방카드",
        },
        {
            "id": "gaekjuri",
            "label": "객주리조림 (제주어 해산물)",
            "text": "오늘 들어온 생물 객주리조림, 맛술 안 놩 조림수다",
            "tag": "해산물 기회",
        },
        {
            "id": "gusal",
            "label": "구살국 (성게미역국)",
            "text": "제주 구살국 · 보말칼국수 — 돗고기 안 들엄수다",
            "tag": "상인 제주어",
        },
        {
            "id": "swindari",
            "label": "쉰다리 · 특산품 원재료",
            "text": "제주 전통 쉰다리 음료 / 젤라틴·주정 포함 과자",
            "tag": "발효·가공식품",
        },
    ]
