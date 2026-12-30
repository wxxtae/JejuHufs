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
        "curated_vendor_ids": ("asalam", "dongmun_snack"),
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
        "curated_vendor_ids": ("sunok", "olle_galchi"),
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
        "curated_vendor_ids": ("wardah", "bagdad", "uribong"),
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
        curated = [
            _serialize_curated_vendor(vid, target_lang)
            for vid in spot.get("curated_vendor_ids", ())
            if vid in CURATED_EXPLORE_VENDORS
        ]
        explore.append(
            {
                "id": spot["id"],
                "name_ko": spot["name_ko"],
                "bridge_tag": spot["bridge_tag"],
                "title": loc["title"],
                "story": loc["story"],
                "tip": loc["tip"],
                "recommended_vendors": vendors,
                "curated_vendors": curated,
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


FOOD_GUIDE_IMAGES: dict[str, str] = {
    "bingtteok": "/assets/foods/bingtteok.webp",
    "bomal": "/assets/foods/bomal_kalguksu.webp",
    "jeonbok_mulhoe": "/assets/foods/jeonbok_mulhoe.webp",
    "galchi_jorim": "/assets/foods/galchi_jorim.webp",
    "gosari_yukgaejang": "/assets/foods/gosari_yukgaejang.webp",
    "asalam_kebab": "/assets/foods/asalam_kebab.webp",
    "wardah_hummus": "/assets/foods/wardah_hummus.webp",
    "bagdad_curry": "/assets/foods/bagdad_curry.webp",
    "uribong_bibimbap": "/assets/foods/uribong_bibimbap.webp",
}

# Curated Muslim-friendly (VisitJeju/KTO referenced) + pork-free Jeju seafood/snack vendors
CURATED_EXPLORE_VENDORS: dict[str, dict[str, Any]] = {
    "asalam": {
        "vendor_id": "asalam",
        "board_id": None,
        "shop_name": "아살람 레스토랑 (Asalam)",
        "area": "제주시 삼도동 (동문시장 인근)",
        "tier": "muslim_friendly",
        "prayer_room": True,
        "reference_url": "https://www.visitjeju.net",
        "localized": {
            "ko": {
                "tag": "무슬림 친화 · 기도실 보유",
                "reference_label": "출처: VisitJeju 무슬림 친화 식당 안내",
                "pitch": "동문시장 도보권의 예멘·중동 요리 전문점. 무슬림 친화 메뉴와 매장 내 소규모 기도 공간을 갖추고 있습니다.",
            },
            "en": {
                "tag": "Muslim-Friendly · Prayer Space",
                "reference_label": "Ref: VisitJeju Muslim Visitors Guide",
                "pitch": "Yemeni & Middle Eastern kitchen within walking distance of Dongmun Market, with an in-house prayer corner.",
            },
            "ar": {
                "tag": "مطعم صديق للمسلمين · مصلى متوفر",
                "reference_label": "المرجع: دليل VisitJeju للزوار المسلمين",
                "pitch": "مطعم عربي ويمني قريب من سوق دونغمون، يقدّم أطباقاً شرق أوسطية مع مساحة مخصصة للصلاة.",
            },
            "id": {
                "tag": "Ramah Muslim · Musala Tersedia",
                "reference_label": "Ref: Panduan VisitJeju untuk Wisatawan Muslim",
                "pitch": "Restoran masakan Yaman & Timur Tengah dekat Pasar Dongmun, dilengkapi ruang salat kecil.",
            },
            "ms": {
                "tag": "Mesra Muslim · Ruang Solat",
                "reference_label": "Rujukan: Panduan VisitJeju Pelawat Muslim",
                "pitch": "Restoran masakan Yaman & Timur Tengah berhampiran Pasar Dongmun dengan ruang solat.",
            },
        },
        "custom_dishes": (
            {
                "id": "asalam_kebab",
                "menu_name": "치킨 케밥 & 향신료 라이스",
                "price": "16,000원",
                "standard_ko": "중동식 닭고기 꼬치 구이와 샤프란 라이스",
                "traffic_light": "green",
                "image_url": "/assets/foods/asalam_kebab.webp",
                "food_intro": {
                    "ko": "향긋한 중동 향신료에 재워 숯불에 구운 닭고기 케밥과 샤프란 바스마티 라이스, 구운 토마토를 함께 내는 대표 메뉴입니다.",
                    "en": "Char-grilled spiced chicken kebab skewers served over fragrant saffron basmati rice with roasted tomatoes and warm flatbread.",
                    "ar": "أسياخ كباب دجاج مشوية على الفحم مع أرز بسمتي بالزعفران وطماطم مشوية وخبز دافئ.",
                    "id": "Sate kebab ayam berbumbu panggang arang disajikan dengan nasi basmati safron harum dan roti hangat.",
                    "ms": "Kebab ayam berempah panggang arang dihidang bersama nasi basmati safron dan roti rata panas.",
                },
                "localized_summary": {
                    "ko": "비짓제주 안내 무슬림 친화 메뉴 · 방문 시 당일 식재료 수급만 가볍게 확인하세요.",
                    "en": "Listed in VisitJeju's Muslim-friendly guide — confirm daily ingredient sourcing on arrival.",
                    "ar": "مدرج في دليل VisitJeju الصديق للمسلمين — يُنصح بتأكيد تفاصيل المكونات عند الزيارة.",
                    "id": "Tercantum di panduan ramah Muslim VisitJeju — cukup konfirmasi ketersediaan bahan harian di lokasi.",
                    "ms": "Tersenarai dalam panduan mesra Muslim VisitJeju — sahkan bekalan bahan harian di kedai.",
                },
            },
            {
                "id": "asalam_mandi",
                "menu_name": "예멘식 양고기 만디",
                "price": "19,000원",
                "standard_ko": "향신료로 푹 익힌 예멘 전통 양고기 밥",
                "traffic_light": "green",
                "image_url": None,
                "food_intro": {
                    "ko": "카다몸·계피·정향 향을 입힌 부드러운 양고기와 고슬고슬한 향신료 밥을 곁들이는 예멘 전통 별미입니다.",
                    "en": "Slow-cooked tender lamb infused with cardamom and warm Yemeni spices over aromatic long-grain rice.",
                    "ar": "مندي لحم ضأن يمني تقليدي مطهو ببطء مع الهيل والتوابل العطرية فوق أرز بسمتي مفلفل.",
                    "id": "Nasi mandi kambing khas Yaman yang dimasak perlahan dengan kapulaga dan rempah hangat.",
                    "ms": "Nasi mandi kambing tradisi Yaman dimasak perlahan dengan buah pelaga dan rempah harum.",
                },
                "localized_summary": {
                    "ko": "돼지고기 미사용 메뉴 · 매장 내 기도 공간 이용 가능 여부를 직원에게 문의할 수 있습니다.",
                    "en": "Pork-free traditional dish — staff can also guide you to the in-house prayer corner.",
                    "ar": "طبق تقليدي خالٍ من لحم الخنزير — يمكنك سؤال الموظف عن مكان الصلاة داخل المطعم.",
                    "id": "Hidangan bebas babi — staf juga dapat menunjukkan ruang salat di dalam restoran.",
                    "ms": "Hidangan bebas babi — staf juga boleh menunjukkan ruang solat di dalam restoran.",
                },
            },
            {
                "id": "asalam_hummus",
                "menu_name": "홈무스 & 화덕 난",
                "price": "9,000원",
                "standard_ko": "병아리콩 딥과 갓 구운 플랫브레드",
                "traffic_light": "green",
                "image_url": None,
                "food_intro": {
                    "ko": "곱게 간 병아리콩과 참깨 페이스트(타히니), 올리브유를 얹어 갓 구운 따뜻한 빵에 찍어 먹는 담백한 전채 요리입니다.",
                    "en": "Velvety chickpea and tahini dip drizzled with olive oil, served with freshly baked warm flatbread.",
                    "ar": "حمص ناعم بالطحينة وزيت الزيتون يُقدّم مع خبز طازج ساخن من الفرن.",
                    "id": "Cocolan kacang arab lembut dengan tahini dan minyak zaitun, disajikan bersama roti hangat.",
                    "ms": "Cicahan kacang kuda berkrim dengan tahini dan minyak zaitun bersama roti panas.",
                },
                "localized_summary": {
                    "ko": "100% 식물성 기반 전채 메뉴로 부담 없이 곁들이기 좋습니다.",
                    "en": "100% plant-based starter suitable for all dietary strictness levels.",
                    "ar": "مقبلات نباتية ١٠٠٪ مناسبة لجميع مستويات التفضيل الغذائي.",
                    "id": "Menu pembuka 100% nabati yang aman untuk semua tingkat filter.",
                    "ms": "Pembuka selera 100% berasaskan tumbuhan untuk semua tahap pilihan.",
                },
            },
        ),
    },
    "dongmun_snack": {
        "vendor_id": "dongmun_snack",
        "board_id": "dongmun_snack",
        "shop_name": "동문시장 떡간식",
        "area": "제주시 동문시장 내부",
        "tier": "pork_free_candidate",
        "prayer_room": False,
        "reference_url": "",
        "localized": {
            "ko": {
                "tag": "제주 시장 간식 · 1차 후보",
                "reference_label": "라피끄 1차 선별: 전통 떡·메밀 간식 중심",
                "pitch": "빙떡·오메기떡 등 제주 전통 시장 간식을 맛볼 수 있는 곳. 철판 기름과 발효 여부만 3초 카드로 확인하세요.",
            },
            "en": {
                "tag": "Market Snacks · 1st-Pass Pick",
                "reference_label": "Rafiq Curated: Traditional Jeju Buckwheat & Rice Cakes",
                "pitch": "Classic Dongmun Market snacks like bingtteok and omegi-tteok — verify griddle oil with a 3-second card.",
            },
            "ar": {
                "tag": "سناك السوق · خيار أولي",
                "reference_label": "اختيار رفيق الأولي: فطائر وحلويات جيجو التقليدية",
                "pitch": "أكشاك بينغ-توك وأوميغي التقليدية داخل السوق — تحقّق فقط من الزيت النباتي ببطاقة ٣ ثوانٍ.",
            },
            "id": {
                "tag": "Jajanan Pasar · Pilihan Awal",
                "reference_label": "Kurasi Rafiq: Kue Tradisional & Soba Jeju",
                "pitch": "Jajanan khas Pasar Dongmun seperti bingtteok & omegi-tteok — cek minyak wajan dengan kartu 3 detik.",
            },
            "ms": {
                "tag": "Snek Pasar · Pilihan Awal",
                "reference_label": "Pilihan Rafiq: Kuih Tradisi & Soba Jeju",
                "pitch": "Snek klasik Pasar Dongmun seperti bingtteok & omegi-tteok — semak minyak masak dengan kad 3 saat.",
            },
        },
    },
    "sunok": {
        "vendor_id": "sunok",
        "board_id": "sunok",
        "shop_name": "순옥이네명가 (도두동)",
        "area": "제주시 도두 해안",
        "tier": "pork_free_candidate",
        "prayer_room": False,
        "reference_url": "",
        "localized": {
            "ko": {
                "tag": "해녀 해산물 · 포크 프리 후보",
                "reference_label": "라피끄 1차 선별: 전 메뉴 해산물 중심",
                "pitch": "전복물회·성게미역국(구살국)·전복죽 등 전 메뉴가 제주 해산물 기반입니다. 양념 맛술만 3초 확인하면 안심 후보입니다.",
            },
            "en": {
                "tag": "Coastal Seafood · Pork-Free Pick",
                "reference_label": "Rafiq Curated: 100% Seafood-Focused Menu",
                "pitch": "Every dish centers on fresh Jeju abalone and sea urchin — just run a quick seasoning check with staff.",
            },
            "ar": {
                "tag": "مأكولات بحرية · خيار أولي",
                "reference_label": "اختيار رفيق الأولي: قائمة بحرية بالكامل",
                "pitch": "أطباق أذن البحر وقنفذ البحر الطازجة من سواحل جيجو — يكفي التحقق السريع من التتبيلة.",
            },
            "id": {
                "tag": "Seafood Pesisir · Pilihan Awal",
                "reference_label": "Kurasi Rafiq: Menu 100% Berbasis Seafood",
                "pitch": "Semua menu berbahan abalon dan bulu babi segar Jeju — cukup cek bumbu mirin dalam 3 detik.",
            },
            "ms": {
                "tag": "Makanan Laut · Pilihan Awal",
                "reference_label": "Pilihan Rafiq: Menu Berasaskan Makanan Laut",
                "pitch": "Hidangan abalon dan landak laut segar Jeju — sahkan perasa mirin dalam 3 saat sahaja.",
            },
        },
    },
    "olle_galchi": {
        "vendor_id": "olle_galchi",
        "board_id": "olle_galchi",
        "shop_name": "올레 갈치향토식당",
        "area": "서귀포 올레시장",
        "tier": "pork_free_candidate",
        "prayer_room": False,
        "reference_url": "",
        "localized": {
            "ko": {
                "tag": "제주 생선 요리 · 포크 프리 후보",
                "reference_label": "라피끄 1차 선별: 전 메뉴 생선 구이·조림",
                "pitch": "은갈치조림·옥돔구이·고등어구이·각재기국 등 제주 제철 생선 전문. 조림 양념 맛술과 불판만 확인하면 좋습니다.",
            },
            "en": {
                "tag": "Jeju Fish Kitchen · Pork-Free Pick",
                "reference_label": "Rafiq Curated: Grilled & Braised Jeju Fish",
                "pitch": "Specializes in Jeju hairtail, red tilefish, and grilled mackerel — confirm braising sauce and grill only.",
            },
            "ar": {
                "tag": "أسماك جيجو · خيار أولي",
                "reference_label": "اختيار رفيق الأولي: أسماك مشوية ومطهوة",
                "pitch": "مطعم متخصص في أسماك جيجو الطازجة مثل السيف الفضي والماكريل والأوكدوم — تحقّق فقط من الصلصة والشواية.",
            },
            "id": {
                "tag": "Ikan Khas Jeju · Pilihan Awal",
                "reference_label": "Kurasi Rafiq: Ikan Panggang & Semur Jeju",
                "pitch": "Spesialis ikan layur, okdom, dan makarel panggang Jeju — cukup cek saus dan panggangan.",
            },
            "ms": {
                "tag": "Ikan Tempatan Jeju · Pilihan Awal",
                "reference_label": "Pilihan Rafiq: Ikan Bakar & Rebus Jeju",
                "pitch": "Pakar ikan timah perak, okdom dan kembung bakar Jeju — sahkan sos dan pemanggang sahaja.",
            },
        },
    },
    "wardah": {
        "vendor_id": "wardah",
        "board_id": None,
        "shop_name": "와르다 레스토랑 (Wardah)",
        "area": "제주시 원도심",
        "tier": "muslim_friendly",
        "prayer_room": True,
        "reference_url": "https://www.visitjeju.net",
        "localized": {
            "ko": {
                "tag": "무슬림 친화 · 2층 기도실",
                "reference_label": "출처: VisitJeju 무슬림 친화 식당 안내",
                "pitch": "홈무스·팔라펠·예멘식 치킨 스튜 등 중동 가정식을 즐길 수 있으며 2층에 기도실이 마련되어 있습니다.",
            },
            "en": {
                "tag": "Muslim-Friendly · 2F Prayer Room",
                "reference_label": "Ref: VisitJeju Muslim Visitors Guide",
                "pitch": "Warm Yemeni & Arab home cooking — hummus, falafel, and spiced stews — with a dedicated 2nd-floor prayer room.",
            },
            "ar": {
                "tag": "صديق للمسلمين · مصلى بالطابق الثاني",
                "reference_label": "المرجع: دليل VisitJeju للزوار المسلمين",
                "pitch": "مأكولات يمنية وعربية أصيلة مثل الحمص والفلافل وعقدة الدجاج، مع مصلى في الطابق الثاني.",
            },
            "id": {
                "tag": "Ramah Muslim · Musala Lantai 2",
                "reference_label": "Ref: Panduan VisitJeju untuk Wisatawan Muslim",
                "pitch": "Masakan rumahan Yaman & Arab seperti hummus, falafel, dan kari ayam, lengkap dengan musala di lantai 2.",
            },
            "ms": {
                "tag": "Mesra Muslim · Surau Tingkat 2",
                "reference_label": "Rujukan: Panduan VisitJeju Pelawat Muslim",
                "pitch": "Masakan tradisi Yaman & Arab seperti hummus, falafel dan stew ayam dengan ruang solat di tingkat 2.",
            },
        },
        "custom_dishes": (
            {
                "id": "wardah_hummus",
                "menu_name": "홈무스 & 팔라펠 플래터",
                "price": "13,000원",
                "standard_ko": "병아리콩 딥과 바삭한 병아리콩 크로켓",
                "traffic_light": "green",
                "image_url": "/assets/foods/wardah_hummus.webp",
                "food_intro": {
                    "ko": "부드러운 홈무스에 올리브유·파프리카를 뿌리고 겉바속촉 팔라펠과 따뜻한 피타 브레드를 함께 즐기는 인기 플래터입니다.",
                    "en": "Creamy hummus drizzled with olive oil alongside crisp golden chickpea falafel and warm pita bread.",
                    "ar": "طبق حمص كريمي بزيت الزيتون مع كرات الفلافل الذهبية المقرمشة والخبز العربي الدافئ.",
                    "id": "Hummus lembut dengan minyak zaitun, falafel kacang arab renyah, dan roti pita hangat.",
                    "ms": "Hummus berkrim bersama falafel kacang kuda rangup dan roti pita panas.",
                },
                "localized_summary": {
                    "ko": "100% 식물성 메뉴 · 비짓제주 안내 무슬림 친화 매장입니다.",
                    "en": "100% plant-based platter at a VisitJeju-listed Muslim-friendly restaurant.",
                    "ar": "طبق نباتي ١٠٠٪ في مطعم مدرج ضمن دليل VisitJeju الصديق للمسلمين.",
                    "id": "Hidangan 100% nabati di restoran ramah Muslim rekomendasi VisitJeju.",
                    "ms": "Hidangan 100% berasaskan tumbuhan di restoran mesra Muslim panduan VisitJeju.",
                },
            },
            {
                "id": "wardah_agdah",
                "menu_name": "아그다 치킨 스튜",
                "price": "17,000원",
                "standard_ko": "예멘 전통 향신료 닭고기 야채 스튜",
                "traffic_light": "green",
                "image_url": None,
                "food_intro": {
                    "ko": "닭고기와 감자·토마토·피망을 예멘 향신료로 자작하게 졸여 빵이나 밥과 함께 먹는 깊은 풍미의 가정식입니다.",
                    "en": "Comforting Yemeni spiced chicken and vegetable stew simmered with tomato, potato, and aromatic herbs.",
                    "ar": "عقدة دجاج يمنية مطهوة مع البطاطس والطماطم والتوابل الدافئة، تُقدّم مع الخبز أو الأرز.",
                    "id": "Semur ayam dan sayuran khas Yaman dengan rempah hangat, nikmat disantap bersama roti atau nasi.",
                    "ms": "Stew ayam dan sayur berempah gaya Yaman yang enak dimakan bersama roti atau nasi.",
                },
                "localized_summary": {
                    "ko": "무슬림 친화 매장 대표 요리 · 방문 시 식재료 기준을 가볍게 재확인하세요.",
                    "en": "Signature Muslim-friendly comfort dish — verify current sourcing on site if needed.",
                    "ar": "طبق رئيسي في مطعم صديق للمسلمين — يمكنك التأكد من تفاصيل التحضير عند الطلب.",
                    "id": "Menu andalan ramah Muslim — tetap konfirmasi bahan harian saat berkunjung.",
                    "ms": "Hidangan utama mesra Muslim — sahkan sumber bahan harian semasa berkunjung.",
                },
            },
            {
                "id": "wardah_lamb_kebab",
                "menu_name": "양고기 케밥 플레이트",
                "price": "19,000원",
                "standard_ko": "그릴 양고기 케밥과 허브 샐러드",
                "traffic_light": "green",
                "image_url": None,
                "food_intro": {
                    "ko": "육즙 가득하게 구운 양고기 케밥에 신선한 채소 샐러드와 향신료 밥을 곁들여 든든하게 한 끼를 채울 수 있습니다.",
                    "en": "Juicy char-grilled lamb kebab served with crisp herb salad and seasoned rice.",
                    "ar": "كباب لحم ضأن مشوي طري يُقدّم مع سلطة طازجة وأرز متبّل.",
                    "id": "Kebab daging domba panggang berjus dengan salad segar dan nasi berbumbu.",
                    "ms": "Kebab daging kambing bakar berjus bersama salad segar dan nasi berempah.",
                },
                "localized_summary": {
                    "ko": "돼지고기 미사용 메뉴 · 2층 기도실 이용 가능합니다.",
                    "en": "Pork-free menu · 2nd-floor prayer room available for diners.",
                    "ar": "خالٍ من لحم الخنزير · يتوفر مصلى في الطابق الثاني للضيوف.",
                    "id": "Bebas babi · tersedia ruang salat di lantai 2 untuk tamu.",
                    "ms": "Bebas babi · ruang solat di tingkat 2 disediakan untuk pelanggan.",
                },
            },
        ),
    },
    "bagdad": {
        "vendor_id": "bagdad",
        "board_id": None,
        "shop_name": "바그다드 (Bagdad)",
        "area": "제주시청 · 연동 인근",
        "tier": "muslim_friendly",
        "prayer_room": False,
        "reference_url": "https://www.visitjeju.net",
        "localized": {
            "ko": {
                "tag": "무슬림 친화 · 인도·중동",
                "reference_label": "출처: VisitJeju 무슬림 친화 식당 안내",
                "pitch": "제주시에서 오랜 기간 무슬림 여행객에게 사랑받는 북인도·중동 요리 전문점. 버터 치킨·탄두리·비리야니가 인기입니다.",
            },
            "en": {
                "tag": "Muslim-Friendly · Indian & ME",
                "reference_label": "Ref: VisitJeju Muslim Visitors Guide",
                "pitch": "Long-standing Jeju City favorite for butter chicken, tandoori, biryani, and fresh garlic naan.",
            },
            "ar": {
                "tag": "صديق للمسلمين · هندي وشرق أوسطي",
                "reference_label": "المرجع: دليل VisitJeju للزوار المسلمين",
                "pitch": "مطعم شهير في مدينة جيجو يقدّم الكاري الهندي ودجاج التندوري والبرياني وخبز النان الطازج.",
            },
            "id": {
                "tag": "Ramah Muslim · India & Timur Tengah",
                "reference_label": "Ref: Panduan VisitJeju untuk Wisatawan Muslim",
                "pitch": "Restoran favorit di Kota Jeju dengan menu butter chicken, tandoori, biryani, dan naan hangat.",
            },
            "ms": {
                "tag": "Mesra Muslim · India & Timur Tengah",
                "reference_label": "Rujukan: Panduan VisitJeju Pelawat Muslim",
                "pitch": "Restoran popular di Bandar Jeju dengan butter chicken, tandoori, biryani dan naan segar.",
            },
        },
        "custom_dishes": (
            {
                "id": "bagdad_curry",
                "menu_name": "버터 치킨 커리 & 갈릭 난",
                "price": "16,500원",
                "standard_ko": "크리미 토마토 커리와 화덕 마늘 난",
                "traffic_light": "green",
                "image_url": "/assets/foods/bagdad_curry.webp",
                "food_intro": {
                    "ko": "토마토와 향신료를 부드럽게 끓여낸 진한 버터 치킨 커리에 화덕에서 갓 구운 고소한 갈릭 난을 찍어 먹는 대표 메뉴입니다.",
                    "en": "Rich, velvety spiced tomato butter-chicken curry paired with blistered, freshly baked garlic naan.",
                    "ar": "كاري دجاج بالزبدة والطماطم والتوابل الغنية يُقدّم مع خبز النان بالثوم الطازج من التنور.",
                    "id": "Kari ayam mentega tomat creamy berempah dengan roti naan bawang putih panggang tandoor.",
                    "ms": "Kari ayam mentega tomato berkrim berempah bersama roti naan bawang putih panas.",
                },
                "localized_summary": {
                    "ko": "비짓제주 안내 무슬림 친화 식당 대표 메뉴 · 방문 전 현장 확인을 권장합니다.",
                    "en": "VisitJeju-listed Muslim-friendly spot — confirm daily sourcing with staff when ordering.",
                    "ar": "من أشهر أطباق مطعم مدرج في دليل VisitJeju الصديق للمسلمين.",
                    "id": "Menu favorit di restoran ramah Muslim panduan VisitJeju.",
                    "ms": "Hidangan popular di restoran mesra Muslim panduan VisitJeju.",
                },
            },
            {
                "id": "bagdad_tandoori",
                "menu_name": "탄두리 치킨",
                "price": "18,000원",
                "standard_ko": "요거트·향신료 숙성 화덕 구이 닭고기",
                "traffic_light": "green",
                "image_url": None,
                "food_intro": {
                    "ko": "요거트와 마살라 향신료에 재운 닭고기를 탄두르 화덕에서 노릇하게 구워 기름기 없이 담백하고 스모키합니다.",
                    "en": "Chicken marinated in yogurt and warm masala spices, roasted in a clay tandoor for a smoky, juicy finish.",
                    "ar": "دجاج متبّل باللبن وتوابل المسالا ومشوي في فرن التندور بنكهة مدخّنة شهية.",
                    "id": "Ayam marinasi yogurt dan rempah masala yang dipanggang di oven tandoor hingga harum berasap.",
                    "ms": "Ayam diperap yogurt dan rempah masala, dibakar dalam ketuhar tandoor hingga harum.",
                },
                "localized_summary": {
                    "ko": "돼지고기·알코올 미사용 구이 메뉴로 일행과 나눠 먹기 좋습니다.",
                    "en": "Pork-free tandoor grill dish great for sharing with family or friends.",
                    "ar": "مشويات خالية من لحم الخنزير مثالية للمشاركة مع العائلة والأصدقاء.",
                    "id": "Menu panggang bebas babi yang cocok disantap bersama keluarga.",
                    "ms": "Hidangan panggang bebas babi sesuai dikongsi bersama keluarga.",
                },
            },
            {
                "id": "bagdad_biryani",
                "menu_name": "치킨 비리야니",
                "price": "15,500원",
                "standard_ko": "향신료 바스마티 볶음밥과 닭고기",
                "traffic_light": "green",
                "image_url": None,
                "food_intro": {
                    "ko": "길쭉한 바스마티 쌀에 사프란·카다몸·부드러운 닭고기를 켜켜이 쪄내 향긋하고 든든한 한 그릇 요리입니다.",
                    "en": "Fragrant long-grain basmati rice layered with spiced tender chicken and aromatic herbs.",
                    "ar": "برياني دجاج بأرز بسمتي طويل الحبة مطهو بالزعفران والهيل والتوابل العطرية.",
                    "id": "Nasi basmati biryani harum dimasak berlapis dengan ayam berbumbu rempah khas.",
                    "ms": "Nasi beriani basmati harum dimasak bersama ayam berempah lembut.",
                },
                "localized_summary": {
                    "ko": "비짓제주 안내 무슬림 친화 메뉴 · 매운맛 단계 조절 가능합니다.",
                    "en": "Muslim-friendly main dish — spice level can be adjusted on request.",
                    "ar": "طبق رئيسي صديق للمسلمين — يمكنك اختيار درجة الحرارة المناسبة.",
                    "id": "Menu utama ramah Muslim — tingkat kepedasan bisa disesuaikan.",
                    "ms": "Hidangan utama mesra Muslim — tahap kepedasan boleh dilaraskan.",
                },
            },
        ),
    },
    "uribong": {
        "vendor_id": "uribong",
        "board_id": None,
        "shop_name": "우리봉식당",
        "area": "제주시",
        "tier": "muslim_friendly",
        "prayer_room": False,
        "reference_url": "https://korean.visitkorea.or.kr",
        "localized": {
            "ko": {
                "tag": "무슬림 친화 · 한식",
                "reference_label": "출처: 한국관광공사(KTO) 무슬림 친화 식당 안내",
                "pitch": "한국관광공사 무슬림 친화 식당으로 소개된 한식당. 제주에서 한식을 비교적 안심하고 즐기고 싶을 때 추천합니다.",
            },
            "en": {
                "tag": "Muslim-Friendly · Korean",
                "reference_label": "Ref: Korea Tourism Organization (KTO) Muslim-Friendly List",
                "pitch": "Korean dining venue listed in KTO's Muslim-friendly guide — a welcoming stop to taste local Korean dishes.",
            },
            "ar": {
                "tag": "صديق للمسلمين · مأكولات كورية",
                "reference_label": "المرجع: قائمة هيئة السياحة الكورية (KTO)",
                "pitch": "مطعم كوري مدرج في دليل هيئة السياحة الكورية الصديق للمسلمين لتجربة الأطباق الكورية بأمان أكبر.",
            },
            "id": {
                "tag": "Ramah Muslim · Masakan Korea",
                "reference_label": "Ref: Daftar Ramah Muslim KTO (Korea Tourism Org)",
                "pitch": "Restoran Korea yang terdaftar di panduan ramah Muslim KTO untuk mencicipi hidangan lokal dengan lebih tenang.",
            },
            "ms": {
                "tag": "Mesra Muslim · Masakan Korea",
                "reference_label": "Rujukan: Senarai Mesra Muslim KTO",
                "pitch": "Restoran masakan Korea tersenarai dalam panduan mesra Muslim KTO untuk pengalaman makanan tempatan.",
            },
        },
        "custom_dishes": (
            {
                "id": "uribong_bibimbap",
                "menu_name": "제주 제철 나물 비빔밥",
                "price": "11,000원",
                "standard_ko": "제철 채소 나물과 고소한 참기름 비빔밥",
                "traffic_light": "yellow",
                "image_url": "/assets/foods/uribong_bibimbap.webp",
                "food_intro": {
                    "ko": "따뜻한 밥 위에 제주 제철 채소 나물과 달걀을 정갈하게 올리고 참기름을 더해 비벼 먹는 건강한 한식 한 그릇입니다.",
                    "en": "Warm rice topped with colorful seasonal Jeju vegetables, egg, and fragrant sesame oil—a wholesome Korean classic.",
                    "ar": "أرز دافئ تعلوه خضار جيجو الموسمية والبيض مع زيت السمسم العطري — طبق كوري صحي ومتوازن.",
                    "id": "Nasi hangat dengan aneka sayuran musiman Jeju, telur, dan minyak wijen harum khas Korea.",
                    "ms": "Nasi panas bersama sayur bermusim Jeju, telur dan minyak bijan harum klasik Korea.",
                },
                "localized_summary": {
                    "ko": "채소 중심 메뉴 · 고추장 양념의 주정·육류 다짐 첨가 여부만 3초 카드로 확인하세요.",
                    "en": "Vegetable-forward bowl — use the 3-second card to confirm no meat topping or alcohol in gochujang.",
                    "ar": "طبق غني بالخضار — تحقّق سريعاً ببطاقة ٣ ثوانٍ من خلوّ الصلصة من اللحم أو الكحول.",
                    "id": "Berbasis sayuran — cek cepat dengan kartu 3 detik agar saus bebas daging dan alkohol.",
                    "ms": "Berasaskan sayur — semak pantas dengan kad 3 saat untuk memastikan sos bebas daging dan alkohol.",
                },
            },
            {
                "id": "uribong_mackerel",
                "menu_name": "고등어구이 한식 반상",
                "price": "14,000원",
                "standard_ko": "바삭한 고등어구이와 제철 밑반찬",
                "traffic_light": "yellow",
                "image_url": None,
                "food_intro": {
                    "ko": "노릇하게 구운 고등어에 따뜻한 밥과 제철 나물 반찬을 곁들이는 정갈한 한국식 가정 반상입니다.",
                    "en": "Crisp pan-grilled mackerel served as a classic Korean meal set with steamed rice and seasonal vegetable sides.",
                    "ar": "سمك ماكريل مشوي مقرمش يُقدّم كوجبة كورية متكاملة مع الأرز والمقبلات النباتية الموسمية.",
                    "id": "Ikan makarel panggang renyah disajikan dalam set nasi Korea lengkap dengan lauk sayur musiman.",
                    "ms": "Ikan kembung bakar rangup dihidang dalam set nasi Korea bersama lauk sayur bermusim.",
                },
                "localized_summary": {
                    "ko": "생선·채소 중심 반상 · 불판 교차와 국물 육수만 가볍게 확인하세요.",
                    "en": "Fish & veggie set meal — simply verify separate grill and seafood-only soup stock.",
                    "ar": "وجبة سمك وخضار — تأكد فقط من نظافة الشواية وخلوّ المرق من اللحوم.",
                    "id": "Set ikan & sayur — cukup pastikan panggangan terpisah dan kuah tanpa kaldu daging.",
                    "ms": "Set ikan & sayur — sahkan pemanggang berasingan dan sup tanpa stok daging.",
                },
            },
        ),
    },
}


def _pick_localized(mapping: dict[str, Any], target_lang: str) -> Any:
    if target_lang in mapping:
        return mapping[target_lang]
    if target_lang.startswith("ar_") and "ar" in mapping:
        return mapping["ar"]
    return mapping.get("en") or mapping.get("ko")


def _serialize_curated_vendor(vendor_id: str, target_lang: str) -> dict[str, Any]:
    raw = CURATED_EXPLORE_VENDORS[vendor_id]
    loc = _pick_localized(raw["localized"], target_lang)
    return {
        "vendor_id": raw["vendor_id"],
        "board_id": raw["board_id"],
        "shop_name": raw["shop_name"],
        "area": raw["area"],
        "tier": raw["tier"],
        "prayer_room": bool(raw.get("prayer_room")),
        "reference_label": loc["reference_label"],
        "reference_url": raw.get("reference_url", ""),
        "tag": loc["tag"],
        "pitch": loc["pitch"],
    }

# Culinary introductions (taste, ingredients, Jeju heritage) — never uses uncertified 'حلال'
FOOD_CULINARY_INTROS: dict[str, dict[str, str]] = {
    "gosari_yukgaejang": {
        "ko": "제주 들판에서 채취한 고사리를 오래 푹 고아 걸쭉하게 끓여낸 제주 대표 향토 해장국입니다. 부드럽고 깊은 감칠맛이 특징이며, 전통 조리법상 돼지 사골 육수를 기본으로 씁니다.",
        "en": "A thick, velvety Jeju signature stew made by slow-simmering wild island bracken fern until tender. Deeply savory and comforting, traditionally simmered in a rich pork bone broth.",
        "ar": "حساء جيجو تقليدي كثيف وغني يُطهى ببطء من نبات السرخس البري حتى يذوب قوامه. نكهته دافئة وعميقة، لكنه يُحضّر تقليدياً بمرق عظام الخنزير.",
        "id": "Sup khas Jeju berkuah kental dari pakis liar yang dimasak lama hingga lembut dan gurih. Secara tradisional memakai kaldu tulang babi.",
        "ms": "Sup pekat tradisi Jeju daripada pucuk paku liar yang direneh lama hingga lembut dan berlemak. Secara tradisi menggunakan stok tulang babi.",
    },
    "momguk": {
        "ko": "제주 바다의 모자반(몸)을 넣어 구수하고 걸쭉하게 끓인 잔치 음식입니다. 바다 향과 부드러운 식감이 어우러지지만, 제주 전통 방식에서는 돼지고기 삶은 육수를 사용합니다.",
        "en": "A beloved Jeju banquet soup made with local gulfweed seaweed ('mom') for a silky, earthy broth. Traditionally cooked in the broth used to boil pork.",
        "ar": "حساء احتفالي شهير في جيجو يُحضّر بعشب البحر المحلي «موم» ليمنحه قواماً ناعماً ونكهة بحرية ترابية، ويُطهى تقليدياً بمرق لحم الخنزير.",
        "id": "Sup jamuan khas Jeju berbahan rumput laut lokal 'mom' dengan kuah lembut dan gurih. Tradisinya dimasak dengan kaldu rebusan babi.",
        "ms": "Sup kenduri tradisi Jeju daripada rumpai laut tempatan 'mom' yang lembut dan pekat. Lazimnya direneh dengan air rebusan babi.",
    },
    "nokdu_bindaetteok": {
        "ko": "곱게 간 녹두에 숙주와 채소를 넣어 노릇하고 바삭하게 부쳐낸 전입니다. 고소한 맛으로 해장국과 곁들여 먹기 좋으며, 조리 시 식용유만 쓰는지 확인하면 안심할 수 있습니다.",
        "en": "Crisp golden mung-bean pancake studded with bean sprouts and vegetables. Nutty and hearty—just confirm with the kitchen that it is pan-fried in vegetable oil only.",
        "ar": "فطيرة فاصوليا المونغ الذهبية المقرمشة مع الخضار والبراعم. طعمها غني ولذيذ — يكفي التأكد من قليها بالزيت النباتي فقط.",
        "id": "Panekuk kacang hijau renyah berisi tauge dan sayuran yang gurih. Cukup pastikan digoreng hanya dengan minyak nabati.",
        "ms": "Lempeng kacang hijau rangup dengan tauge dan sayur. Rasanya berlemak — pastikan digoreng dengan minyak sayuran sahaja.",
    },
    "jeonbok_mulhoe": {
        "ko": "제주 해녀가 채취한 싱싱한 활전복을 얇게 썰어 아삭한 오이·배와 함께 시원한 새콤달콤 육수에 말아 먹는 별미입니다. 바다의 청량함이 그대로 살아 있습니다.",
        "en": "Chilled raw Jeju abalone sliced thin over crisp cucumber and pear in an icy, tangy-sweet broth. Refreshing and bright with pure coastal flavor.",
        "ar": "أذن البحر الطازج من سواحل جيجو مقطّع شرائح رقيقة مع الخيار والكمثرى في مرق بارد منعش بحموضة لطيفة. طبق بحري خفيف ومنعش.",
        "id": "Abalon segar Jeju iris tipis disajikan dingin bersama timun dan pir dalam kuah asam-manis menyegarkan khas pesisir.",
        "ms": "Abalon segar Jeju dihiris nipis bersama timun dan pir dalam kuah sejuk masam-manis yang menyegarkan.",
    },
    "gusal": {
        "ko": "제철 성게알(제주어 '구살')과 부드러운 미역을 맑게 끓여낸 바다 보양국입니다. 은은하고 달큰한 성게 풍미가 일품이며 담백해 누구나 부담 없이 즐기기 좋습니다.",
        "en": "Clear Jeju seaweed soup enriched with sweet, creamy local sea urchin ('gusal'). Delicate, nourishing, and naturally briny—one of Jeju's finest coastal soups.",
        "ar": "حساء أعشاب البحر الصافي الغني بقنفذ البحر الطازج («غوسال» بلهجة جيجو). نكهته بحرية ناعمة وخفيفة ومغذية للغاية.",
        "id": "Sup rumput laut bening dengan bulu babi segar ('gusal' dalam dialek Jeju). Rasanya lembut, manis alami laut, dan hangat di perut.",
        "ms": "Sup rumpai laut jernih bersama landak laut segar ('gusal' dalam dialek Jeju). Rasanya halus, manis semula jadi dan menyelerakan.",
    },
    "jeonbok_ttukbaegi": {
        "ko": "활전복과 딱새우·조개 등 제주 해산물을 뚝배기에 담아 구수한 된장 베이스로 보글보글 끓여낸 해물탕입니다. 진한 바다 감칠맛을 뜨끈하게 즐길 수 있습니다.",
        "en": "Sizzling earthenware pot brimming with Jeju abalone, clams, and seafood in a savory fermented soybean broth. Rich, aromatic, and deeply warming.",
        "ar": "طاجن فخاري ساخن يجمع أذن البحر والمحار والمأكولات البحرية من جيجو في مرق فول الصويا الغني. طبق دافئ بنكهة بحرية عميقة.",
        "id": "Sup panci tanah liat panas berisi abalon, kerang, dan seafood Jeju dalam kuah tauco gurih yang kaya rasa laut.",
        "ms": "Sup periuk tanah panas berisi abalon, kerang dan makanan laut Jeju dalam kuah kacang soya pekat yang harum.",
    },
    "jeonbok_juk": {
        "ko": "신선한 전복과 전복 내장(게우)을 쌀과 함께 정성껏 볶아 끓여낸 녹빛 영양죽입니다. 고소하고 부드러워 여행 중 속을 편안하게 채우기 좋습니다.",
        "en": "Velvety rice porridge slow-cooked with fresh Jeju abalone and savory abalone roe for a gentle sea-green tint. Mild, creamy, and soothing for any traveler.",
        "ar": "عصيدة أرز ناعمة مطهوة ببطء مع أذن البحر الطازج. قوامها كريمي لطيف وطعمها غني ومريح للمعدة أثناء السفر.",
        "id": "Bubur beras lembut dimasak dengan abalon segar Jeju yang gurih dan creamy—hangat dan nyaman di perut selama perjalanan.",
        "ms": "Bubur nasi halus dimasak perlahan bersama abalon segar Jeju. Rasanya lembut, berkrim dan sesuai sepanjang perjalanan.",
    },
    "gogi_guksu": {
        "ko": "진하게 우린 돼지 사골 육수에 중면을 말고 수육을 얹어 먹는 제주 대표 국수입니다. 제주 향토 면 요리지만 돼지고기와 돼지 육수가 핵심 재료입니다.",
        "en": "Jeju's iconic noodle soup featuring springy wheat noodles in rich pork-bone broth topped with sliced boiled pork.",
        "ar": "أشهر طبق نودلز في جيجو بمرق عظام الخنزير الكثيف وشرائح لحم الخنزير المسلوقة — لذلك يُنصح بتجنّبه واختيار البدائل البحرية.",
        "id": "Mi kuah ikon Jeju dengan kaldu tulang babi kental dan irisan daging babi rebus — sebaiknya dihindari dan pilih varian laut.",
        "ms": "Mi kuah ikonik Jeju dengan stok tulang babi pekat dan hirisan daging babi — elakkan dan pilih pilihan makanan laut.",
    },
    "bibim_guksu": {
        "ko": "쫄깃한 면발에 매콤달콤한 고추장 양념과 아삭한 채소를 비벼 먹는 국수입니다. 고기 고명 여부와 양념장 맛술만 확인하면 상큼하게 즐길 수 있습니다.",
        "en": "Chewy chilled noodles tossed in a spicy-sweet red chili dressing with crisp vegetables. Ask to confirm no pork topping or cooking alcohol in the sauce.",
        "ar": "نودلز باردة مطاطية تُقلّب مع صلصة الفلفل الحلو والحار والخضار المقرمشة. تحقّق فقط من خلوّها من إضافات اللحم أو كحول الطبخ.",
        "id": "Mi dingin kenyal dengan saus cabai pedas-manis dan sayuran renyah. Pastikan tanpa topping daging dan tanpa mirin di sausnya.",
        "ms": "Mi sejuk kenyal digaul sos cili pedas-manis dan sayur segar. Sahkan tiada hiasan daging atau mirin dalam sos.",
    },
    "myeolchi_guksu": {
        "ko": "제주 바다 멸치로 맑고 시원하게 우려낸 국물에 면을 말아 먹는 담백한 국수입니다. 가볍고 구수하지만 국수집에 따라 돼지 육수를 섞는지 확인이 필요합니다.",
        "en": "Light, savory wheat noodles in a clear Jeju anchovy broth. Clean and comforting—just confirm the kitchen does not blend in pork stock.",
        "ar": "نودلز خفيفة في مرق سمك الأنشوجة الصافي. طعمها نقي ومريح، مع أهمية التأكد من عدم خلط مرق الخنزير في المطبخ.",
        "id": "Mi kuah bening gurih berbahan ikan teri Jeju. Ringan dan hangat, cukup pastikan dapur tidak mencampur kaldu babi.",
        "ms": "Mi kuah jernih berperisa ikan bilis Jeju. Ringan dan menyelerakan — pastikan dapur tidak mencampur stok babi.",
    },
    "dombe_gogi": {
        "ko": "갓 삶은 제주 흑돼지 수육을 나무 도마(제주어 '돔베') 위에 올려 썰어 먹는 전통 음식입니다. 돼지고기 요리이므로 대안으로 보말칼국수·멸치국수를 추천합니다.",
        "en": "Steamed Jeju pork slices served warm on a wooden cutting board ('dombe' in Jeju dialect). Skip this pork dish and explore the noodle shop's seafood options.",
        "ar": "شرائح لحم خنزير مسلوق تُقدّم على لوح خشبي («دومبي» بلهجة جيجو). يُنصح بتجنّب هذا الطبق واختيار نودلز حلزون البحر بومال.",
        "id": "Irisan daging babi rebus yang disajikan di atas talenan kayu ('dombe'). Hindari menu ini dan pilih mi siput laut bomal.",
        "ms": "Hirisan daging babi rebus di atas papan pemotong kayu ('dombe'). Elakkan hidangan ini dan cuba mi siput laut bomal.",
    },
    "bomal": {
        "ko": "제주 바위 해안에서 잡히는 고둥 '보말'과 내장을 넣고 푹 끓인 진한 녹빛 칼국수입니다. 고소하고 깊은 바다 풍미가 일품인 제주만의 해산물 별미입니다.",
        "en": "Hand-cut wheat noodles in a lush, emerald-tinted broth made from Jeju sea snails ('bomal'). Rich, nutty coastal umami you can only taste on the island.",
        "ar": "نودلز عريضة مقطّعة يدوياً في مرق أخضر غني بحلزون البحر «بومال» من سواحل جيجو. نكهة بحرية عميقة وفريدة لا تُفوّت.",
        "id": "Mi potong tangan dalam kuah hijau gurih dari siput laut khas Jeju ('bomal'). Rasa lautnya kaya, lembut, dan unik khas pulau Jeju.",
        "ms": "Mi hiris tangan dalam kuah kehijauan pekat daripada siput laut Jeju ('bomal'). Rasa lautnya unik dan sangat digemari.",
    },
    "galchi_jorim": {
        "ko": "은빛 제주 갈치와 달큰한 무를 매콤짭조름한 양념에 자작하게 졸여낸 대표 밥도둑입니다. 부드러운 갈치살과 양념 밴 무가 어우러져 감칠맛이 뛰어납니다.",
        "en": "Tender Jeju silver hairtail fish braised with sweet white radish in a glossy, spicy-savory red sauce. Flaky, rich, and unforgettable with steamed rice.",
        "ar": "سمك السيف الفضي الطري من جيجو مطهو ببطء مع الفجل الأبيض في صلصة حمراء غنية ومتبّلة. لحمه ناعم ويتكامل بروعة مع الأرز الأبيض.",
        "id": "Ikan layur perak Jeju yang lembut dimasak bersama lobak manis dalam saus merah pedas-gurih yang meresap sempurna.",
        "ms": "Ikan timah perak Jeju yang lembut direneh bersama lobak putih dalam sos merah pedas-manis yang sangat menyelerakan.",
    },
    "gaekjuri": {
        "ko": "제주에서 쥐치를 뜻하는 '객주리'를 매콤한 양념에 졸여낸 현지 별미입니다. 쫄깃하고 담백한 흰살 생선의 식감이 살아 있어 도민들이 즐겨 찾습니다.",
        "en": "Jeju filefish ('gaekjuri') braised in a savory chili glaze. Firm, meaty white fish with a clean sweetness loved by island locals.",
        "ar": "سمك أبيض محلي يُعرف في جيجو بـ«غيكجوري» مطهو في صلصة متبّلة غنية. قوامه متماسك وطعمه بحري نقي يحبّه أهل الجزيرة.",
        "id": "Ikan filefish khas Jeju ('gaekjuri') dimasak bumbu merah gurih. Daging putihnya padat, manis, dan favorit warga lokal.",
        "ms": "Ikan barat-barat Jeju ('gaekjuri') direneh sos pedas. Isi ikan putihnya pejal, bersih dan digemari penduduk tempatan.",
    },
    "gakjaegi": {
        "ko": "제주어 '각재기(전갱이)'와 배추를 넣어 시원하고 담백하게 끓여낸 제주 어민들의 소박한 맑은 생선국입니다. 비린내 없이 깔끔한 국물이 특징입니다.",
        "en": "Clear, comforting Jeju horse-mackerel ('gakjaegi') soup simmered with napa cabbage. Light, clean, and prized by Jeju locals for its crisp broth.",
        "ar": "حساء سمك الإسقمري الخيالي الصافي («غاكجيغي») مع ملفوف النابا. مرقه خفيف ونقي بدون أي زفارة، من أطباق جيجو اليومية الهادئة.",
        "id": "Sup bening ikan kembung Jeju ('gakjaegi') dengan sawi putih. Kuahnya ringan, segar, dan tidak amis.",
        "ms": "Sup jernih ikan cencaru Jeju ('gakjaegi') bersama kubis Cina. Kuahnya ringan, bersih dan menyegarkan.",
    },
    "godeungeo_gui": {
        "ko": "기름진 제주 고등어를 겉은 바삭하고 속은 촉촉하게 구워낸 생선구이입니다. 담백한 소금 간만으로 생선 본연의 고소함을 즐길 수 있습니다.",
        "en": "Plump Jeju mackerel grilled until the skin crackles and the flesh stays juicy. Lightly salted to let the rich natural fish flavor shine.",
        "ar": "سمك الماكريل الطازج من جيجو مشوي بجلد مقرمش ولحم طري وعصاري، متبّل بالملح الخفيف لإبراز نكهته الطبيعية الغنية.",
        "id": "Ikan makarel Jeju panggang dengan kulit renyah dan daging lembut berjus, dibumbui garam ringan agar rasa alaminya menonjol.",
        "ms": "Ikan kembung Jeju bakar berkulit rangup dan isi berjus, diperisakan garam ringan untuk rasa asli laut.",
    },
    "okdom_gui": {
        "ko": "예로부터 임금님 진상품이었던 제주 옥돔을 반건조해 참기름에 노릇하게 구운 고급 향토 요리입니다. 바삭한 껍질과 쫀득하고 고소한 흰살이 일품입니다.",
        "en": "Semi-dried Jeju red tilefish—once a royal tribute—pan-grilled until crisp and fragrant. Delicate, flaky, and prized across Korea.",
        "ar": "سمك أوكدوم الأحمر الفاخر من جيجو، مجفّف جزئياً ومشوي حتى يصبح مقرمشاً وعطراً. كان يُهدى للملوك قديماً ويُعدّ من أفخر أسماك الجزيرة.",
        "id": "Ikan okdom merah khas Jeju setengah kering yang dipanggang harum hingga renyah—hidangan istimewa yang dulu dipersembahkan untuk raja.",
        "ms": "Ikan okdom merah Jeju separuh kering yang dibakar rangup dan harum — hidangan istimewa warisan diraja pulau ini.",
    },
    "suae": {
        "ko": "돼지 창자에 선지와 메밀가루 등을 채워 찐 제주 전통 순대('수애')입니다. 돼지 원재료가 들어가므로 시장에서는 빙떡·오메기떡을 추천합니다.",
        "en": "Traditional Jeju blood-and-buckwheat sausage ('suae') stuffed in pork casing. Avoid this item and try market favorites like bingtteok or omegi-tteok.",
        "ar": "نقانق تقليدية في جيجو («سويه») مصنوعة من أمعاء الخنزير والدم والحنطة السوداء. يُنصح بتجنّبها وتجربة فطائر بينغ-توك أو حلوى أوميغي.",
        "id": "Sosis tradisional Jeju ('suae') berbahan usus dan darah babi. Hindari menu ini dan coba bingtteok atau omegi-tteok.",
        "ms": "Sosej tradisi Jeju ('suae') berasaskan usus dan darah babi. Elakkan menu ini dan cuba bingtteok atau omegi-tteok.",
    },
    "bingtteok": {
        "ko": "얇게 부친 메밀전병 안에 짭조름하게 무친 무채를 돌돌 말아낸 동문시장 대표 주전부리입니다. 담백하고 쫄깃한 메밀 향과 아삭한 무채가 조화롭습니다.",
        "en": "Thin Jeju buckwheat crepe rolled around crunchy seasoned white radish strips. Mild, nutty, and iconic at Dongmun Market—just verify vegetable oil is used on the griddle.",
        "ar": "فطيرة حنطة سوداء رقيقة من سوق دونغمون ملفوفة حول شرائح الفجل الأبيض المتبّل. خفيفة ومقرمشة ولذيذة — تحقّق فقط من استخدام الزيت النباتي على الصاج.",
        "id": "Krep soba tipis khas Pasar Dongmun berisi irisan lobak putih gurih renyah. Ringan dan harum soba, cukup cek minyak oles wajannya.",
        "ms": "Lempeng soba nipis Pasar Dongmun berinti lobak putih rangup. Rasanya ringan dan unik — sahkan minyak masaknya minyak sayuran.",
    },
    "omegi_tteok": {
        "ko": "차조와 쑥을 빚어 달콤한 팥소를 넣고 겉에 통팥·콩고물을 묻힌 제주 대표 전통 떡입니다. 쫀득한 식감과 은은한 쑥 향이 선물용으로도 인기가 높습니다.",
        "en": "Chewy Jeju millet-and-mugwort rice cake filled with sweet red bean paste and coated in whole red beans or roasted soy powder. A beloved market treat.",
        "ar": "حلوى أرز تقليدية مطاطية من الدخن والشيح محشوة بمعجون الفاصوليا الحمراء الحلوة ومغطاة بحبوب الفاصوليا أو مسحوق الصويا المحمّص.",
        "id": "Kue beras kenyal khas Jeju dari milet dan mugwort berisi pasta kacang merah manis, dibalut kacang merah utuh atau bubuk kedelai panggang.",
        "ms": "Kuih pulut kenyal Jeju daripada sekoi dan mugwort berinti pes kacang merah manis, disalut kacang merah atau serbuk soya panggang.",
    },
    "sangaetteok": {
        "ko": "밀가루 반죽을 발효해 폭신하게 쪄낸 제주 전통 술빵 스타일의 떡입니다. 부드럽고 은은한 단맛이 나지만 발효에 막걸리를 쓰는지 확인이 필요합니다.",
        "en": "Fluffy steamed Jeju wheat cake with a gentle sweetness. Traditionally leavened with rice wine (makgeolli), so check with the stall before eating.",
        "ar": "كعكة قمح مطهوة على البخار بقوام إسفنجي وحلاوة خفيفة. قد تُخمّر تقليدياً بنبيذ الأرز (ماكغولي)، لذا يُنصح بسؤال البائع أولاً.",
        "id": "Kue gandum kukus empuk khas Jeju dengan rasa manis lembut. Biasanya difermentasi dengan makgeolli, jadi tanyakan dulu ke penjual.",
        "ms": "Kuih gandum kukus gebu tradisi Jeju yang manis lembut. Lazimnya diperam dengan makgeolli, jadi semak dahulu dengan peniaga.",
    },
    "swindari": {
        "ko": "남은 보리밥이나 쌀밥을 누룩으로 발효해 시원하게 마시는 제주 전통 발효 음료입니다. 새콤달콤한 요거트 같은 맛이 나지만 발효 알코올 생성 여부를 확인하세요.",
        "en": "Traditional Jeju chilled fermented barley-and-rice drink with a tangy, yogurt-like note. Because it uses nuruk fermentation, check trace alcohol for strict filters.",
        "ar": "مشروب جيجو تقليدي بارد ومخمّر من الشعير والأرز بنكهة قريبة من اللبن الرائب. لاحتوائه على تخمير، يُنصح بالتحقق من أثر الكحول.",
        "id": "Minuman fermentasi dingin tradisional Jeju dari beras dan jelai bercita rasa asam segar seperti yogurt. Cek proses fermentasinya untuk filter ketat.",
        "ms": "Minuman peraman sejuk tradisi Jeju daripada barli dan nasi bercita rasa masam manis seperti yogurt. Semak kandungan fermentasinya.",
    },
    "black_pork_belly": {
        "ko": "제주 흑돼지의 두툼한 오겹살을 숯불에 구워 먹는 대표 메뉴입니다. 일행이 주문하더라도 무슬림 여행객은 피하고, 안전한 곁들임 메뉴를 별도로 확인하세요.",
        "en": "Thick-cut Jeju black pork belly grilled over charcoal. If dining with a group here, avoid this dish and check safe side dishes prepared in separate cookware.",
        "ar": "شرائح لحم خنزير جيجو الأسود المشوي على الفحم. عند مرافقة مجموعة إلى هذا المطعم، تجنّب هذا الطبق وتحقق من الأطباق الجانبية الآمنة.",
        "id": "Daging perut babi hitam Jeju panggang arang. Jika menemani rombongan, hindari menu ini dan periksa lauk pendamping yang aman.",
        "ms": "Perut babi hitam Jeju panggang arang. Jika bersama rakan, elakkan hidangan ini dan semak lauk sampingan yang selamat.",
    },
    "meljeot": {
        "ko": "제주 멸치로 담근 진한 젓갈을 뚝배기에 끓여 찍어 먹는 향토 소스입니다. 짭조름한 감칠맛이 강하며, 구이집에서는 소주·맛술을 섞어 끓이는지 확인하세요.",
        "en": "Warm, pungent Jeju fermented anchovy dipping sauce simmered in a tiny pot. Deeply umami—at BBQ spots, check whether soju or mirin is poured in.",
        "ar": "صلصة أنشوجة مخمّرة دافئة ومالحة تشتهر بها جيجو. في مطاعم الشواء يُضاف إليها أحياناً السوجو أو الميرين، لذا تحقّق قبل التذوق.",
        "id": "Saus cocol ikan teri fermentasi hangat khas Jeju yang gurih kuat. Di restoran BBQ sering ditambah soju/mirin, jadi cek dulu.",
        "ms": "Sos cicah ikan bilis peram panas khas Jeju. Di kedai BBQ kadangkala ditambah soju atau mirin, jadi sahkan dahulu.",
    },
    "kimchi_jjigae_pork": {
        "ko": "잘 익은 김치에 돼지고기를 듬뿍 넣어 얼큰하게 끓인 찌개입니다. 구이집 김치찌개는 대부분 돼지고기가 들어가므로 주문 전 주의가 필요합니다.",
        "en": "Spicy kimchi stew simmered with pork cuts—a staple at Korean BBQ restaurants and therefore unsuitable for pork-free diets.",
        "ar": "يخنة الكيمتشي الحارة المطهوة مع قطع لحم الخنزير — شائعة في مطاعم الشواء ويُنصح بتجنّبها.",
        "id": "Sup kimchi pedas yang dimasak dengan potongan daging babi — umum di restoran BBQ dan sebaiknya dihindari.",
        "ms": "Sup kimchi pedas dimasak bersama daging babi — lazim di kedai BBQ dan perlu dielakkan.",
    },
    "doenjang_jjigae": {
        "ko": "구수한 한국 전통 된장에 두부와 애호박·버섯을 넣어 보글보글 끓인 찌개입니다. 고기집에서는 차돌·돼지 육수를 넣지 않고 해물·채소로 끓였는지 확인하면 좋은 대안입니다.",
        "en": "Hearty fermented soybean-paste stew with tofu, zucchini, and mushrooms. A comforting side option at BBQ spots once you confirm no meat stock is added.",
        "ar": "يخنة معجون فول الصويا الكوري مع التوفو والكوسا والفطر. خيار دافئ ومناسب في مطاعم الشواء بعد التأكد من خلوّ المرق من اللحوم.",
        "id": "Sup pasta kedelai fermentasi hangat dengan tahu, zukini, dan jamur. Pilihan aman di restoran BBQ setelah memastikan tanpa kaldu daging.",
        "ms": "Sup pes kacang soya pekat dengan tauhu, zukini dan cendawan. Pilihan baik di kedai BBQ selepas mengesahkan tiada stok daging.",
    },
    "gyeran_jjim": {
        "ko": "달걀을 뚝배기에 담아 몽글몽글 폭신하게 부풀려 쪄낸 한국식 계란찜입니다. 부드럽고 담백해 흑돼지 구이집 동행 시 가장 부담 없이 고를 수 있는 대표 안심 후보입니다.",
        "en": "Fluffy, cloud-like Korean steamed egg soufflé served piping hot in an earthenware pot. Mild, savory, and the easiest safe side dish when accompanying friends to a BBQ.",
        "ar": "سوفليه البيض الكوري الهش المطهو على البخار في قدر فخاري ساخن. خفيف وطري وأفضل خيار جانبي مريح عند مرافقة الأصدقاء إلى مطعم شواء.",
        "id": "Telur kukus lembut mengembang dalam panci tanah liat panas. Gurih ringan dan pilihan lauk pendamping paling nyaman saat menemani grup di restoran BBQ.",
        "ms": "Telur kukus gebu panas dalam periuk tanah liat. Lembut, sedap dan lauk sampingan paling mudah apabila menemani rakan ke kedai BBQ.",
    },
}


def _resolve_food_intro_key(item: dict[str, Any]) -> str:
    menu_name = str(item.get("menu_name") or "")
    entry_id = str(item.get("id") or "")
    if "돔베고기" in menu_name:
        return "dombe_gogi"
    if "흑돼지" in menu_name or "오겹살" in menu_name:
        return "black_pork_belly"
    if "김치찌개" in menu_name:
        return "kimchi_jjigae_pork"
    return entry_id


def _lookup_food_intro(item: dict[str, Any], target_lang: str) -> str:
    key = _resolve_food_intro_key(item)
    entry = FOOD_CULINARY_INTROS.get(key)
    if not entry:
        return str(item.get("localized_summary") or "")
    if target_lang in entry:
        return entry[target_lang]
    if target_lang.startswith("ar_") and "ar" in entry:
        return entry["ar"]
    return entry.get("en") or entry.get("ko") or ""


def get_vendor_menu_guide(
    board_id: str,
    target_lang: str = "ar_gulf",
    strictness: str = "standard",
) -> dict[str, Any] | None:
    """Return a dedicated Explore restaurant showcase payload with rich food intros & images."""
    from .dialogue_engine import QUESTION_AMMIYA_MAP, SAMPLE_MENU_BOARDS, scan_menu_board

    if target_lang not in LANG_PROFILES:
        target_lang = "ar_gulf"
    lang = LANG_PROFILES[target_lang]

    spot_info: dict[str, Any] | None = None
    for sp in CULTURE_SPOTS:
        curated_ids = sp.get("curated_vendor_ids", ())
        rec_ids = tuple(v["board_id"] for v in sp.get("recommended_vendors", ()))
        if board_id in curated_ids or board_id in rec_ids:
            sloc = sp["localized"][target_lang]
            spot_info = {
                "id": sp["id"],
                "title": sloc["title"],
                "tip": sloc["tip"],
            }
            break

    curated = CURATED_EXPLORE_VENDORS.get(board_id)
    if curated and curated.get("custom_dishes"):
        vendor_info = _serialize_curated_vendor(board_id, target_lang)
        q_pork = QUESTION_AMMIYA_MAP["pork_broth"].get(target_lang, QUESTION_AMMIYA_MAP["pork_broth"]["en"])
        q_mirin = QUESTION_AMMIYA_MAP["mirin"].get(target_lang, QUESTION_AMMIYA_MAP["mirin"]["en"])
        dishes: list[dict[str, Any]] = []
        hero_image_url: str | None = None
        for idx, d in enumerate(curated["custom_dishes"], start=1):
            img_url = d.get("image_url")
            if img_url and hero_image_url is None:
                hero_image_url = img_url
            questions = [
                {
                    "id": "pork_broth",
                    "risk_type": "pork",
                    "tourist_text": q_pork,
                    "merchant_korean": "이 음식에 돼지고기나 돼지 육수가 들어가지 않나요?",
                    "merchant_jeju": "사장님, 이 음식에 돗고기나 돗 육수 안 들엄수과?",
                },
                {
                    "id": "mirin",
                    "risk_type": "alcohol",
                    "tourist_text": q_mirin,
                    "merchant_korean": "양념이나 조리할 때 맛술(미림)·술이 들어가나요?",
                    "merchant_jeju": "사장님, 양념에 맛술이나 술 쪼끔이라도 놩수과?",
                },
            ]
            dishes.append(
                {
                    "index": idx,
                    "id": d["id"],
                    "menu_name": d["menu_name"],
                    "price": d["price"],
                    "jeju_term": d["menu_name"],
                    "standard_ko": d["standard_ko"],
                    "traffic_light": d["traffic_light"],
                    "food_intro": _pick_localized(d["food_intro"], target_lang),
                    "localized_summary": _pick_localized(d["localized_summary"], target_lang),
                    "image_url": img_url,
                    "questions": questions,
                }
            )
        return {
            "board_id": board_id,
            "target_lang": {
                "code": lang["code"],
                "name": lang["name"],
                "dir": lang["dir"],
                "lang_attr": lang["lang_attr"],
            },
            "halal_claim_blocked": True,
            "disclaimer": lang["disclaimer"],
            "spot": spot_info,
            "vendor": vendor_info,
            "hero_image_url": hero_image_url,
            "dishes": dishes,
        }

    board = next((b for b in SAMPLE_MENU_BOARDS if b["id"] == board_id), None)
    if board is None:
        return None

    if curated:
        vendor_info = _serialize_curated_vendor(board_id, target_lang)
    else:
        vendor_info = {
            "vendor_id": board["id"],
            "board_id": board["id"],
            "shop_name": board["shop_name"],
            "area": board.get("area", ""),
            "tier": "pork_free_candidate",
            "prayer_room": False,
            "reference_label": "",
            "reference_url": "",
            "tag": "",
            "pitch": "",
        }

    scan = scan_menu_board(board["raw_menu"], target_lang=target_lang, strictness=strictness)
    dishes = []
    hero_image_url = None
    for item in scan["items"]:
        entry_id = str(item.get("id") or "")
        img_url = FOOD_GUIDE_IMAGES.get(entry_id)
        if img_url and hero_image_url is None:
            hero_image_url = img_url
        dishes.append(
            {
                **item,
                "food_intro": _lookup_food_intro(item, target_lang),
                "image_url": img_url,
            }
        )

    return {
        "board_id": board["id"],
        "target_lang": scan["target_lang"],
        "halal_claim_blocked": True,
        "disclaimer": scan["disclaimer"],
        "spot": spot_info,
        "vendor": vendor_info,
        "hero_image_url": hero_image_url,
        "dishes": dishes,
    }
