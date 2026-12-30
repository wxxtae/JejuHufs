"""Rafiq (رفيق) Jeju companion extensions: JCC vs Halal shopping & cultural stories.

Implements the two companion moments alongside the core 'Eat' (menu scanner &
Jeju dialect interpreter) flow:
1. Shop (사기 · JCC): distinguishes Jeju Cosmetic Certification (JCC) from
   official religious certification and provides a 3-second Korean staff card.
2. Explore (둘러보기): connects Jeju heritage (Manjanggul, Haenyeo, Dongmun
   Market) to familiar Gulf/Middle Eastern cultural touchpoints in 7 languages.
"""

from __future__ import annotations

from typing import Any

from .halal_kb import LANG_PROFILES


SHOPPING_JCC_ITEMS: tuple[dict[str, Any], ...] = (
    {
        "id": "jeju_greentea_cream",
        "name_ko": "제주 녹차 수분크림 (JCC 인증)",
        "jcc_verified": True,
        "halal_cert_status": "unknown",
        "risk_ingredients_ko": "글리세린(동물성/식물성 출처), 에탄올(알코올)",
        "staff_card_ko": "이 제품에 공식 할랄 인증이나 동물성 원료·에탄올(알코올) 포함 정보가 있나요?",
        "localized": {
            "ar_msa": {
                "title": "كريم الشاي الأخضر (شهادة جيجو JCC)",
                "jcc_badge": "أصل جيجو JCC: مؤكّد",
                "cert_badge": "شهادة دينية رسمية: غير مؤكّدة",
                "summary": "تشير شهادة JCC إلى أن المكونات من جيجو فقط، وليست شهادة دينية رسمية. استفسر من الموظف عن مصدر الجليسرين والكحول.",
                "check_items": "المكونات للتحقق: الجليسرين (نباتي/حيواني) والإيثانول",
            },
            "ar_gulf": {
                "title": "كريم الشاي الأخضر (شهادة جيجو JCC)",
                "jcc_badge": "أصل جيجو JCC: مؤكد",
                "cert_badge": "شهادة دينية رسمية: غير مؤكدة",
                "summary": "شهادة JCC تعني إن المكونات من جيجو فقط، وليست شهادة دينية رسمية. اسأل الموظف عن مصدر الجليسرين والكحول.",
                "check_items": "المكونات للتحقق: الجليسرين (نباتي/حيواني) والإيثانول",
            },
            "ar_egypt": {
                "title": "كريم الشاي الأخضر (شهادة جيجو JCC)",
                "jcc_badge": "أصل جيجو JCC: مؤكد",
                "cert_badge": "شهادة رسمية: غير مؤكدة",
                "summary": "علامة JCC معناها إن المنتج أصلي من جيجو بس، مش شهادة دينية. اسأل الموظف عن الجليسرين والكحول.",
                "check_items": "مكونات لازم نتأكد منها: الجليسرين والكحول",
            },
            "ar_levant": {
                "title": "كريم الشاي الأخضر (شهادة جيجو JCC)",
                "jcc_badge": "أصل جيجو JCC: مؤكد",
                "cert_badge": "شهادة رسمية: غير مؤكدة",
                "summary": "شهادة JCC بتأكد إن المكونات من جيجو فقط، مو شهادة دينية رسمية. اسأل الموظف عن الجليسرين والإيثانول.",
                "check_items": "مكونات للتحقق: الجليسرين والإيثانول",
            },
            "id": {
                "title": "Krim Teh Hijau Jeju (Sertifikat JCC)",
                "jcc_badge": "Asal Jeju (JCC): Terverifikasi",
                "cert_badge": "Sertifikasi resmi: Belum diketahui",
                "summary": "JCC hanya menjamin bahan asli Jeju, bukan sertifikat keagamaan. Tanyakan sumber gliserin dan etanol ke staf.",
                "check_items": "Bahan perlu dicek: gliserin (nabati/hewani), etanol",
            },
            "ms": {
                "title": "Krim Teh Hijau Jeju (Sijil JCC)",
                "jcc_badge": "Asal Jeju (JCC): Disahkan",
                "cert_badge": "Pensijilan rasmi: Tidak diketahui",
                "summary": "JCC mengesahkan bahan tempatan Jeju sahaja, bukan pensijilan agama. Semak sumber gliserin dan etanol.",
                "check_items": "Ramuan perlu disemak: gliserin, etanol",
            },
            "en": {
                "title": "Jeju Green Tea Cream (JCC Certified)",
                "jcc_badge": "Jeju Origin (JCC): Verified",
                "cert_badge": "Religious cert: Unknown",
                "summary": "JCC certifies Jeju-sourced ingredients only — it is NOT a religious certification. Check glycerin origin and ethanol.",
                "check_items": "Check: glycerin source (plant/animal), ethanol",
            },
            "ko": {
                "title": "제주 녹차 수분크림 (JCC 인증)",
                "jcc_badge": "제주산 JCC: 확인됨",
                "cert_badge": "할랄 인증: 모름 (별도 확인)",
                "summary": "제주화장품인증(JCC)은 제주산 원료 인증이며 할랄 인증이 아닙니다. 글리세린 출처와 에탄올 여부를 확인하세요.",
                "check_items": "확인 성분: 글리세린(식물성/동물성), 에탄올",
            },
        },
    },
    {
        "id": "camellia_oil",
        "name_ko": "제주 동백 오일 세럼 (JCC 인증)",
        "jcc_verified": True,
        "halal_cert_status": "unknown",
        "risk_ingredients_ko": "식물성 단일 오일 여부, 향료 용매(알코올)",
        "staff_card_ko": "이 동백 오일에 동물성 성분이나 에탄올(알코올)이 들어가나요?",
        "localized": {
            "ar_msa": {
                "title": "سيروم زيت الكاميليا (شهادة JCC)",
                "jcc_badge": "أصل جيجو JCC: مؤكّد",
                "cert_badge": "شهادة رسمية: غير مؤكّدة",
                "summary": "زيت الكاميليا نباتي الأصل وخيار ممتاز، لكن تحقّق من الموظف بشأن خلوّ العطر من الكحول أو المكونات الحيوانية.",
                "check_items": "المكونات للتحقق: زيت نباتي ١٠٠٪ أم يحتوي على كحول عطري",
            },
            "ar_gulf": {
                "title": "سيروم زيت الكاميليا (شهادة JCC)",
                "jcc_badge": "أصل جيجو JCC: مؤكد",
                "cert_badge": "شهادة رسمية: غير مؤكدة",
                "summary": "زيت الكاميليا نباتي بالأصل وخيار ممتاز، بس تأكد من الموظف إن العطر ما فيه كحول أو مكونات حيوانية.",
                "check_items": "المكونات للتحقق: زيت نباتي ١٠٠٪ أم فيه كحول عطري",
            },
            "ar_egypt": {
                "title": "سيروم زيت الكاميليا (شهادة JCC)",
                "jcc_badge": "أصل جيجو JCC: مؤكد",
                "cert_badge": "شهادة رسمية: غير مؤكدة",
                "summary": "زيت الكاميليا نباتي وحلو جداً، نتأكد بس من الموظف إنه من غير كحول أو إضافات حيوانية.",
                "check_items": "مكونات للتحقق: زيت نباتي صافي / كحول عطري",
            },
            "ar_levant": {
                "title": "سيروم زيت الكاميليا (شهادة JCC)",
                "jcc_badge": "أصل جيجو JCC: مؤكد",
                "cert_badge": "شهادة رسمية: غير مؤكدة",
                "summary": "زيت الكاميليا نباتي بالأصل، بس اسأل الموظف إذا فيه كحول بالعطر أو أي مكون حيواني.",
                "check_items": "مكونات للتحقق: زيت نباتي صافي، كحول عطري",
            },
            "id": {
                "title": "Serum Minyak Kamelia Jeju (JCC)",
                "jcc_badge": "Asal Jeju (JCC): Terverifikasi",
                "cert_badge": "Sertifikasi resmi: Belum diketahui",
                "summary": "Minyak kamelia murni berasal dari tumbuhan, namun pastikan tidak ada alkohol pelarut parfum atau bahan hewani.",
                "check_items": "Bahan perlu dicek: minyak nabati murni, alkohol parfum",
            },
            "ms": {
                "title": "Serum Minyak Camellia Jeju (JCC)",
                "jcc_badge": "Asal Jeju (JCC): Disahkan",
                "cert_badge": "Pensijilan rasmi: Tidak diketahui",
                "summary": "Minyak camellia berasaskan tumbuhan, tetapi semak sama ada pewangi mengandungi alkohol atau ramuan haiwan.",
                "check_items": "Ramuan perlu disemak: minyak tumbuhan tulen, alkohol",
            },
            "en": {
                "title": "Jeju Camellia Oil Serum (JCC Certified)",
                "jcc_badge": "Jeju Origin (JCC): Verified",
                "cert_badge": "Religious cert: Unknown",
                "summary": "Camellia oil is naturally plant-based, but confirm with staff whether fragrance alcohol or animal derivatives are added.",
                "check_items": "Check: pure plant oil vs fragrance ethanol",
            },
            "ko": {
                "title": "제주 동백 오일 세럼 (JCC 인증)",
                "jcc_badge": "제주산 JCC: 확인됨",
                "cert_badge": "할랄 인증: 모름 (별도 확인)",
                "summary": "동백 오일은 식물성 기반이지만 향료 용매(알코올)나 동물성 유래 성분이 섞였는지 직원에게 확인하세요.",
                "check_items": "확인 성분: 단일 식물성 오일 여부, 향료 에탄올",
            },
        },
    },
    {
        "id": "hallabong_collagen",
        "name_ko": "제주 감귤 콜라겐 젤리",
        "jcc_verified": False,
        "halal_cert_status": "caution",
        "risk_ingredients_ko": "콜라겐(돼지/어류 출처), 젤라틴, 주정",
        "staff_card_ko": "이 젤리의 콜라겐·젤라틴이 돼지 유래인가요, 생선(어류) 유래인가요?",
        "localized": {
            "ar_msa": {
                "title": "جيلي الكولاجين بيوسفي جيجو",
                "jcc_badge": "منتج محلي (دون JCC)",
                "cert_badge": "تنبيه مكونات: تحقّق من مصدر الكولاجين",
                "summary": "تحتوي كثير من منتجات الجيلي على جيلاتين أو كولاجين مشتق من الخنزير — تأكد من أنه بحري (من السمك) وخالٍ من الكحول.",
                "check_items": "المكونات للتحقق: مصدر الكولاجين والجيلاتين (خنزير أم سمك)",
            },
            "ar_gulf": {
                "title": "جيلي الكولاجين بيوسفي جيجو",
                "jcc_badge": "منتج محلي (بدون JCC)",
                "cert_badge": "تنبيه مكونات: تحقق من الكولاجين",
                "summary": "كثير من منتجات الجيلي فيها جيلاتين أو كولاجين من الخنزير — لازم تتأكد إنه بحري (سمك) وبدون كحول.",
                "check_items": "المكونات للتحقق: مصدر الكولاجين والجيلاتين (خنزير أم سمك)",
            },
            "ar_egypt": {
                "title": "جيلي الكولاجين بيوسفي جيجو",
                "jcc_badge": "منتج محلي (بدون JCC)",
                "cert_badge": "انتبه: اسأل عن الكولاجين",
                "summary": "الجيلي كتير بيبقى فيه جيلاتين أو كولاجين خنزير — لازم تتأكد من الموظف إنه من السمك بس.",
                "check_items": "مكونات للتحقق: مصدر الكولاجين والجيلاتين",
            },
            "ar_levant": {
                "title": "جيلي الكولاجين بيوسفي جيجو",
                "jcc_badge": "منتج محلي (بدون JCC)",
                "cert_badge": "انتبه: تحقق من الجيلاتين",
                "summary": "الجيلي غالباً فيه جيلاتين أو كولاجين حيواني — اسأل الموظف إذا المصدر سمك ولا خنزير.",
                "check_items": "مكونات للتحقق: الكولاجين، الجيلاتين، الكحول",
            },
            "id": {
                "title": "Jeli Kolagen Jeruk Jeju",
                "jcc_badge": "Oleh-oleh lokal",
                "cert_badge": "Perhatian: Cek sumber kolagen",
                "summary": "Produk jeli sering memakai gelatin/kolagen babi. Pastikan sumbernya dari ikan (fish collagen) dan bebas alkohol.",
                "check_items": "Bahan perlu dicek: kolagen/gelatin (babi vs ikan), alkohol",
            },
            "ms": {
                "title": "Jeli Kolagen Oren Jeju",
                "jcc_badge": "Produk tempatan",
                "cert_badge": "Perhatian: Semak kolagen",
                "summary": "Produk jeli lazimnya mengandungi gelatin/kolagen babi. Sahkan ia berasaskan ikan dan tiada alkohol.",
                "check_items": "Ramuan perlu disemak: sumber kolagen/gelatin",
            },
            "en": {
                "title": "Jeju Tangerine Collagen Jelly",
                "jcc_badge": "Local souvenir",
                "cert_badge": "Caution: Verify collagen source",
                "summary": "Jelly snacks often use pork-derived gelatin or collagen. Always verify whether it is fish-based and alcohol-free.",
                "check_items": "Check: collagen/gelatin source (pork vs fish), spirit",
            },
            "ko": {
                "title": "제주 감귤 콜라겐 젤리",
                "jcc_badge": "제주 특산 간식",
                "cert_badge": "성분 주의: 콜라겐·젤라틴 확인",
                "summary": "젤리류는 돼지 유래 젤라틴·콜라겐이 쓰이는 경우가 많습니다. 어류(피쉬) 콜라겐인지 직원에게 확인하세요.",
                "check_items": "확인 성분: 콜라겐·젤라틴 출처(돼지/어류), 주정",
            },
        },
    },
    {
        "id": "jeju_green_tea_leaf",
        "name_ko": "제주 유기농 녹차 잎차 선물세트",
        "jcc_verified": True,
        "halal_cert_status": "unknown",
        "risk_ingredients_ko": "가향 녹차의 향료 알코올·혼합 원료 여부",
        "staff_card_ko": "이 녹차는 순수 찻잎 100%인가요, 아니면 가향(향료·알코올)이 들어가나요?",
        "localized": {
            "ar_msa": {
                "title": "شاي جيجو الأخضر العضوي (أوراق كاملة)",
                "jcc_badge": "منتج جيجو طبيعي",
                "cert_badge": "شهادة رسمية: غير مؤكّدة",
                "summary": "أوراق الشاي النقية ١٠٠٪ خيار هدية ممتاز — تحقّق فقط من خلوّ الأصناف المنكّهة من مذيبات كحولية.",
                "check_items": "المكونات للتحقق: أوراق شاي نقية ١٠٠٪ أم منكّهة",
            },
            "ar_gulf": {
                "title": "شاي جيجو الأخضر العضوي (أوراق)",
                "jcc_badge": "منتج جيجو طبيعي",
                "cert_badge": "شهادة رسمية: غير مؤكدة",
                "summary": "أوراق الشاي الصافية ١٠٠٪ خيار هدية رائع — تأكد بس إذا كانت منكّهة بنكهات تحتوي على كحول.",
                "check_items": "المكونات للتحقق: أوراق شاي صافية ١٠٠٪ أم منكّهة",
            },
            "ar_egypt": {
                "title": "شاي جيجو الأخضر العضوي",
                "jcc_badge": "منتج جيجو طبيعي",
                "cert_badge": "شهادة رسمية: غير مؤكدة",
                "summary": "ورق الشاي الصافي هدية ممتازة وآمنة — اسأل بس لو عليه نكهات فيها كحول.",
                "check_items": "مكونات للتحقق: شاي صافي ١٠٠٪ بدون نكهات كحولية",
            },
            "ar_levant": {
                "title": "شاي جيجو الأخضر العضوي",
                "jcc_badge": "منتج جيجو طبيعي",
                "cert_badge": "شهادة رسمية: غير مؤكدة",
                "summary": "أوراق الشاي الصافية خيار هدية ممتاز — تأكد بس إنه بدون نكهات مضافة بكحول.",
                "check_items": "مكونات للتحقق: شاي صافي ١٠٠٪ أم منكّه",
            },
            "id": {
                "title": "Daun Teh Hijau Organik Jeju",
                "jcc_badge": "Produk alami Jeju",
                "cert_badge": "Sertifikasi resmi: Belum diketahui",
                "summary": "Daun teh murni 100% cocok sebagai oleh-oleh — cukup cek apakah varian beraroma memakai pelarut alkohol.",
                "check_items": "Bahan perlu dicek: 100% daun teh murni vs perisa",
            },
            "ms": {
                "title": "Daun Teh Hijau Organik Jeju",
                "jcc_badge": "Produk semula jadi Jeju",
                "cert_badge": "Pensijilan rasmi: Tidak diketahui",
                "summary": "Daun teh tulen 100% sesuai sebagai cenderamata — semak sama ada varian berperisa mengandungi alkohol.",
                "check_items": "Ramuan perlu disemak: 100% daun teh tulen",
            },
            "en": {
                "title": "Jeju Organic Green Tea Leaves",
                "jcc_badge": "Jeju natural product",
                "cert_badge": "Religious cert: Unknown",
                "summary": "100% pure tea leaves make a reliable souvenir — just verify flavored blends do not use alcohol-based flavorings.",
                "check_items": "Check: 100% pure tea leaves vs flavored blends",
            },
            "ko": {
                "title": "제주 유기농 녹차 잎차 선물세트",
                "jcc_badge": "제주 원료 확인",
                "cert_badge": "할랄 인증: 모름 (순수 찻잎 확인)",
                "summary": "순수 찻잎 100%는 안전한 선물 후보입니다. 블렌딩·가향 제품의 향료 용매 여부만 확인하세요.",
                "check_items": "확인 성분: 순수 찻잎 100% 여부, 가향 향료",
            },
        },
    },
)


CULTURE_SPOTS: tuple[dict[str, Any], ...] = (
    {
        "id": "dongmun_market",
        "name_ko": "동문시장 · 원도심 야시장",
        "bridge_tag": "중동 전통 수크(سوق) 연결",
        "localized": {
            "ar_msa": {
                "title": "سوق دونغمون التقليدي ← أجواء قريبة من الأسواق الشعبية التراثية",
                "story": "على غرار الأسواق الشعبية النابضة بالحياة، يجمع سوق دونغمون بين الفواكه الطازجة والمأكولات البحرية وأكشاك المساء. ابدأ بأكشاك الحلويات التقليدية ومحلات النودلز القريبة ثم افحص مكوناتها خلال ٣ ثوانٍ.",
                "tip": "يزدحم السوق مساءً · إن كان البائع مشغولاً، انتقل بهدوء إلى الكشك المجاور أو افحص القائمة مسبقاً.",
            },
            "ar_gulf": {
                "title": "سوق دونغمون التقليدي ← أجواء قريبة من السوق الشعبي",
                "story": "مثل الأسواق الشعبية الحيّة في مدننا، يجمع سوق دونغمون بين الفواكه الطازجة والمأكولات البحرية وأكشاك المساء. جرّب أكشاك السوق ومطاعم النودلز القريبة وتأكد من المكونات بضغطة واحدة.",
                "tip": "الممر الرئيسي مزدحم مساءً · لو البائع مشغول لا تضغط، جرّب الكشك المجاور أو افحص القائمة أول.",
            },
            "ar_egypt": {
                "title": "سوق دونجمون التقليدي ← أجواء شبه السوق الشعبي",
                "story": "زي الأسواق الشعبية الحلوة عندنا، سوق دونجمون مليان فواكه جيجو وأكشاك تقليدية. اختار أي محل من السوق تحت عشان تفحص مكونات أكلاته في ٣ ثواني.",
                "tip": "السوق بيزحم بالليل · لو البائع مشغول مفيش مشكلة، اختار محل قريب وافحص المنيو قبل الطلب.",
            },
            "ar_levant": {
                "title": "سوق دونغمون التقليدي ← أجواء قريبة من السوق الشعبي",
                "story": "متل الأسواق الشعبية عندنا، سوق دونغمون بيجمع الفواكه والمأكولات البحرية وأكشاك المساء. اختار من محلات السوق تحت لتفحص المكونات فوراً.",
                "tip": "السوق مزدحم بالمسا · إذا البائع مشغول جرّب الكشك القريب وافحص القائمة أولاً.",
            },
            "id": {
                "title": "Pasar Dongmun — Nuansa Pasar Tradisional (Souq)",
                "story": "Layaknya pasar tradisional yang ramai, Pasar Dongmun memadukan jeruk Jeju, jajanan pasar, dan kedai lokal. Pilih vendor pasar di bawah untuk langsung memeriksa bahan menunya.",
                "tip": "Ramai di malam hari · Jika penjual sibuk, cek menu vendor terdekat terlebih dulu.",
            },
            "ms": {
                "title": "Pasar Dongmun — Suasana Pasar Tradisional (Souq)",
                "story": "Seperti pasar tradisional yang meriah, Pasar Dongmun menghimpunkan snek pasar dan kedai tempatan. Pilih gerai di bawah untuk terus menyemak ramuan menunya.",
                "tip": "Sesak pada waktu malam · Jika peniaga sibuk, semak menu gerai berdekatan dahulu.",
            },
            "en": {
                "title": "Dongmun Traditional Market — Like a Lively Night Souq",
                "story": "Much like a bustling traditional souq, Dongmun blends Jeju citrus, street snacks, and local noodle stalls. Pick a market vendor below to inspect ingredients in 3 seconds.",
                "tip": "Peak crowd after sunset · Check the menu ahead of time so ordering stays calm.",
            },
            "ko": {
                "title": "동문시장 — 중동 전통 수크(Souq)와 닮은 활기찬 시장",
                "story": "감귤과 전통 떡, 시장 먹거리가 어우러진 제주 대표 시장입니다. 시장 안 맛집 벤더를 골라 메뉴 성분을 3초 만에 먼저 확인해 보세요.",
                "tip": "저녁 시간대 혼잡 · 주문 전에 메뉴판 성분 검사로 안심 후보를 먼저 골라두면 편합니다.",
            },
        },
        "recommended_vendors": (
            {
                "board_id": "dongmun_snack",
                "shop_name": "동문시장 떡간식",
                "area": "제주시 동문시장 내부",
                "localized": {
                    "ar_msa": {"tag": "كشك داخل السوق", "pitch": "أكشاك فطائر الحنطة السوداء (بينغ-توك) وحلوى أوميغي التقليدية — تحقّق من زيت القلي بسرعة."},
                    "ar_gulf": {"tag": "كشك داخل السوق", "pitch": "أكشاك بينغ-توك وأوميغي التقليدية داخل السوق — افحص الزيت والمكونات في ٣ ثواني."},
                    "ar_egypt": {"tag": "كشك جوه السوق", "pitch": "فطاير بينج-توك وحلى أوميجي المشهور جوه السوق — اتأكد من الزيت والمكونات بسرعة."},
                    "ar_levant": {"tag": "كشك داخل السوق", "pitch": "فطاير بينغ-توك وحلوى أوميغي جوا السوق — افحص الزيت والمكونات فوراً."},
                    "id": {"tag": "Vendor Pasar", "pitch": "Jajanan khas pasar seperti bingtteok & omegi-tteok — cek minyak olesnya dalam 3 detik."},
                    "ms": {"tag": "Gerai Pasar", "pitch": "Snek pasar tradisi seperti bingtteok & omegi-tteok — semak minyak masaknya segera."},
                    "en": {"tag": "Inside Market", "pitch": "Traditional bingtteok & omegi-tteok market stalls — check griddle oil & ingredients fast."},
                    "ko": {"tag": "시장 내부 벤더", "pitch": "동문시장 대표 빙떡·오메기떡 좌판 — 철판 기름과 발효 성분을 바로 확인해 보세요."},
                },
            },
            {
                "board_id": "jamae_noodle",
                "shop_name": "자매국수 동문국수",
                "area": "제주시 동문 인근",
                "localized": {
                    "ar_msa": {"tag": "نودلز قرب السوق", "pitch": "نودلز الأنشوجة وحلزون البحر بومال قرب السوق — تحقّق من عدم خلط مرق الخنزير."},
                    "ar_gulf": {"tag": "نودلز قرب السوق", "pitch": "نودلز الأنشوجة وبومال قرب السوق — افحص القائمة وتأكد إنها بدون مرق خنزير."},
                    "ar_egypt": {"tag": "نودلز جنب السوق", "pitch": "نودلز أنشوجة وحلزون بحر بومال جنب السوق — افحص المنيو واتأكد من الشوربة."},
                    "ar_levant": {"tag": "نودلز قرب السوق", "pitch": "نودلز أنشوجة وبومال قرب السوق — افحص القائمة وتأكد من المرقة."},
                    "id": {"tag": "Kedai Mi Dekat Pasar", "pitch": "Mi kuah bilis & siput laut bomal dekat pasar — pastikan kuahnya tanpa kaldu babi."},
                    "ms": {"tag": "Kedai Mi Dekat Pasar", "pitch": "Mi bilis & siput laut bomal berdekatan pasar — sahkan tiada stok babi."},
                    "en": {"tag": "Near Market", "pitch": "Anchovy & bomal sea-snail noodles nearby — inspect broth & toppings before ordering."},
                    "ko": {"tag": "시장 인근 맛집", "pitch": "고기국수 외에 멸치국수·보말칼국수 후보를 미리 검사하고 육수 혼합 여부를 확인하세요."},
                },
            },
        ),
    },
    {
        "id": "haenyeo",
        "name_ko": "제주 해녀 문화",
        "bridge_tag": "걸프 옛 진주잡이(غوص اللؤلؤ) 연결",
        "localized": {
            "ar_msa": {
                "title": "غواصات جيجو (هاينيو) ← على خطى غوص اللؤلؤ التراثي في الخليج",
                "story": "مثل غواصي اللؤلؤ القدماء في الخليج العربي، تغوص نساء جيجو من دون أجهزة أكسجين وبنفس واحد لجمع أذن البحر وقنفذ البحر. بعد التعرّف على هذه الثقافة، جرّب مطاعم المأكولات البحرية الطازجة التي تقدّم صيدهن.",
                "tip": "أفضل وقت للزيارة: صباحاً قرب سونغسان أو الساحل · تحقّق فقط من التوابل وميرين الصلصة.",
            },
            "ar_gulf": {
                "title": "غواصات جيجو (هاينيو) ← مثل غوص اللؤلؤ القديم في الخليج",
                "story": "مثل غواصي اللؤلؤ في الخليج قديماً، تغوص نساء جيجو بدون أكسجين وبنفس واحد لجمع أذن البحر وقنفذ البحر. بعد ما تتعرف على قصتهن، جرّب مطاعم البحر الطازج القريبة.",
                "tip": "أفضل وقت صباحاً قرب سونغسان أو الساحل · تأكد سريعاً من البهارات والميرين بس.",
            },
            "ar_egypt": {
                "title": "غواصات جيجو (هاينيو) ← زي غوص اللؤلؤ زمان في الخليج",
                "story": "زي غواصين اللؤلؤ في الخليج زمان، ستات جيجو بيغوصوا من غير أنبوبة أكسجين عشان يجمعوا أذن البحر وقنفذ البحر. بعدها تقدر تجرب مطاعم السمك والمأكولات البحرية الطازجة تحت.",
                "tip": "أحلى وقت الصبح عند الساحل · نتأكد بس من التتبيلة والبهارات في ٣ ثواني.",
            },
            "ar_levant": {
                "title": "غواصات جيجو (هاينيو) ← متل غوص اللؤلؤ القديم بالخليج",
                "story": "متل غواصي اللؤلؤ بالخليج زمان، نساء جيجو بيغوصوا بنفس واحد ليجمعوا أذن البحر وقنفذ البحر. وبعد القصة، جرّب مطاعم السمك والمأكولات البحرية الطازجة القريبة.",
                "tip": "الوقت الأنسب صباحاً قرب الساحل · افحص التوابل والصلصة قبل الطلب.",
            },
            "id": {
                "title": "Haenyeo Jeju — Serupa Penyelam Mutiara Tradisional Teluk",
                "story": "Seperti penyelam mutiara tradisional di Teluk Arab, para perempuan Haenyeo menyelam tanpa tabung oksigen untuk memanen abalon dan bulu babi segar. Lanjutkan dengan mencicipi restoran seafood lokal di bawah.",
                "tip": "Waktu terbaik pagi hari di pesisir · Cukup cek bumbu dan mirin di dapur.",
            },
            "ms": {
                "title": "Haenyeo Jeju — Seperti Penyelam Mutiara Tradisional Teluk",
                "story": "Seperti penyelam mutiara tradisional di Teluk, wanita Haenyeo menyelam dengan satu nafas untuk menuai abalon dan landak laut segar. Teruskan ke restoran makanan laut tempatan di bawah.",
                "tip": "Masa terbaik waktu pagi di pesisir · Semak perasa dan mirin secara ringkas.",
            },
            "en": {
                "title": "Jeju Haenyeo Divers — Echoing Gulf Pearl Diving Heritage",
                "story": "Like historic pearl divers of the Arabian Gulf, Jeju's Haenyeo free-dive on a single breath to harvest abalone and sea urchin. Follow the story straight to fresh coastal seafood kitchens below.",
                "tip": "Best in the morning near the coast · Only quick seasoning and mirin checks needed.",
            },
            "ko": {
                "title": "제주 해녀 — 걸프의 옛 진주잡이 문화와 잇는 이야기",
                "story": "걸프의 옛 진주잡이처럼 산소통 없이 한 숨으로 바다에 들어가 전복과 성게를 채취하는 공동체 문화입니다. 해녀가 올린 제철 해산물을 맛볼 수 있는 주변 식당으로 이어가 보세요.",
                "tip": "오전 성산·해안 방문 추천 · 해산물 식당은 맛술·소고기 다시다만 확인하면 안심 후보가 많습니다.",
            },
        },
        "recommended_vendors": (
            {
                "board_id": "sunok",
                "shop_name": "순옥이네명가 (도두동)",
                "area": "제주시 도두 해안",
                "localized": {
                    "ar_msa": {"tag": "مأكولات بحرية", "pitch": "حساء قنفذ البحر (غوسال) وعصيدة أذن البحر الطازجة من صيد البحر — افحص التوابل بسرعة."},
                    "ar_gulf": {"tag": "مأكولات بحرية", "pitch": "شوربة قنفذ البحر وعصيدة أذن البحر الطازجة — خيار بحري ممتاز بعد فحص سريع."},
                    "ar_egypt": {"tag": "مأكولات بحرية", "pitch": "شوربة قنفذ البحر وطاجن أذن البحر الطازج — افحص البهارات والتتبيلة بسرعة."},
                    "ar_levant": {"tag": "مأكولات بحرية", "pitch": "شوربة قنفذ البحر وأذن البحر الطازج — خيار بحري ممتاز بعد فحص بسيط."},
                    "id": {"tag": "Seafood Haenyeo", "pitch": "Sup bulu babi (gusal) & bubur abalon segar — periksa bumbu kaldunya langsung."},
                    "ms": {"tag": "Makanan Laut", "pitch": "Sup landak laut (gusal) & bubur abalon segar — semak perasa kuahnya segera."},
                    "en": {"tag": "Coastal Seafood", "pitch": "Fresh sea-urchin soup (gusal) & abalone porridge — inspect seasoning in 3 seconds."},
                    "ko": {"tag": "해녀 해산물 맛집", "pitch": "성게미역국(구살국)·전복죽·전복물회 등 대표 해산물 메뉴를 바로 검사해 보세요."},
                },
            },
            {
                "board_id": "olle_galchi",
                "shop_name": "올레 갈치향토식당",
                "area": "서귀포 올레시장",
                "localized": {
                    "ar_msa": {"tag": "سوق أولي", "pitch": "سمك الماكريل والأوكدوم المشوي في سوق أولي — تحقّق من الشواية وصلصة السمك."},
                    "ar_gulf": {"tag": "سوق أولي", "pitch": "سمك ماكريل وأوكدوم مشوي في سوق أولي — افحص الشواية والصلصة بضغطة."},
                    "ar_egypt": {"tag": "سوق أولي", "pitch": "سمك مشوي وطازج في سوق أولي — افحص الشواية والتتبيلة قبل ما تطلب."},
                    "ar_levant": {"tag": "سوق أولي", "pitch": "سمك مشوي وطازج بسوق أولي — افحص الشواية والصلصة بسرعة."},
                    "id": {"tag": "Pasar Olle", "pitch": "Ikan makarel & tilefish panggang di Pasar Olle — cek panggangan & sausnya."},
                    "ms": {"tag": "Pasar Olle", "pitch": "Ikan kembung & okdom bakar di Pasar Olle — semak pemanggang & sosnya."},
                    "en": {"tag": "Olle Market", "pitch": "Grilled mackerel & Jeju red tilefish at Olle Market — verify grill & braising sauce."},
                    "ko": {"tag": "올레시장 생선 맛집", "pitch": "고등어구이·옥돔구이·갈치조림의 맛술과 불판 교차 여부를 바로 확인해 보세요."},
                },
            },
        ),
    },
    {
        "id": "manjanggul",
        "name_ko": "만장굴 · 제주시 원도심",
        "bridge_tag": "사우디 움 지르산 용암동굴 연결",
        "localized": {
            "ar_msa": {
                "title": "كهف مانجانغ-غول ← يشبه كهف أم جرسان في السعودية",
                "story": "على غرار كهف أم جرسان البركاني في حرة خيبر بالسعودية، تشكّل هذا النفق حين برد سطح الحمم وبقي باطنها يتدفّق. عند العودة إلى وسط مدينة جيجو لتناول الطعام، افحص الأطباق الشعبية أولاً لتجنّب مرق الخنزير الخفي.",
                "tip": "مدة الزيارة نحو ٥٠ دقيقة · الحرارة ١١ إلى ٢١ درجة مئوية، يُنصح بسترة خفيفة وحذاء ثابت.",
            },
            "ar_gulf": {
                "title": "كهف مانجانغ-غول ← يشبه كهف أم جرسان في السعودية",
                "story": "مثل كهف أم جرسان البركاني في حرة خيبر بالسعودية، تشكّل هذا النفق عندما برد سطح الحمم وبقي الداخل يتدفق. لو رجعت لوسط مدينة جيجو للأكل، افحص المطاعم الشعبية المشهورة أول عشان تتجنب مرق الخنزير الخفي.",
                "tip": "مدة الزيارة ~٥٠ دقيقة · الحرارة داخل الكهف ١١ إلى ٢١ درجة، خذ جاكيت خفيف وحذاء غير منزلق.",
            },
            "ar_egypt": {
                "title": "كهف مانجانج-جول ← زي كهف أم جرسان البركاني في السعودية",
                "story": "زي كهف أم جرسان في السعودية، النفق ده اتكون من حمم بركانية قديمة. ولما ترجع وسط مدينة جيجو تاكل، افحص المطاعم المشهورة تحت الأول عشان تتجنب شوربة الخنزير المستخبية.",
                "tip": "الزيارة حوالي ٥٠ دقيقة · الجو جوه بارد (١١–٢١ درجة)، هات جاكيت خفيف وكوتشي مريح.",
            },
            "ar_levant": {
                "title": "كهف مانجانغ-غول ← بيشبه كهف أم جرسان بالسعودية",
                "story": "متل كهف أم جرسان البركاني بالسعودية، تشكل هاد النفق من الحمم البركانية. وبس ترجع على وسط جيجو للأكل، افحص قائمة المطاعم الشعبية أولاً لتتجنب مرقة الخنزير الخفية.",
                "tip": "مدة الجولة ~٥٠ دقيقة · الحرارة جوا ١١–٢١ درجة، خذ جاكيت خفيف وحذاء ثابت.",
            },
            "id": {
                "title": "Gua Manjanggul — Serupa Gua Lava Umm Jirsan di Arab Saudi",
                "story": "Seperti gua lava Umm Jirsan di Harrat Khaybar, terowongan ini terbentuk dari aliran lava purba. Saat kembali makan di pusat kota Jeju, periksa dulu restoran lokal populer di bawah agar aman dari kaldu babi tersembunyi.",
                "tip": "Durasi ~50 menit · Suhu di dalam 11–21°C, bawa jaket tipis dan sepatu antiselip.",
            },
            "ms": {
                "title": "Gua Manjanggul — Seperti Gua Lava Umm Jirsan di Arab Saudi",
                "story": "Seperti gua lava Umm Jirsan, terowong ini terbentuk daripada aliran lava purba. Apabila pulang menjamu selera di pusat bandar Jeju, semak dahulu menu kedai terkenal di bawah.",
                "tip": "Tempoh ~50 minit · Suhu dalaman 11–21°C, bawa jaket nipis dan kasut tidak licin.",
            },
            "en": {
                "title": "Manjanggul Lava Tube — Like Saudi Arabia's Umm Jirsan",
                "story": "Just like Saudi Arabia's Umm Jirsan lava tube, this volcanic tunnel formed millennia ago. Heading back into Jeju City for dinner? Inspect famous local restaurants below to spot hidden pork broths first.",
                "tip": "Allow ~50 min · Inside temp stays 11–21°C; wear non-slip shoes and a light layer.",
            },
            "ko": {
                "title": "만장굴 — 사우디 '움 지르산' 용암동굴과 잇는 이야기",
                "story": "사우디 하라트 카이바르의 용암동굴 움 지르산처럼 용암이 흘러 만들어진 천연 동굴입니다. 관람 후 제주시 원도심 유명 향토 식당에 들르기 전 숨은 돼지 육수 여부를 먼저 확인해 보세요.",
                "tip": "관람 약 50분 · 동굴 안 온도 11~21℃, 얇은 겉옷과 미끄럼 방지 신발을 권장합니다.",
            },
        },
        "recommended_vendors": (
            {
                "board_id": "woojin",
                "shop_name": "우진해장국 (제주시)",
                "area": "제주시 서사로",
                "localized": {
                    "ar_msa": {"tag": "مطعم شهير وسط المدينة", "pitch": "مطعم شعبي شهير — افحص قائمته مسبقاً لكشف مرق الخنزير الخفي وإيجاد البديل الأنسب."},
                    "ar_gulf": {"tag": "مطعم شهير بوسط جيجو", "pitch": "مطعم معروف بوسط المدينة — افحص القائمة أول عشان تتفادى مرق الخنزير الخفي."},
                    "ar_egypt": {"tag": "مطعم مشهور وسط جيجو", "pitch": "مطعم شعبي مشهور جداً — افحص المنيو الأول عشان تعرف إيه اللي فيه خنزير وإيه البديل."},
                    "ar_levant": {"tag": "مطعم شهير بوسط جيجو", "pitch": "مطعم شعبي معروف — افحص قائمته قبل ما تروح لتكشف مرقة الخنزير الخفية."},
                    "id": {"tag": "Ikon Pusat Kota", "pitch": "Kedai populer Jeju — periksa menunya dulu untuk menghindari kaldu babi tersembunyi."},
                    "ms": {"tag": "Kedai Terkenal", "pitch": "Restoran terkenal di bandar Jeju — semak menunya dahulu bagi mengelak stok babi."},
                    "en": {"tag": "Jeju City Classic", "pitch": "Famous local spot — inspect its menu first to flag hidden pork broth & check alternatives."},
                    "ko": {"tag": "제주시 원도심 명소", "pitch": "유명 향토 식당 — 고사리육개장·몸국의 숨은 돼지 육수를 미리 확인하고 대안을 살펴보세요."},
                },
            },
            {
                "board_id": "black_pork",
                "shop_name": "연동 흑돼지 구이집",
                "area": "제주시 연동",
                "localized": {
                    "ar_msa": {"tag": "عند مرافقة مجموعة", "pitch": "إن رافقت أصدقاءك إلى مطعم شواء، افحص الأطباق الجانبية كالبيض بالبخار قبل الطلب."},
                    "ar_gulf": {"tag": "مع مجموعة", "pitch": "لو رحت مع ربعك لمطعم شواء، افحص الأطباق الجانبية مثل البيض بالبخار أول."},
                    "ar_egypt": {"tag": "لو مع صحابك", "pitch": "لو رايح مع مجموعة لمطعم شواء، افحص الأطباق الجانبية زي البيض على البخار الأول."},
                    "ar_levant": {"tag": "مع مجموعة", "pitch": "إذا رحت مع مجموعة لمطعم شواء، افحص الأطباق الجانبية متل البيض بالبخار أولاً."},
                    "id": {"tag": "Makan Bersama Grup", "pitch": "Jika menemani rombongan ke restoran BBQ, cek menu pendamping seperti telur kukus dulu."},
                    "ms": {"tag": "Bersama Kumpulan", "pitch": "Jika mengiringi rakan ke kedai BBQ, semak hidangan sampingan seperti telur kukus dahulu."},
                    "en": {"tag": "Group Dining Check", "pitch": "Joining friends at a BBQ spot? Inspect side dishes like steamed egg & stew first."},
                    "ko": {"tag": "일행 동반 시 확인", "pitch": "흑돼지 구이집에 동행할 때 계란찜·된장찌개의 육수와 교차오염을 먼저 확인하세요."},
                },
            },
        ),
    },
)


def get_rafiq_extensions(target_lang: str = "ar_gulf") -> dict[str, Any]:
    """Return localized JCC shopping items and cultural story cards."""
    if target_lang not in LANG_PROFILES:
        target_lang = "ar_gulf"
    lang = LANG_PROFILES[target_lang]

    shopping = []
    for item in SHOPPING_JCC_ITEMS:
        loc = item["localized"][target_lang]
        shopping.append(
            {
                "id": item["id"],
                "name_ko": item["name_ko"],
                "jcc_verified": item["jcc_verified"],
                "halal_cert_status": item["halal_cert_status"],
                "title": loc["title"],
                "jcc_badge": loc["jcc_badge"],
                "cert_badge": loc["cert_badge"],
                "summary": loc["summary"],
                "check_items": loc["check_items"],
                "staff_card_ko": item["staff_card_ko"],
            }
        )

    explore = []
    for spot in CULTURE_SPOTS:
        loc = spot["localized"][target_lang]
        vendors = []
        for v in spot.get("recommended_vendors", ()):
            vloc = v["localized"][target_lang]
            vendors.append(
                {
                    "board_id": v["board_id"],
                    "shop_name": v["shop_name"],
                    "area": v["area"],
                    "tag": vloc["tag"],
                    "pitch": vloc["pitch"],
                }
            )
        explore.append(
            {
                "id": spot["id"],
                "name_ko": spot["name_ko"],
                "bridge_tag": spot["bridge_tag"],
                "title": loc["title"],
                "story": loc["story"],
                "tip": loc["tip"],
                "recommended_vendors": vendors,
            }
        )

    return {
        "target_lang": {
            "code": lang["code"],
            "name": lang["name"],
            "dir": lang["dir"],
            "lang_attr": lang["lang_attr"],
        },
        "halal_claim_blocked": True,
        "disclaimer": lang["disclaimer"],
        "shopping": shopping,
        "explore": explore,
    }
