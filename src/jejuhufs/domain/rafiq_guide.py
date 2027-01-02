"""Rafiq (رفيق) Jeju companion extensions: JCC vs Halal shopping & cultural stories.

Implements the two companion moments alongside the core 'Eat' (menu scanner &
Jeju dialect interpreter) flow:
1. Shop (사기 · JCC): distinguishes Jeju Cosmetic Certification (JCC) from
   official religious certification and provides a 3-second Korean staff card.
2. Explore (둘러보기): connects Jeju heritage (Manjanggul, Haenyeo, Dongmun
   Market) to familiar Gulf/Middle Eastern cultural touchpoints in 7 languages.
"""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import quote_plus

from .dialogue_engine import default_reply_options_for_intent
from .halal_kb import LANG_PROFILES
from .reference_vendors import (
    EXISTING_VENDOR_COORDS,
    EXTRA_CULTURE_SPOTS,
    EXTRA_REFERENCE_VENDORS,
    SPOT_GEO_METADATA,
    haversine_km,
)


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
        "market_details": {
            "ko": {
                "address": "제주특별자치도 제주시 관덕로14길 20 (동문수산시장: 관덕로 64-1)",
                "hours": "일반시장 07:00~21:00(연중무휴) · 수산시장 07:00~20:00 · 야시장(8번 게이트) 11~4월 18:00~24:00 / 5~10월 19:00~24:00",
                "parking_transit": "동문재래(124면)·동문공설(294면) 공영주차장 30분 무료(09:00~22:00) · 제주공항 차 10분 / 버스 315·316·325·332번",
                "zones": "총 12개 게이트 — 1번(호떡·빙떡 골목) · 2번(오메기떡) · 8번(야시장 32매대·수산·고객센터) · 8~10번(먹자골목)",
                "specialties": "오메기떡, 빙떡, 제주 감귤·한라봉, 은갈치·옥돔·전복·딱새우",
                "muslim_note": "야시장 흑돼지 꼬치·불초밥·접짝뼈·순대·스팸 김밥 주의. 아래 포크프리 후보 점포 및 도보권 무슬림 친화 식당(아살람, 기도 공간 보유)을 활용하세요.",
            },
            "en": {
                "address": "20 Gwandeok-ro 14-gil, Jeju-si (Seafood Market: 64-1 Gwandeok-ro)",
                "hours": "Day market 07:00–21:00 (daily) · Seafood 07:00–20:00 · Night Market (Gate 8) 18:00–24:00 (Nov–Apr) / 19:00–24:00 (May–Oct)",
                "parking_transit": "Public parking (124 + 294 spots, first 30 min free, 09:00–22:00) · 10 min by car from Jeju Airport or Bus 315/316/325/332",
                "zones": "12 Gates — Gate 1 (Bingtteok/Hotteok alley) · Gate 2 (Omegi-tteok) · Gate 8 (Night market 32 stalls & seafood) · Gates 8–10 (Food alley)",
                "specialties": "Omegi-tteok, Bingtteok, Jeju citrus/Hallabong, silver hairtail, red tilefish, abalone, shrimp",
                "muslim_note": "Skip night-market black pork skewers, pork sushi, blood sausage & spam kimbap. Use the vetted pork-free stalls below or walk to Asalam (prayer space available).",
            },
            "ar": {
                "address": "20 Gwandeok-ro 14-gil، مدينة جيجو (سوق الأسماك: 64-1 Gwandeok-ro)",
                "hours": "السوق النهاري 07:00–21:00 يومياً · سوق الأسماك 07:00–20:00 · السوق الليلي (بوابة 8) 18:00–24:00 شتاءً / 19:00–24:00 صيفاً",
                "parking_transit": "مواقف عامة (أول ٣٠ دقيقة مجاناً، 09:00–22:00) · ١٠ دقائق بالسيارة من مطار جيجو أو حافلات 315/316/325/332",
                "zones": "١٢ بوابة — بوابة ١ (زقاق بينغ-توك) · بوابة ٢ (حلوى أوميغي) · بوابة ٨ (السوق الليلي ٣٢ كشكاً وسوق الأسماك)",
                "specialties": "حلوى أوميغي، فطائر بينغ-توك، حمضيات جيجو، الأسماك الطازجة وأذن البحر والروبيان",
                "muslim_note": "تجنّب أسياخ لحم الخنزير الأسود والنقانق والكيمباب المضاف إليه لحم معلّب في السوق الليلي؛ واختر الأكشاك البحرية والحلويات أدناه أو مطعم السلام القريب (يتوفر مصلى).",
            },
            "id": {
                "address": "20 Gwandeok-ro 14-gil, Kota Jeju (Pasar Ikan: 64-1 Gwandeok-ro)",
                "hours": "Pasar siang 07:00–21:00 (setiap hari) · Pasar ikan 07:00–20:00 · Pasar Malam (Gate 8) 18:00–24:00 (Nov–Apr) / 19:00–24:00 (Mei–Okt)",
                "parking_transit": "Parkir umum (30 menit pertama gratis, 09:00–22:00) · 10 menit dari Bandara Jeju / Bus 315, 316, 325, 332",
                "zones": "12 Gerbang — Gate 1 (Gang bingtteok/hotteok) · Gate 2 (Omegi-tteok) · Gate 8 (Pasar malam 32 kios & seafood)",
                "specialties": "Omegi-tteok, bingtteok, jeruk Jeju & hallabong, ikan layur, okdom, abalon, udang",
                "muslim_note": "Hindari sate babi hitam, sosis darah, dan kimbap spam di pasar malam. Pilih kios bebas babi di bawah atau Asalam (ada musala) yang bisa ditempuh jalan kaki.",
            },
            "ms": {
                "address": "20 Gwandeok-ro 14-gil, Bandar Jeju (Pasar Ikan: 64-1 Gwandeok-ro)",
                "hours": "Pasar siang 07:00–21:00 (setiap hari) · Pasar ikan 07:00–20:00 · Pasar Malam (Gate 8) 18:00–24:00 (Nov–Apr) / 19:00–24:00 (Mei–Okt)",
                "parking_transit": "Parkir awam (30 minit pertama percuma, 09:00–22:00) · 10 minit dari Lapangan Terbang Jeju / Bas 315, 316, 325, 332",
                "zones": "12 Pintu — Gate 1 (Lorong bingtteok/hotteok) · Gate 2 (Omegi-tteok) · Gate 8 (Pasar malam 32 gerai & makanan laut)",
                "specialties": "Omegi-tteok, bingtteok, limau Jeju & hallabong, ikan timah, okdom, abalon, udang",
                "muslim_note": "Elakkan sate babi hitam, sosej darah dan kimbap daging tin di pasar malam. Pilih gerai bebas babi di bawah atau Asalam (ada ruang solat) berdekatan.",
            },
        },
        "heritage": {
            "source_url": "https://www.visitjeju.net",
            "localized": {
                "ko": {
                    "source_label": "출처: VisitJeju · 제주특별자치도",
                    "highlights": (
                        {
                            "label": "1945년 기원",
                            "text": "광복 직후 형성된 제주에서 가장 크고 오래된 상설 전통시장입니다. 1954년 큰 화재로 초기 시장이 소실됐지만 지금의 자리로 옮겨 재건되며 제주 상업의 중심지로 이어졌습니다.",
                        },
                        {
                            "label": "제주읍성 동문과 산지천",
                            "text": "조선시대 제주읍성의 네 성문 중 육지 물자가 드나들던 '동문(東門)' 부근에서 이름이 유래했습니다. 바로 옆 산지천은 옛 성 안팎을 가르던 하천으로 지금은 산책로와 탐라문화광장으로 이어집니다.",
                        },
                        {
                            "label": "낮의 장터, 밤의 수크",
                            "text": "낮에는 12개 게이트를 따라 감귤·오메기떡·은갈치 등 제철 특산물이 모이고, 해 질 녘이면 8번 게이트에 32개 야시장 매대가 열려 활기찬 저녁 장터가 됩니다.",
                        },
                    ),
                },
                "en": {
                    "source_label": "Source: VisitJeju · Jeju Official Guide",
                    "highlights": (
                        {
                            "label": "Since 1945",
                            "text": "Jeju's oldest and largest permanent traditional market, formed right after liberation in August 1945. Rebuilt at its current site after a major fire in 1954, it remains the island's commercial heart.",
                        },
                        {
                            "label": "East Gate & Sanjicheon",
                            "text": "Named after the East Gate (Dongmun) of Joseon-era Jeju Fortress, where goods from the mainland entered. Next door flows Sanjicheon Stream, once the old fortress boundary and now a scenic cultural walk.",
                        },
                        {
                            "label": "Day Market to Night Souq",
                            "text": "By day, 12 gates brim with Jeju citrus, omegi-tteok, and fresh catch; after dusk, Gate 8 lights up with 32 night-market stalls echoing a lively traditional souq.",
                        },
                    ),
                },
                "ar": {
                    "source_label": "المصدر: VisitJeju · الدليل الرسمي لجيجو",
                    "highlights": (
                        {
                            "label": "تاريخ يمتد منذ ١٩٤٥",
                            "text": "أقدم وأكبر سوق دائم في جيجو، نشأ مباشرةً بعد التحرير في أغسطس ١٩٤٥. وبعد حريق كبير عام ١٩٥٤ أُعيد بناؤه في موقعه الحالي ليظل قلب التجارة في الجزيرة.",
                        },
                        {
                            "label": "البوابة الشرقية وجدول سانجيتشون",
                            "text": "استمد اسمه من «دونغمون» أي البوابة الشرقية لقلعة جيجو في عهد جوسون حيث كانت تمر القوافل والبضائع. وبجواره يجري جدول سانجيتشون الذي تحوّل اليوم إلى ممشى ثقافي هادئ.",
                        },
                        {
                            "label": "من سوق نهاري إلى سوق ليلي حيوي",
                            "text": "نهاراً تمتد ١٢ بوابة بالحمضيات وحلوى أوميغي والأسماك الطازجة، ومع المساء تضيء بوابة ٨ بـ٣٢ كشكاً ليلياً بأجواء قريبة من الأسواق الشعبية التراثية.",
                        },
                    ),
                },
                "id": {
                    "source_label": "Sumber: VisitJeju · Panduan Resmi Jeju",
                    "highlights": (
                        {
                            "label": "Berdiri Sejak 1945",
                            "text": "Pasar tradisional permanen tertua dan terbesar di Jeju, terbentuk segera setelah kemerdekaan Agustus 1945 dan dibangun kembali di lokasi sekarang pascakebakaran besar 1954.",
                        },
                        {
                            "label": "Gerbang Timur & Sanjicheon",
                            "text": "Namanya berasal dari Gerbang Timur (Dongmun) Benteng Jeju era Joseon. Di sebelahnya mengalir Sungai Sanjicheon yang dulu memisahkan dalam dan luar benteng, kini menjadi jalur jalan santai.",
                        },
                        {
                            "label": "Pasar Siang hingga Pasar Malam",
                            "text": "Siang hari 12 gerbang dipenuhi jeruk Jeju, omegi-tteok, dan hasil laut segar; malam hari Gate 8 hidup dengan 32 kios kuliner malam yang ramai.",
                        },
                    ),
                },
                "ms": {
                    "source_label": "Sumber: VisitJeju · Panduan Rasmi Jeju",
                    "highlights": (
                        {
                            "label": "Sejak 1945",
                            "text": "Pasar tradisional kekal tertua dan terbesar di Jeju yang wujud selepas pembebasan Ogos 1945, lalu dibina semula di tapak kini selepas kebakaran besar 1954.",
                        },
                        {
                            "label": "Pintu Timur & Sanjicheon",
                            "text": "Dinamakan sempena Pintu Timur (Dongmun) Kota Jeju era Joseon. Di sisinya mengalir Sungai Sanjicheon yang dahulunya sempadan kota lama dan kini laluan riadah budaya.",
                        },
                        {
                            "label": "Pasar Siang ke Pasar Malam",
                            "text": "Waktu siang 12 pintu meriah dengan sitrus Jeju, omegi-tteok dan hasil laut; menjelang senja, Gate 8 dibuka dengan 32 gerai pasar malam.",
                        },
                    ),
                },
            },
        },
        "curated_vendor_ids": (
            "asalam",
            "mt_everest",
            "badajanchi",
            "dongmun_jerahon",
            "dongmun_bingtteok",
            "dongmun_woori",
            "dongmun_chakan",
            "dongmun_gyulmedal",
        ),
    },
    {
        "id": "olle_market",
        "name_ko": "서귀포 매일올레시장",
        "bridge_tag": "서귀포 대표 아케이드 수크(سوق) 연결",
        "localized": {
            "ar_msa": {
                "title": "سوق سيوغويبو أولي اليومي ← سوق مسقوف حيوي في جنوب جيجو",
                "story": "أكبر وأقدم سوق دائم في سيوغويبو بممر مسقوف يمتد أكثر من ٦٢٠ متراً تتوسطه قناة مائية بيئية للاستراحة. استكشف أكشاك الحلويات التقليدية والحمضيات والمأكولات البحرية الطازجة أدناه.",
                "tip": "تنبيه مهم: «فطائر الفول السوداني (땅콩만두)» في السوق تحتوي فعلياً على لحم خنزير — اختر الأكشاك المفحوصة أدناه.",
            },
            "ar_gulf": {
                "title": "سوق سيوغويبو أولي اليومي ← سوق مسقوف حيوي بجنوب جيجو",
                "story": "أكبر سوق دائم في سيوغويبو بممر مسقوف طويل وقناة مائية جميلة بالوسط للاستراحة. تصفح محلات السمك الطازج وحلوى أوميغي والحمضيات المفحوصة أدناه.",
                "tip": "انتبه: «دامبلينغ الفول السوداني (땅콩만두)» هنا فيها لحم خنزير فعلياً — اختار من المحلات المفحوصة تحت.",
            },
            "ar_egypt": {
                "title": "سوق سيوغويبو أولي ← أكبر سوق مسقوف في جنوب جيجو",
                "story": "أكبر وأقدم سوق دائم في سيوغويبو بسقف يحمي من المطر والشمس وممر مائي جميل في النص. اختار من محلات السمك والحلويات والفاكهة المفحوصة تحت.",
                "tip": "خد بالك: «ماندو الفول السوداني (땅콩만두)» في السوق جواها لحم خنزير فعلاً — اختار من المحلات تحت.",
            },
            "ar_levant": {
                "title": "سوق سيوغويبو أولي ← سوق مسقوف حيوي بجنوب جيجو",
                "story": "أكبر سوق دائم في سيوغويبو بممر مسقوف طويل وقناة مائية بالوسط للراحة. جرّب محلات المأكولات البحرية وحلوى أوميغي والحمضيات المفحوصة أدناه.",
                "tip": "ملاحظة مهمة: «ماندو الفول السوداني (땅콩만두)» بالسوق فيها لحم خنزير — اختار من المحلات المفحوصة تحت.",
            },
            "id": {
                "title": "Pasar Seogwipo Maeil Olle — Pasar Arkade Terbesar di Selatan Jeju",
                "story": "Pasar permanen terbesar di Seogwipo dengan arkade beratap sepanjang 620–710m dan saluran air ekologi di tengahnya. Jelajahi kios seafood, kue tradisional, dan jeruk Jeju pilihan di bawah.",
                "tip": "Perhatian: Pangsit kacang (땅콩만두) di pasar ini sebenarnya berisi daging babi — pilih kios bebas babi yang sudah disaring di bawah.",
            },
            "ms": {
                "title": "Pasar Seogwipo Maeil Olle — Pasar Arked Terbesar di Selatan Jeju",
                "story": "Pasar kekal terbesar di Seogwipo dengan arked berbumbung 620–710m dan laluan air ekologi di tengah. Terokai gerai makanan laut, kuih tradisi dan buah sitrus pilihan di bawah.",
                "tip": "Perhatian: Ladu kacang (땅콩만두) di pasar ini sebenarnya mengandungi daging babi — pilih gerai bebas babi di bawah.",
            },
            "en": {
                "title": "Seogwipo Maeil Olle Market — Jeju South's Covered Arcade Market",
                "story": "Seogwipo's largest permanent market, featuring a 620–710m covered arcade and a 110m koi stream resting zone. Browse vetted seafood, omegi-tteok, and citrus stalls below.",
                "tip": "Heads-up: Local 'peanut dumplings (땅콩만두)' actually contain pork — stick to the pork-free stalls verified below.",
            },
            "ko": {
                "title": "서귀포 매일올레시장 — 비·햇볕 걱정 없는 남부 최대 아케이드 시장",
                "story": "620~710m 왕(王)자형 자동 개폐 아케이드와 110m 생태수로 쉼터가 어우러진 서귀포 대표 상설시장입니다. 실제 메뉴를 확인한 포크프리 후보 점포를 아래에서 바로 둘러보세요.",
                "tip": "주의: 인기 간식 '땅콩만두'는 이름과 달리 돼지고기 만두입니다 · 아래 해산물·전통떡·생과일 점포를 우선 추천합니다.",
            },
        },
        "market_details": {
            "ko": {
                "address": "제주특별자치도 서귀포시 중앙로62번길 18 (지번 서귀동 340)",
                "hours": "연중무휴 · 하절기 07:00~21:00 / 동절기 07:00~20:00 (점포별 상이)",
                "parking_transit": "공영주차빌딩 232면(30분 무료, 20:00~09:00 무료) · 7번입구 정류소 201·231·232·281번 / 공항 600번 리무진 → 뉴강남호텔 도보 500m",
                "zones": "출입구 1~7번 왕(王)자형 구조 — 1번(떡·이중섭거리) · 2번(수산물) · 3·6번(과일·야채) · 4번(주차장·회/기념품) · 중앙 110m 생태수로 쉼터",
                "specialties": "오메기떡, 감귤·한라봉, 꽁치김밥, 딱새우·고등어·갈치회, 보말칼국수",
                "muslim_note": "우도돼지네 땅콩만두(돼지고기 만두)·흑돼지 꼬치/고로케/말이·야시장 돈마호크 주의. 4번 출구(회) → 3번(과일) → 1번(오메기떡) 동선이 편리합니다.",
            },
            "en": {
                "address": "18 Jungang-ro 62beon-gil, Seogwipo-si, Jeju",
                "hours": "Open daily · Summer 07:00–21:00 / Winter 07:00–20:00 (varies by stall)",
                "parking_transit": "Public parking building (232 spots; first 30 min free, 20:00–09:00 free) · Bus 201/231/232/281 at Gate 7 / Airport Limousine 600 → New Gangnam Hotel (500m walk)",
                "zones": "7 Gates in 王-layout — Gate 1 (Rice cakes/Lee Jung-seop St) · Gate 2 (Seafood) · Gates 3/6 (Fruit/Produce) · Gate 4 (Parking/Sashimi) · Central 110m koi stream",
                "specialties": "Omegi-tteok, Jeju Hallabong/citrus, saury kimbap, Jeju sashimi (shrimp/mackerel/hairtail), bomal sea-snail noodles",
                "muslim_note": "Avoid 'peanut dumplings (땅콩만두)' (pork filling), black pork skewers/croquettes & pork tomahawk. Easy route: Gate 4 (seafood) → Gate 3 (citrus) → Gate 1 (omegi-tteok).",
            },
            "ar": {
                "address": "18 Jungang-ro 62beon-gil، مدينة سيوغويبو، جيجو",
                "hours": "يومياً طوال العام · الصيف 07:00–21:00 / الشتاء 07:00–20:00 (يختلف حسب المتجر)",
                "parking_transit": "مبنى مواقف عام (أول ٣٠ دقيقة مجاناً، ومجاني 20:00–09:00) · حافلات 201/231/232/281 عند بوابة ٧ / باص المطار 600 ثم مشي ٥٠٠م",
                "zones": "٧ مداخل مسقوفة — مدخل ١ (حلوى أوميغي) · مدخل ٢ (مأكولات بحرية) · مدخل ٣ (حمضيات وفواكه) · مدخل ٤ (المواقف والأسماك) · قناة مائية وسطى ١١٠م",
                "specialties": "حلوى أوميغي، فاكهة هالابونغ والحمضيات، كيمباب سمك السوري، ساشيمي جيجو، نودلز بومال البحرية",
                "muslim_note": "تجنّب «ماندو الفول السوداني (땅콩만두)» لأنها محشوة بلحم الخنزير، وكذلك أسياخ الخنزير الأسود. مسار مريح: مدخل ٤ (أسماك) ← ٣ (فواكه) ← ١ (حلوى أوميغي).",
            },
            "id": {
                "address": "18 Jungang-ro 62beon-gil, Kota Seogwipo, Jeju",
                "hours": "Buka setiap hari · Musim panas 07:00–21:00 / Musim dingin 07:00–20:00",
                "parking_transit": "Gedung parkir umum (232 lot; 30 menit pertama gratis, 20:00–09:00 gratis) · Bus 201/231/232/281 di Gate 7 / Bus Bandara 600 → jalan 500m",
                "zones": "7 Pintu berbentuk 王 — Gate 1 (Kue/Omegi) · Gate 2 (Seafood) · Gate 3/6 (Buah/Sayur) · Gate 4 (Parkir/Sashimi) · Saluran air 110m di tengah",
                "specialties": "Omegi-tteok, jeruk Hallabong, kimbap ikan sauri, sashimi khas Jeju, mi siput laut bomal",
                "muslim_note": "Hindari 'pangsit kacang (땅콩만두)' (berisi daging babi) serta sate/kroket babi hitam. Rute praktis: Gate 4 (seafood) → Gate 3 (buah) → Gate 1 (omegi-tteok).",
            },
            "ms": {
                "address": "18 Jungang-ro 62beon-gil, Bandar Seogwipo, Jeju",
                "hours": "Setiap hari · Musim panas 07:00–21:00 / Musim sejuk 07:00–20:00",
                "parking_transit": "Bangunan parkir awam (232 lot; 30 minit pertama percuma, 20:00–09:00 percuma) · Bas 201/231/232/281 di Gate 7 / Bas Lapangan Terbang 600 → jalan 500m",
                "zones": "7 Pintu susunan 王 — Gate 1 (Kuih/Omegi) · Gate 2 (Makanan laut) · Gate 3/6 (Buah/Sayur) · Gate 4 (Parkir/Sashimi) · Laluan air 110m di tengah",
                "specialties": "Omegi-tteok, buah Hallabong/limau, kimbap ikan sauri, sashimi Jeju, mi siput laut bomal",
                "muslim_note": "Elakkan 'ladu kacang (땅콩만두)' (berinti babi) dan sate/kroket babi hitam. Laluan mudah: Gate 4 (makanan laut) → Gate 3 (buah) → Gate 1 (omegi-tteok).",
            },
        },
        "heritage": {
            "source_url": "https://www.visitjeju.net",
            "localized": {
                "ko": {
                    "source_label": "출처: VisitJeju · 한국관광공사",
                    "highlights": (
                        {
                            "label": "1960년대 서귀포의 장터",
                            "text": "1960년대 초 서귀포 중심가에 자연스럽게 열린 남부 최대 상설시장입니다. 1980년대 제주 감귤 산업의 호황과 함께 전성기를 누리며 지역민의 생활 중심지로 자리 잡았습니다.",
                        },
                        {
                            "label": "제주올레 6코스와의 만남",
                            "text": "2009년 제주올레 6코스가 시장 안을 통과하게 되면서 '서귀포매일올레시장'으로 이름을 바꾸고, 도보 여행자와 주민이 함께 어울리는 문화관광형 시장으로 재탄생했습니다.",
                        },
                        {
                            "label": "왕(王)자형 아케이드와 생태수로",
                            "text": "2000년대 현대화를 거쳐 620~710m 자동 개폐 아케이드와 중앙 110m 생태수로 쉼터를 갖추어 비나 햇볕 걱정 없이 걸을 수 있으며, 바로 옆 이중섭거리까지 이어집니다.",
                        },
                    ),
                },
                "en": {
                    "source_label": "Source: VisitJeju · Korea Tourism Organization",
                    "highlights": (
                        {
                            "label": "Born in the 1960s",
                            "text": "Seogwipo's largest permanent market grew organically in the early 1960s and thrived through the 1980s Jeju citrus boom as the southern coast's daily trading hub.",
                        },
                        {
                            "label": "Where Olle Trail 6 Passes Through",
                            "text": "In 2009, Jeju Olle Trail Route 6 was routed right through the market, earning its current name 'Maeil Olle Market' and turning it into a beloved stop for hikers and locals alike.",
                        },
                        {
                            "label": "All-Weather Arcade & Koi Stream",
                            "text": "Modernized in the 2000s with a 620–710m retractable roof in a 王-shaped layout, it features a 110m central resting stream and connects directly to Lee Jung-seop Culture Street.",
                        },
                    ),
                },
                "ar": {
                    "source_label": "المصدر: VisitJeju · هيئة السياحة الكورية",
                    "highlights": (
                        {
                            "label": "نشأة السوق في الستينيات",
                            "text": "نشأ بشكل طبيعي مطلع ستينيات القرن الماضي في قلب سيوغويبو، وازدهر في الثمانينيات مع طفرة زراعة الحمضيات ليصبح أكبر سوق دائم في جنوب جيجو.",
                        },
                        {
                            "label": "ملتقى مسار أولي السادس",
                            "text": "في عام ٢٠٠٩ أصبح مسار المشي الشهير «جيجو أولي ٦» يعبر قلب السوق، فحمل اسمه الحالي «سوق أولي اليومي» وتحوّل إلى محطة ثقافية وسياحية نابضة بالحياة.",
                        },
                        {
                            "label": "سقف يحمي من المطر وقناة مائية",
                            "text": "يمتد بسقف آلي بطول ٦٢٠–٧١٠ متراً يقي من الشمس والمطر، وتتوسطه قناة مائية بيئية بطول ١١٠ أمتار للاستراحة على مقربة من شارع الفنون لي جونغ-سيوب.",
                        },
                    ),
                },
                "id": {
                    "source_label": "Sumber: VisitJeju · Organisasi Pariwisata Korea",
                    "highlights": (
                        {
                            "label": "Tumbuh Sejak 1960-an",
                            "text": "Pasar permanen terbesar di Seogwipo yang tumbuh alami sejak awal 1960-an dan mencapai masa jayanya pada 1980-an seiring pesatnya industri jeruk Jeju.",
                        },
                        {
                            "label": "Dilintasi Jalur Olle 6",
                            "text": "Pada 2009, jalur jalan kaki Jeju Olle Rute 6 melewati bagian dalam pasar sehingga namanya berubah menjadi Maeil Olle Market dan berkembang sebagai pasar wisata budaya.",
                        },
                        {
                            "label": "Arkade Beratap & Saluran Air",
                            "text": "Dilengkapi atap otomatis sepanjang 620–710m yang nyaman saat hujan maupun terik, lengkap dengan saluran air ekologi 110m di tengah dan akses jalan kaki ke Jalan Lee Jung-seop.",
                        },
                    ),
                },
                "ms": {
                    "source_label": "Sumber: VisitJeju · Pertubuhan Pelancongan Korea",
                    "highlights": (
                        {
                            "label": "Wujud Sejak 1960-an",
                            "text": "Pasar kekal terbesar di Seogwipo yang berkembang secara semula jadi pada awal 1960-an dan memuncak pada 1980-an bersama kegemilangan industri sitrus Jeju.",
                        },
                        {
                            "label": "Laluan Denai Olle 6",
                            "text": "Pada 2009, denai pejalan kaki Jeju Olle Laluan 6 merentasi pasar ini lalu melahirkan nama Maeil Olle Market sebagai hab budaya pelawat dan penduduk tempatan.",
                        },
                        {
                            "label": "Arked Berbumbung & Alur Air",
                            "text": "Bumbung automatik 620–710m melindungi daripada hujan dan panas, manakala alur air ekologi 110m di tengah menyediakan ruang rehat berhampiran Jalan Lee Jung-seop.",
                        },
                    ),
                },
            },
        },
        "recommended_vendors": (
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
        "curated_vendor_ids": (
            "yatri",
            "olle_halmeoni",
            "olle_guksu",
            "olle_woojung",
            "olle_hoseong",
            "olle_galchi",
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
        "curated_vendor_ids": ("sunok", "badapunggyeong", "olle_galchi"),
        "heritage": {
            "source_url": "https://www.jeju.go.kr/haenyeo",
            "localized": {
                "ko": {
                    "source_label": "출처: 제주해녀박물관 · VisitJeju",
                    "highlights": (
                        {
                            "label": "2016년 유네스코 인류무형문화유산",
                            "text": "산소통 없이 한 숨으로 바다에 들어가 해산물을 채취하는 물질 기술과 자연을 지키는 생태 지식, 공동체 배려 문화를 인정받아 2016년 11월 유네스코에 등재되었습니다.",
                        },
                        {
                            "label": "숨비소리와 불턱의 공동체",
                            "text": "물 위로 올라와 숨을 고를 때 내는 휘파람 같은 호흡을 '숨비소리'라 부릅니다. 물질 전후 몸을 녹이던 돌담 쉼터 '불턱'은 물질 기술과 바다의 규율이 전해지던 소통의 공간이었습니다.",
                        },
                        {
                            "label": "1932년 제주 해녀 항일운동",
                            "text": "제주해녀박물관 앞 정원은 1932년 일제의 수탈에 맞서 일어선 국내 최대 규모 여성 항일운동의 집결지였습니다. 박물관과 주변 '숨비소리길'에서 그 기록을 만날 수 있습니다.",
                        },
                    ),
                },
                "en": {
                    "source_label": "Source: Jeju Haenyeo Museum · VisitJeju",
                    "highlights": (
                        {
                            "label": "UNESCO Intangible Heritage (2016)",
                            "text": "Inscribed in November 2016 for its breath-hold diving tradition without oxygen tanks, sustainable ocean harvesting knowledge, and strong community solidarity.",
                        },
                        {
                            "label": "Sumbisori & Bulteok",
                            "text": "Rising to the surface, divers exhale a distinct whistle-like breath called 'sumbisori'. Around 'bulteok'—stone-walled hearth shelters by the sea—knowledge and rules of the sea passed across generations.",
                        },
                        {
                            "label": "1932 Haenyeo Anti-Colonial Movement",
                            "text": "The grounds outside the Jeju Haenyeo Museum were a major rallying point for the 1932 movement—Korea's largest women-led anti-colonial protest—commemorated along the coastal Sumbisori Trail.",
                        },
                    ),
                },
                "ar": {
                    "source_label": "المصدر: متحف غواصات جيجو · VisitJeju",
                    "highlights": (
                        {
                            "label": "تراث ثقافي عالمي في اليونسكو (٢٠١٦)",
                            "text": "أُدرجت ثقافة غواصات جيجو (هاينيو) في نوفمبر ٢٠١٦ ضمن التراث الثقافي غير المادي لليونسكو تقديراً للغوص الحر دون أكسجين ومعرفتهن البيئية وروح التكافل المجتمعي.",
                        },
                        {
                            "label": "صوت «سومبيسوري» ومواقد «بولتوك»",
                            "text": "عند صعودهن للسطح يطلقن زفيراً يشبه الصفير يُعرف باسم «سومبيسوري». وفي «بولتوك» — ملاجئ حجرية دافئة على الساحل — تتوارث الأجيال مهارات الغوص وأعراف البحر.",
                        },
                        {
                            "label": "حركة الغواصات التاريخية عام ١٩٣٢",
                            "text": "شهدت ساحة متحف غواصات جيجو تجمعاً تاريخياً عام ١٩٣٢ في أكبر حركة نسائية سلمية ضد الاستعمار في كوريا، وتوثّقها معروضات المتحف وممشى «سومبيسوري» الساحلي.",
                        },
                    ),
                },
                "id": {
                    "source_label": "Sumber: Museum Haenyeo Jeju · VisitJeju",
                    "highlights": (
                        {
                            "label": "Warisan Takbenda UNESCO (2016)",
                            "text": "Ditetapkan UNESCO pada November 2016 atas tradisi menyelam satu napas tanpa tabung oksigen, pengetahuan ekologi laut berkelanjutan, dan solidaritas komunitasnya.",
                        },
                        {
                            "label": "Sumbisori & Bulteok",
                            "text": "Saat muncul ke permukaan, para Haenyeo mengembuskan napas bersiul khas bernama 'sumbisori'. Di 'bulteok'—perapian berdinding batu tepi pantai—ilmu menyelam diwariskan lintas generasi.",
                        },
                        {
                            "label": "Gerakan Perlawanan Haenyeo 1932",
                            "text": "Halaman Museum Haenyeo Jeju merupakan titik kumpul bersejarah gerakan perlawanan perempuan terbesar di Korea pada 1932, yang kini dikenang bersama jalur pesisir Sumbisori.",
                        },
                    ),
                },
                "ms": {
                    "source_label": "Sumber: Muzium Haenyeo Jeju · VisitJeju",
                    "highlights": (
                        {
                            "label": "Warisan Tidak Ketara UNESCO (2016)",
                            "text": "Diiktiraf UNESCO pada November 2016 atas tradisi selaman satu nafas tanpa tangki oksigen, ilmu pemuliharaan laut dan semangat komuniti yang erat.",
                        },
                        {
                            "label": "Sumbisori & Bulteok",
                            "text": "Ketika timbul ke permukaan, penyelam melepaskan hembusan bersiul unik digelar 'sumbisori'. Di 'bulteok'—tempat perapian batu di pantai—ilmu laut diwariskan turun-temurun.",
                        },
                        {
                            "label": "Gerakan Haenyeo 1932",
                            "text": "Perkarangan Muzium Haenyeo Jeju ialah lokasi perhimpunan bersejarah gerakan anti-penjajahan wanita terbesar di Korea pada 1932, berhampiran denai pesisir Sumbisori.",
                        },
                    ),
                },
            },
        },
        "market_details": {
            "ko": {
                "address": "제주특별자치도 제주시 구좌읍 해녀박물관길 26 (제주해녀박물관)",
                "hours": "09:00~18:00 (매표 마감 17:00) · 매주 월요일(공휴일 시 익일), 1월 1일, 설·추석 당일 휴관",
                "parking_transit": "박물관 무료 주차장 이용 가능 · 제주버스터미널 101·201번 버스 → 하도리/해녀박물관 정류장",
                "zones": "1전시실(해녀의 삶·불턱 재현) · 2전시실(물질 도구·1932 항일운동) · 3전시실(바다와 생태) · 야외 해녀항일운동기념탑 & 숨비소리길",
                "muslim_note": "해녀 해산물 식당은 포크프리 후보가 많으나, 미역국·조림의 맛술과 소고기 다시다 여부만 3초 카드로 확인하세요.",
            },
            "en": {
                "address": "26 Haenyeobangmulgwan-gil, Gujwa-eup, Jeju-si (Jeju Haenyeo Museum)",
                "hours": "09:00–18:00 (last entry 17:00) · Closed Mondays (or next weekday if holiday), Jan 1, Lunar New Year & Chuseok Day",
                "parking_transit": "Free museum parking · Bus 101 or 201 from Jeju Bus Terminal to Hado-ri / Haenyeo Museum stop",
                "zones": "Hall 1 (Daily life & bulteok hearth) · Hall 2 (Diving gear & 1932 movement) · Hall 3 (Ocean ecology) · Outdoor Memorial & Sumbisori Trail",
                "muslim_note": "Coastal seafood kitchens offer many pork-free dishes—just check cooking mirin and beef seasoning with the 3-second card.",
            },
            "ar": {
                "address": "26 Haenyeobangmulgwan-gil، غوجوا-أوب، مدينة جيجو (متحف غواصات جيجو)",
                "hours": "09:00–18:00 (آخر دخول 17:00) · مغلق أيام الإثنين و١ يناير وأيام العيدين الكوريين",
                "parking_transit": "موقف سيارات مجاني بالمتحف · حافلة 101 أو 201 من محطة حافلات جيجو حتى محطة متحف هاينيو",
                "zones": "قاعة ١ (حياة الغواصات وموقد بولتوك) · قاعة ٢ (أدوات الغوص وحركة ١٩٣٢) · قاعة ٣ (بيئة البحر) · النصب التذكاري وممشى سومبيسوري",
                "muslim_note": "مطاعم البحر القريبة تضم خيارات كثيرة بلا لحم خنزير — يكفي التحقق السريع من الميرين والبهارات ببطاقة ٣ ثوانٍ.",
            },
            "id": {
                "address": "26 Haenyeobangmulgwan-gil, Gujwa-eup, Kota Jeju (Museum Haenyeo Jeju)",
                "hours": "09:00–18:00 (tiket tutup 17:00) · Tutup setiap Senin, 1 Jan, hari H Seollal & Chuseok",
                "parking_transit": "Parkir museum gratis · Bus 101 atau 201 dari Terminal Bus Jeju menuju halte Haenyeo Museum",
                "zones": "Galeri 1 (Kehidupan & bulteok) · Galeri 2 (Alat selam & gerakan 1932) · Galeri 3 (Ekologi laut) · Monumen & Jalur Sumbisori",
                "muslim_note": "Restoran seafood pesisir banyak yang bebas babi — cukup cek mirin masak dan bumbu kaldu daging dengan kartu 3 detik.",
            },
            "ms": {
                "address": "26 Haenyeobangmulgwan-gil, Gujwa-eup, Bandar Jeju (Muzium Haenyeo Jeju)",
                "hours": "09:00–18:00 (masuk akhir 17:00) · Tutup setiap Isnin, 1 Jan, hari Seollal & Chuseok",
                "parking_transit": "Parkir muzium percuma · Bas 101 atau 201 dari Terminal Bas Jeju ke hentian Muzium Haenyeo",
                "zones": "Galeri 1 (Kehidupan & bulteok) · Galeri 2 (Alat selam & gerakan 1932) · Galeri 3 (Ekologi laut) · Tugu & Denai Sumbisori",
                "muslim_note": "Restoran makanan laut pesisir menawarkan banyak pilihan bebas babi — semak mirin dan perasa stok daging dengan kad 3 saat.",
            },
        },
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
        "heritage": {
            "source_url": "https://www.visitjeju.net",
            "localized": {
                "ko": {
                    "source_label": "출처: VisitJeju · 제주세계자연유산",
                    "highlights": (
                        {
                            "label": "2007년 유네스코 세계자연유산",
                            "text": "거문오름에서 흘러내린 용암이 만든 총 길이 약 7.4km의 대형 용암동굴로, 2007년 '제주 화산섬과 용암동굴'로 유네스코 세계자연유산에 등재됐습니다. 제2입구에서 약 1km 구간이 일반에 공개됩니다.",
                        },
                        {
                            "label": "1946년 부종휴 선생과 '꼬마탐험대'",
                            "text": "1946년 김녕초등학교 교사 부종휴 선생과 5~6학년 제자 30여 명이 횃불과 짚신만으로 탐사에 나서 동굴을 세상에 알렸습니다. 이름은 옛 지명 '만쟁이 거멀'과 '매우 길다'는 뜻에서 유래했습니다.",
                        },
                        {
                            "label": "7.6m 용암석주와 거북바위",
                            "text": "공개 구간 끝에는 높이 약 7.6m의 세계적 규모 용암석주가 서 있고, 천장에서 떨어진 암석이 용암에 실려 굳어 제주도와 거북을 닮은 '거북바위(용암표석)'도 대표 볼거리입니다.",
                        },
                    ),
                },
                "en": {
                    "source_label": "Source: VisitJeju · Jeju World Natural Heritage",
                    "highlights": (
                        {
                            "label": "UNESCO World Natural Heritage (2007)",
                            "text": "Part of the Geomunoreum Lava Tube System spanning ~7.4 km, inscribed by UNESCO in 2007 under 'Jeju Volcanic Island and Lava Tubes'. About 1 km from Entrance 2 is open to visitors.",
                        },
                        {
                            "label": "1946 'Little Explorers' Discovery",
                            "text": "In 1946, elementary teacher Bu Jong-hyu and ~30 fifth- and sixth-grade students explored the pitch-black tube with straw sandals and torches, introducing Manjanggul to the world.",
                        },
                        {
                            "label": "7.6m Lava Column & Turtle Rock",
                            "text": "The public trail ends at a 7.6-meter lava column—one of the largest on Earth—passing 'Turtle Rock', a fallen ceiling boulder carried and frozen by ancient lava in the shape of Jeju.",
                        },
                    ),
                },
                "ar": {
                    "source_label": "المصدر: VisitJeju · التراث الطبيعي العالمي لجيجو",
                    "highlights": (
                        {
                            "label": "تراث طبيعي عالمي لليونسكو (٢٠٠٧)",
                            "text": "يمتد نفق الحمم البركانية نحو ٧.٤ كم ضمن منظومة غومون-أوروم، وأُدرج عام ٢٠٠٧ في قائمة اليونسكو للتراث الطبيعي العالمي، ويُفتح للزوار نحو كيلومتر واحد من المدخل الثاني.",
                        },
                        {
                            "label": "اكتشاف «المستكشفين الصغار» عام ١٩٤٦",
                            "text": "في عام ١٩٤٦ قاد المعلم بو جونغ-هيو نحو ٣٠ تلميذاً من الصفين الخامس والسادس بالمشاعل والحبال فقط لاستكشاف النفق المظلم وتعريف العالم بكهف مانجانغ-غول.",
                        },
                        {
                            "label": "عمود الحمم (٧.٦م) وصخرة السلحفاة",
                            "text": "تنتهي الجولة عند عمود حمم بركانية بارتفاع ٧.٦ أمتار يُعد من الأكبر عالمياً، مروراً بـ«صخرة السلحفاة» التي حملتها الحمم وتشكّلت بهيئة تشبه جزيرة جيجو.",
                        },
                    ),
                },
                "id": {
                    "source_label": "Sumber: VisitJeju · Warisan Alam Dunia Jeju",
                    "highlights": (
                        {
                            "label": "Warisan Alam Dunia UNESCO (2007)",
                            "text": "Terowongan lava sepanjang ~7,4 km bagian dari sistem Geomunoreum yang ditetapkan UNESCO pada 2007. Sekitar 1 km dari Pintu 2 dibuka untuk kunjungan umum.",
                        },
                        {
                            "label": "Penemuan 'Penjelajah Cilik' 1946",
                            "text": "Pada 1946, guru SD Bu Jong-hyu bersama sekitar 30 murid kelas 5–6 menjelajahi gua gelap ini hanya bermodal obor dan sandal jerami hingga memperkenalkan Manjanggul ke dunia.",
                        },
                        {
                            "label": "Pilar Lava 7,6m & Batu Kura-kura",
                            "text": "Ujung jalur wisata menampilkan pilar lava setinggi 7,6 meter berskala dunia, melewati 'Batu Kura-kura' yang terbawa aliran lava purba dan menyerupai pulau Jeju.",
                        },
                    ),
                },
                "ms": {
                    "source_label": "Sumber: VisitJeju · Warisan Alam Dunia Jeju",
                    "highlights": (
                        {
                            "label": "Warisan Alam Dunia UNESCO (2007)",
                            "text": "Terowong lava sepanjang ~7.4 km dalam sistem Geomunoreum yang diiktiraf UNESCO pada 2007. Kira-kira 1 km dari Pintu 2 dibuka kepada pengunjung.",
                        },
                        {
                            "label": "Penemuan 'Penjelajah Cilik' 1946",
                            "text": "Pada 1946, guru sekolah rendah Bu Jong-hyu bersama kira-kira 30 muridnya meneroka gua ini dengan obor dan tali sahaja lalu memperkenalkannya kepada dunia.",
                        },
                        {
                            "label": "Tiang Lava 7.6m & Batu Penyu",
                            "text": "Penghujung laluan mempamerkan tiang lava setinggi 7.6 meter bertaraf dunia, melintasi 'Batu Penyu' yang hanyut bersama lava purba menyerupai bentuk pulau Jeju.",
                        },
                    ),
                },
            },
        },
        "market_details": {
            "ko": {
                "address": "제주특별자치도 제주시 구좌읍 만장굴길 182 (김녕리)",
                "hours": "09:00~18:00 · 매월 첫째 주 수요일 휴관 (정밀 안전점검·보수 후 2026년 5월 30일 재개방, 문의 064-710-7903)",
                "parking_transit": "만장굴 공영주차장 이용 가능 · 제주버스터미널 201번(동일주) → 만장굴입구 하차 후 711-1·711-2번 환승",
                "zones": "제2입구 → 용암유석·용암발가락 → 거북바위(용암표석) → 7.6m 용암석주 종점 (왕복 약 2km, 50분 소요)",
                "muslim_note": "관람 약 50분 · 동굴 안은 연중 11~21℃로 서늘하고 미끄럽습니다. 관람 후 원도심 유명 식당 방문 전 숨은 돼지 육수를 확인하세요.",
            },
            "en": {
                "address": "182 Manjanggul-gil, Gujwa-eup, Jeju-si (Gimnyeong-ri)",
                "hours": "09:00–18:00 · Closed 1st Wednesday of every month (reopened May 30, 2026 after safety restoration; info +82-64-710-7903)",
                "parking_transit": "Public parking on-site · Bus 201 from Jeju Bus Terminal → transfer to 711-1 or 711-2 at Manjanggul Entrance",
                "zones": "Entrance 2 → Lava flowstone & lava toe → Turtle Rock → 7.6m Lava Column turnaround (~2 km round trip, ~50 min)",
                "muslim_note": "Allow ~50 min · Inside stays 11–21°C with damp floors; wear non-slip shoes and inspect Jeju City broths for hidden pork afterward.",
            },
            "ar": {
                "address": "182 Manjanggul-gil، غوجوا-أوب، مدينة جيجو",
                "hours": "09:00–18:00 · مغلق أول أربعاء من كل شهر (أُعيد افتتاحه في ٣٠ مايو ٢٠٢٦ بعد أعمال الصيانة، للاستفسار: 064-710-7903)",
                "parking_transit": "موقف عام متوفر · حافلة 201 من محطة جيجو ثم التحويل إلى 711-1 أو 711-2 عند مدخل مانجانغ-غول",
                "zones": "المدخل ٢ ← تكوينات الحمم ← صخرة السلحفاة ← عمود الحمم ٧.٦م (نحو ٢ كم ذهاباً وإياباً، ~٥٠ دقيقة)",
                "muslim_note": "مدة الجولة ~٥٠ دقيقة · الحرارة ١١–٢١ درجة والأرضية رطبة؛ ارتدِ حذاءً ثابتاً وافحص قوائم مطاعم وسط المدينة لاحقاً.",
            },
            "id": {
                "address": "182 Manjanggul-gil, Gujwa-eup, Kota Jeju",
                "hours": "09:00–18:00 · Tutup Rabu pertama tiap bulan (dibuka kembali 30 Mei 2026 pasca perbaikan keamanan; info 064-710-7903)",
                "parking_transit": "Parkir umum tersedia · Bus 201 dari Terminal Bus Jeju → pindah 711-1/711-2 di Manjanggul Entrance",
                "zones": "Pintu 2 → Aliran lava → Batu Kura-kura → Pilar Lava 7,6m (PP ~2 km, ~50 menit)",
                "muslim_note": "Durasi ~50 menit · Suhu 11–21°C dan lantai lembap; pakai sepatu antiselip dan cek kaldu babi di restoran kota setelahnya.",
            },
            "ms": {
                "address": "182 Manjanggul-gil, Gujwa-eup, Bandar Jeju",
                "hours": "09:00–18:00 · Tutup Rabu pertama setiap bulan (dibuka semula 30 Mei 2026 selepas pembaikan keselamatan; info 064-710-7903)",
                "parking_transit": "Parkir awam tersedia · Bas 201 dari Terminal Bas Jeju → tukar 711-1/711-2 di pintu masuk Manjanggul",
                "zones": "Pintu 2 → Formasi lava → Batu Penyu → Tiang Lava 7.6m (pergi balik ~2 km, ~50 minit)",
                "muslim_note": "Tempoh ~50 minit · Suhu 11–21°C dan lantai lembap; pakai kasut tidak licin dan semak stok babi di restoran bandar selepasnya.",
            },
        },
    },
    {
        "id": "aewol_coast",
        "name_ko": "애월 한담해안 · 노을 해안도로",
        "bridge_tag": "걸프·오만 해변 산책로처럼 즐기는 화산 해안 일몰",
        "localized": {
            "ar_msa": {
                "title": "ساحل أيوول هاندام ← ممشى الغروب البركاني على البحر الفيروزي",
                "story": "يُعدّ ساحل أيوول في غرب جيجو من أجمل ممرات المشي البحرية حيث تلتقي الصخور البركانية السوداء بالمياه الفيروزية الصافية. بعد جولة الغروب، استكشف المطاعم الصديقة للمسلمين والمأكولات البحرية القريبة.",
                "tip": "أجمل وقت قبل الغروب بساعة · راجع خيارات المطاعم أدناه وتأكد من خلوّ المرق من الكحول.",
            },
            "ar_gulf": {
                "title": "ساحل أيوول هاندام ← ممشى غروب بحري يشبه كورنيش الخليج",
                "story": "في غرب جيجو، يجمع ممشى هاندام بين الصخور البركانية السوداء والمياه الفيروزية والهدوء وقت الغروب. بعدها جرّب المطاعم الهندية والبحرية القريبة المفحوصة أدناه.",
                "tip": "أفضل وقت قبل المغرب بساعة · افحص الصلصة والمكونات ببطاقة المطبخ السريعة.",
            },
            "ar_egypt": {
                "title": "ساحل أيوول هاندام ← كورنيش غروب بركاني بمياه فيروزية",
                "story": "من أحلى أماكن الغروب في غرب جيجو بين الصخور البركانية والمياه الصافية. بعد التمشية، تقدر تجرب المطاعم القريبة تحت وتفحص الأكل في ٣ ثواني.",
                "tip": "أحلى وقت قبل الغروب بساعة · اتأكد من البهارات والصلصة قبل الطلب.",
            },
            "ar_levant": {
                "title": "ساحل أيوول هاندام ← ممشى غروب بحري غرب جيجو",
                "story": "ممشى ساحلي هادي غرب جيجو بتلتقي فيه الصخور البركانية بالمي الفيروزية وقت الغروب. وبعد المشي، جرّب المطاعم الهندية والبحرية القريبة تحت.",
                "tip": "الوقت الأنسب قبل الغروب بساعة · افحص المكونات بسرعة قبل الطلب.",
            },
            "id": {
                "title": "Pantai Handam Aewol — Jalur Sunset Pesisir Vulkanik Jeju",
                "story": "Berada di pesisir barat Jeju, Jalur Pesisir Handam memadukan batu basal hitam, air laut toska jernih, dan pemandangan matahari terbenam. Lanjutkan makan di restoran ramah Muslim & seafood pilihan di bawah.",
                "tip": "Waktu terbaik 1 jam sebelum sunset · Cek menu restoran Aewol & pesisir di bawah.",
            },
            "ms": {
                "title": "Pantai Handam Aewol — Laluan Matahari Terbenam Pesisir Gunung Berapi",
                "story": "Di pantai barat Jeju, Laluan Handam menggabungkan batuan basalt hitam, laut biru jernih dan panorama matahari terbenam. Teruskan menjamu selera di restoran mesra Muslim & makanan laut di bawah.",
                "tip": "Masa terbaik 1 jam sebelum senja · Semak restoran Aewol & pesisir di bawah.",
            },
            "en": {
                "title": "Aewol Handam Coast — Volcanic Turquoise Sunset Walk",
                "story": "On Jeju's western shore, the Handam Coastal Trail traces black basalt cliffs beside crystal turquoise water and sunset cafés. Pair your walk with the Muslim-owned & coastal seafood kitchens below.",
                "tip": "Best 1 hour before sunset · Check seasoning & grill separation in 3 seconds.",
            },
            "ko": {
                "title": "애월 한담해안 — 에메랄드 바다와 현무암이 어우러진 노을 산책길",
                "story": "제주 서쪽 대표 해안 산책로로 투명한 에메랄드 바다와 검은 용암 바위, 탁 트인 서해 일몰이 어우러집니다. 산책 후 애월·해안도로 무슬림 친화 식당과 해산물 맛집을 바로 확인해 보세요.",
                "tip": "일몰 1시간 전 방문 추천 · 해안도로 이동 동선에 맞춰 아래 점포의 메뉴를 미리 확인해 보세요.",
            },
        },
        "recommended_vendors": (
            {
                "board_id": "sunok",
                "shop_name": "순옥이네명가 (도두동)",
                "area": "제주시 도두 해안",
                "localized": {
                    "ar_msa": {"tag": "طريق الساحل", "pitch": "خيارات بحرية طازجة على طريق الساحل بين المطار وأيوول."},
                    "ar_gulf": {"tag": "طريق الساحل", "pitch": "أكل بحري طازج على طريق الساحل بين المطار وأيوول."},
                    "ar_egypt": {"tag": "طريق الساحل", "pitch": "أكل بحري طازج على طريق الساحل بين المطار وأيوول."},
                    "ar_levant": {"tag": "طريق الساحل", "pitch": "مأكولات بحرية طازجة على طريق الساحل نحو أيوول."},
                    "id": {"tag": "Jalur Pesisir", "pitch": "Seafood segar di jalur pesisir antara Bandara Jeju dan Aewol."},
                    "ms": {"tag": "Laluan Pesisir", "pitch": "Makanan laut segar di laluan pesisir antara lapangan terbang dan Aewol."},
                    "en": {"tag": "Coastal Route", "pitch": "Fresh coastal seafood along the scenic drive between Jeju Airport and Aewol."},
                    "ko": {"tag": "해안도로 동선", "pitch": "공항에서 애월로 향하는 해안도로에서 만나는 제주 해산물 메뉴를 확인해 보세요."},
                },
            },
        ),
        "curated_vendor_ids": ("indian_kitchen", "badapunggyeong"),
        "heritage": {
            "source_url": "https://www.visitjeju.net",
            "localized": {
                "ko": {
                    "source_label": "출처: VisitJeju · 제주관광공사",
                    "highlights": (
                        {
                            "label": "구불구불 이어지는 1.2km 용암 해안길",
                            "text": "애월항에서 곽지과물해변까지 이어지는 약 1.2km 해안 산책로로, 굽이치는 검은 현무암 바위와 투명한 바다 빛깔 덕분에 제주시 숨은 비경으로 꼽힙니다.",
                        },
                        {
                            "label": "투명 카약과 서해 노을 명소",
                            "text": "잔잔한 만 지형 덕분에 낮에는 투명 카약 체험이 활발하고, 해 질 녘에는 수평선 너머로 붉게 물드는 서부 해안 일몰을 감상할 수 있습니다.",
                        },
                        {
                            "label": "공항~애월 해안도로 여행 동선",
                            "text": "제주국제공항에서 서해안로를 따라 차로 약 30~40분 거리라 서부 여행 첫 일정이나 마지막 날 코스로 무슬림 친화 식당과 함께 묶기 좋습니다.",
                        },
                    ),
                },
                "en": {
                    "source_label": "Source: VisitJeju · Jeju Tourism Organization",
                    "highlights": (
                        {
                            "label": "1.2 km Winding Basalt Coast Trail",
                            "text": "Stretching ~1.2 km from Aewol Port to Gwakji Beach, this curved lava-rock promenade hugs clear turquoise shallows and ranks among Jeju City's signature coastal vistas.",
                        },
                        {
                            "label": "Clear Kayaks & Western Sunset",
                            "text": "Sheltered coves make daytime transparent kayaking popular, while dusk turns the open western horizon into one of Jeju's top sunset viewpoints.",
                        },
                        {
                            "label": "Easy Airport-to-West Route",
                            "text": "Located 30–40 minutes west of Jeju Airport along the coastal road, pairing naturally with Aewol's Indian Kitchen and Dodu's coastal seafood stops.",
                        },
                    ),
                },
                "ar": {
                    "source_label": "المصدر: VisitJeju · هيئة سياحة جيجو",
                    "highlights": (
                        {
                            "label": "ممشى البازلت الساحلي (١.٢ كم)",
                            "text": "يمتد نحو ١.٢ كم من ميناء أيوول إلى شاطئ غواكجي فوق صخور الحمم السوداء بمحاذاة المياه الفيروزية الصافية، ويُعد من أبرز المناظر الساحلية في جيجو.",
                        },
                        {
                            "label": "الكاياك الشفاف وغروب الساحل الغربي",
                            "text": "تسمح الخلجان الهادئة بتجربة الكاياك الشفاف نهاراً، بينما يتحول الأفق الغربي عند الغروب إلى أحد أجمل مشاهد المساء في الجزيرة.",
                        },
                        {
                            "label": "مسار مريح من المطار إلى الغرب",
                            "text": "يبعد نحو ٣٠–٤٠ دقيقة بالسيارة عن مطار جيجو عبر الطريق الساحلي، مما يسهل دمجه مع مطاعم أيوول الصديقة للمسلمين.",
                        },
                    ),
                },
                "id": {
                    "source_label": "Sumber: VisitJeju · Organisasi Pariwisata Jeju",
                    "highlights": (
                        {
                            "label": "Jalur Pesisir Basal 1,2 km",
                            "text": "Membentang ~1,2 km dari Pelabuhan Aewol ke Pantai Gwakji di tepi tebing batu lava hitam dan air laut toska jernih.",
                        },
                        {
                            "label": "Kayak Transparan & Sunset Barat",
                            "text": "Teluk tenang cocok untuk kayak transparan di siang hari, sementara senja menghadirkan panorama matahari terbenam khas pesisir barat Jeju.",
                        },
                        {
                            "label": "Rute Praktis Bandara ke Barat",
                            "text": "Sekitar 30–40 menit berkendara dari Bandara Jeju lewat jalur pesisir, mudah dipadukan dengan restoran ramah Muslim di Aewol.",
                        },
                    ),
                },
                "ms": {
                    "source_label": "Sumber: VisitJeju · Pertubuhan Pelancongan Jeju",
                    "highlights": (
                        {
                            "label": "Laluan Pesisir Basalt 1.2 km",
                            "text": "Merentang ~1.2 km dari Pelabuhan Aewol ke Pantai Gwakji menyusuri batuan lava hitam dan laut biru kehijauan yang jernih.",
                        },
                        {
                            "label": "Kayak Lutsinar & Matahari Terbenam",
                            "text": "Teluk tenang popular untuk kayak lutsinar pada waktu siang dan pemandangan senja di ufuk barat pada petang hari.",
                        },
                        {
                            "label": "Laluan Mudah Lapangan Terbang ke Barat",
                            "text": "Kira-kira 30–40 minit memandu dari Lapangan Terbang Jeju melalui jalan pesisir, sesuai digabung bersama restoran mesra Muslim di Aewol.",
                        },
                    ),
                },
            },
        },
        "market_details": {
            "ko": {
                "address": "제주특별자치도 제주시 애월읍 애월로1길 26-4 일대 (한담해안산책로)",
                "hours": "상시 개방 (연중무휴 · 일몰 1시간 전 방문 권장)",
                "parking_transit": "한담 공영주차장·곽지해변 주차장 이용 · 제주시외버스터미널 202번 → 한담동 정류소 하차",
                "zones": "애월항 입구 → 한담해안산책로(1.2km) → 투명 카약 선착장 → 곽지해수욕장",
                "muslim_note": "애월 카페거리 베이커리는 젤라틴·버터·주류 향료 여부를 확인하세요. 아래 WhereHalal 검증 식당(인디언 키친·바다풍경)을 우선 추천합니다.",
            },
            "en": {
                "address": "26-4 Aewol-ro 1-gil, Aewol-eup, Jeju-si (Handam Coastal Trail)",
                "hours": "Open 24/7 year-round (sunset viewing recommended 1 hr prior)",
                "parking_transit": "Handam & Gwakji public lots · Bus 202 from Jeju Bus Terminal → Handam-dong stop",
                "zones": "Aewol Port → 1.2 km Handam Coastal Walk → Clear kayak dock → Gwakji Beach",
                "muslim_note": "At café bakeries check for gelatin or alcohol flavorings; use the WhereHalal-listed Indian Kitchen & Badapunggyeong below.",
            },
            "ar": {
                "address": "26-4 Aewol-ro 1-gil، أيوول-أوب، مدينة جيجو (ممشى هاندام)",
                "hours": "مفتوح طوال اليوم يومياً (يُفضل قبل الغروب بساعة)",
                "parking_transit": "مواقف هاندام وغواكجي العامة · حافلة 202 من محطة جيجو إلى محطة Handam-dong",
                "zones": "ميناء أيوول ← ممشى هاندام (١.٢ كم) ← رصيف الكاياك ← شاطئ غواكجي",
                "muslim_note": "في مقاهي المخبوزات تحقّق من الجيلاتين ونكهات الكحول؛ واستعن بالمطاعم المفحوصة أدناه.",
            },
            "id": {
                "address": "26-4 Aewol-ro 1-gil, Aewol-eup, Kota Jeju (Jalur Pesisir Handam)",
                "hours": "Buka 24 jam setiap hari (disarankan 1 jam sebelum sunset)",
                "parking_transit": "Parkir umum Handam & Gwakji · Bus 202 dari Terminal Jeju → halte Handam-dong",
                "zones": "Pelabuhan Aewol → Jalur Handam 1,2 km → Dermaga kayak → Pantai Gwakji",
                "muslim_note": "Di kafe roti cek gelatin atau perisa alkohol; prioritaskan Indian Kitchen & Badapunggyeong di bawah.",
            },
            "ms": {
                "address": "26-4 Aewol-ro 1-gil, Aewol-eup, Bandar Jeju (Laluan Pesisir Handam)",
                "hours": "Dibuka 24 jam setiap hari (disyorkan 1 jam sebelum senja)",
                "parking_transit": "Parkir awam Handam & Gwakji · Bas 202 dari Terminal Jeju → hentian Handam-dong",
                "zones": "Pelabuhan Aewol → Laluan Handam 1.2 km → Jeti kayak → Pantai Gwakji",
                "muslim_note": "Di kafe pastri semak gelatin atau perisa alkohol; pilih Indian Kitchen & Badapunggyeong di bawah.",
            },
        },
    },
    {
        "id": "yongduam_sinjeju",
        "name_ko": "용두암 · 연동 신제주 도심",
        "bridge_tag": "공항 10분 화산 관문과 신제주 무슬림 친화 식도락",
        "localized": {
            "ar_msa": {
                "title": "صخرة رأس التنين (يونغدوام) ووسط شين-جيجو ← بوابة الجزيرة قرب المطار",
                "story": "صخرة بركانية شهيرة تشكّلت من الحمم والرياح على بُعد ١٠ دقائق من مطار جيجو، وتجاور حي يوندونغ العصري الذي يضم عدة مطاعم هندية وعربية وبحرية مناسبة لأول أو آخر يوم في الرحلة.",
                "tip": "مناسبة جداً قبل المغادرة أو بعد الوصول مباشرة · اختر من المطاعم القريبة من المطار أدناه.",
            },
            "ar_gulf": {
                "title": "صخرة يونغدوام ووسط شين-جيجو ← أول محطة قرب المطار",
                "story": "صخرة بركانية مشهورة على البحر تبعد ١٠ دقائق بس من مطار جيجو، وبجنبها حي يوندونغ اللي فيه مطاعم هندية ولحم ضأن وأكل بحري ممتازة لأول أو آخر يوم.",
                "tip": "ممتازة بعد الوصول أو قبل المطار · شوف المطاعم القريبة أدناه.",
            },
            "ar_egypt": {
                "title": "صخرة يونجدوام ووسط شين-جيجو ← أول محطة جنب المطار",
                "story": "صخرة بركانية مشهورة على البحر على بُعد ١٠ دقايق من مطار جيجو، وجنبها منطقة يوندونج اللي فيها مطاعم هندي ولحمة ضاني وسمك لأول أو آخر يوم في السفر.",
                "tip": "مثالية أول يوم أو قبل المطار · اختار من المطاعم القريبة تحت.",
            },
            "ar_levant": {
                "title": "صخرة يونغدوام ووسط شين-جيجو ← بوابة جيجو قرب المطار",
                "story": "صخرة بركانية شهيرة على الساحل على بُعد ١٠ دقائق من المطار، وقريبة من حي يوندونغ اللي بيضم مطاعم هندية ولحم ضأن ومأكولات بحرية.",
                "tip": "مناسبة جداً عند الوصول أو قبل السفر · تفحص المطاعم القريبة تحت.",
            },
            "id": {
                "title": "Batu Yongduam & Pusat Sinjeju — Gerbang Vulkanik 10 Menit dari Bandara",
                "story": "Formasi batu lava ikonik berbentuk kepala naga hanya 10 menit dari Bandara Jeju, berdekatan dengan kawasan Yeon-dong yang memiliki restoran India, daging domba, dan seafood ramah Muslim.",
                "tip": "Ideal untuk hari kedatangan atau sebelum terbang pulang · Cek restoran terdekat di bawah.",
            },
            "ms": {
                "title": "Batu Yongduam & Pusat Sinjeju — Gerbang Gunung Berapi 10 Minit dari Lapangan Terbang",
                "story": "Formasi batu lava ikonik berbentuk kepala naga hanya 10 minit dari Lapangan Terbang Jeju, berhampiran kawasan Yeon-dong dengan restoran India, kambing dan makanan laut mesra Muslim.",
                "tip": "Sesuai pada hari ketibaan atau sebelum berlepas · Semak restoran berhampiran di bawah.",
            },
            "en": {
                "title": "Yongduam Rock & Sinjeju — Jeju's Volcanic Gateway Near the Airport",
                "story": "Carved by lava and sea winds just 10 minutes from Jeju Airport, Yongduam pairs seamlessly with nearby Yeon-dong's Muslim-owned Indian, lamb, and coastal seafood dining on arrival or departure day.",
                "tip": "Ideal first or last stop near Jeju Airport · Browse nearby vetted kitchens below.",
            },
            "ko": {
                "title": "용두암 · 신제주 연동 — 공항 10분 화산 관문과 도심 다이닝",
                "story": "용암과 파도가 빚은 높이 10m 용머리 바위 '용두암'과 공항 10분 거리의 연동·신제주 도심입니다. 여행 첫날이나 출국 전 가볍게 들러 검증된 인도·양고기·해산물 식당을 이용하기 좋습니다.",
                "tip": "공항 이동 전후 코스 추천 · 아래 WhereHalal 교차 검증 점포의 메뉴와 성분을 미리 확인해 보세요.",
            },
        },
        "recommended_vendors": (
            {
                "board_id": "black_pork",
                "shop_name": "연동 흑돼지 구이집",
                "area": "제주시 연동",
                "localized": {
                    "ar_msa": {"tag": "ملاحظة حي يوندونغ", "pitch": "في شوارع يوندونغ تكثر مطاعم الشواء — افحص القائمة أولاً واختر المطاعم المفحوصة أدناه."},
                    "ar_gulf": {"tag": "تنبيه يوندونغ", "pitch": "حي يوندونغ فيه مطاعم شواء كثيرة — اختر المطاعم المفحوصة أدناه أو افحص القائمة أول."},
                    "ar_egypt": {"tag": "تنبيه يوندونج", "pitch": "منطقة يوندونج فيها مطاعم شواء كتير — اختار المطاعم المفحوصة تحت أو افحص المنيو الأول."},
                    "ar_levant": {"tag": "ملاحظة يوندونغ", "pitch": "بيوندونغ في مطاعم شواء كتير — اختار المطاعم المفحوصة تحت أو افحص القائمة أولاً."},
                    "id": {"tag": "Catatan Yeon-dong", "pitch": "Kawasan Yeon-dong ramai restoran BBQ — pilih restoran terverifikasi di bawah atau pindai menunya dulu."},
                    "ms": {"tag": "Nota Yeon-dong", "pitch": "Kawasan Yeon-dong banyak kedai BBQ — pilih restoran di bawah atau imbas menunya dahulu."},
                    "en": {"tag": "Yeon-dong Tip", "pitch": "Yeon-dong is packed with BBQ spots — stick to the vetted kitchens below or scan menus first."},
                    "ko": {"tag": "연동 방문 팁", "pitch": "연동은 흑돼지 구이집이 밀집한 상권입니다. 아래 검증 점포를 우선 이용하거나 동행 시 반찬을 확인하세요."},
                },
            },
        ),
        "curated_vendor_ids": ("rajmahal", "lamb_jeju", "badajanchi"),
        "heritage": {
            "source_url": "https://www.visitjeju.net",
            "localized": {
                "ko": {
                    "source_label": "출처: VisitJeju · 제주관광공사",
                    "highlights": (
                        {
                            "label": "화산 용암이 빚은 높이 10m 용머리 바위",
                            "text": "약 200만 년 전 화산 활동으로 굳은 용암이 파도와 바람에 깎여 용이 바다 위로 솟구치는 형상을 이룬 제주시 대표 해안 명소입니다.",
                        },
                        {
                            "label": "한라산 신령의 옥구슬 전설",
                            "text": "용궁의 사자가 한라산 신령의 옥구슬을 훔쳐 승천하려다 화살을 맞고 바위로 굳었다는 전설이 전해지며, 인근 용연 구름다리와 함께 산책 코스로 이어집니다.",
                        },
                        {
                            "label": "공항 10분 · 연동·탑동 식도락 거점",
                            "text": "제주국제공항과 차로 10분 거리라 입도 직후나 출국 전 들르기 좋고, 인근 연동(라지마할)과 탑동 해안(바다잔치)으로 바로 이동할 수 있습니다.",
                        },
                    ),
                },
                "en": {
                    "source_label": "Source: VisitJeju · Jeju Tourism Organization",
                    "highlights": (
                        {
                            "label": "10m Lava Rock Sculpted by Sea Winds",
                            "text": "Formed by volcanic eruptions roughly two million years ago and eroded by waves into a rising dragon head, Yongduam is Jeju City's classic coastal landmark.",
                        },
                        {
                            "label": "Legend of Mt. Hallasan's Jade Orb",
                            "text": "Local folklore tells of a dragon turned to stone while ascending with a sacred Hallasan jade orb; a short coastal walk connects it to the Yongyeon Suspension Bridge.",
                        },
                        {
                            "label": "10 Minutes from Jeju Airport",
                            "text": "Its proximity to the airport makes it effortless to combine with Yeon-dong's Rajmahal, Jeju's lamb dining, or Tapdong's coastal seafood before flights.",
                        },
                    ),
                },
                "ar": {
                    "source_label": "المصدر: VisitJeju · هيئة سياحة جيجو",
                    "highlights": (
                        {
                            "label": "صخرة بركانية بارتفاع ١٠ أمتار",
                            "text": "تشكّلت من الحمم البركانية قبل نحو مليوني عام ونحتتها الأمواج والرياح على هيئة رأس تنين يرتفع فوق البحر كأشهر معالم ساحل مدينة جيجو.",
                        },
                        {
                            "label": "أسطورة جوهرة جبل هالا وجسر يونغيون",
                            "text": "ترتبط الصخرة بأسطورة شعبية قديمة عن تنين تحجّر عند الساحل، ويتصل بها ممشى ساحلي قصير يؤدي إلى جسر يونغيون المعلّق.",
                        },
                        {
                            "label": "١٠ دقائق من المطار وقرب مطاعم يوندونغ",
                            "text": "قربها من مطار جيجو يجعلها مثالية للجمع مع مطاعم حي يوندونغ وتابدونغ الصديقة للمسلمين عند الوصول أو المغادرة.",
                        },
                    ),
                },
                "id": {
                    "source_label": "Sumber: VisitJeju · Organisasi Pariwisata Jeju",
                    "highlights": (
                        {
                            "label": "Batu Lava 10m Pahatan Ombak",
                            "text": "Terbentuk dari letusan gunung berapi sekitar dua juta tahun lalu lalu terkikis ombak menyerupai kepala naga di pesisir Kota Jeju.",
                        },
                        {
                            "label": "Legenda Permata Hallasan & Jembatan Yongyeon",
                            "text": "Cerita rakyat mengisahkan naga yang membatu saat naik ke langit; jalur pantai pendek menghubungkannya ke Jembatan Gantung Yongyeon.",
                        },
                        {
                            "label": "10 Menit dari Bandara Jeju",
                            "text": "Dekat dengan bandara sehingga praktis dipadukan dengan restoran ramah Muslim di Yeon-dong dan pesisir Tapdong.",
                        },
                    ),
                },
                "ms": {
                    "source_label": "Sumber: VisitJeju · Pertubuhan Pelancongan Jeju",
                    "highlights": (
                        {
                            "label": "Batu Lava 10m Ukiran Ombak",
                            "text": "Terbentuk daripada letusan gunung berapi jutaan tahun lalu dan terhakis ombak menyerupai kepala naga di pesisir Bandar Jeju.",
                        },
                        {
                            "label": "Legenda Permata Hallasan & Jambatan Yongyeon",
                            "text": "Kisah rakyat mengaitkannya dengan naga yang bertukar menjadi batu; laluan pesisir pendek menghubungkannya ke Jambatan Gantung Yongyeon.",
                        },
                        {
                            "label": "10 Minit dari Lapangan Terbang Jeju",
                            "text": "Berhampiran lapangan terbang dan mudah digabungkan dengan restoran mesra Muslim di Yeon-dong serta pesisir Tapdong.",
                        },
                    ),
                },
            },
        },
        "market_details": {
            "ko": {
                "address": "제주특별자치도 제주시 용두암길 15 (용담2동) · 연동 신제주 상권 인근",
                "hours": "상시 개방 (연중무휴 · 야간 조명 점등)",
                "parking_transit": "용두암 공영주차장 이용 · 제주국제공항 차 10분 / 버스 315·316·444번",
                "zones": "용두암 전망대 → 해안 산책로 → 용연 구름다리 → 탑동 해변공연장·연동 누웨마루거리",
                "muslim_note": "연동 번화가는 흑돼지 구이집이 많아 메뉴판 스캔을 권장합니다. 아래 WhereHalal 등재 식당(라지마할·제주 양고기·바다잔치)을 활용해 보세요.",
            },
            "en": {
                "address": "15 Yongduam-gil, Jeju-si (near Yeon-dong / Sinjeju)",
                "hours": "Open 24/7 year-round (lit at night)",
                "parking_transit": "Yongduam public lot · 10 min by car from Jeju Airport or Bus 315/316/444",
                "zones": "Yongduam overlook → Coastal walk → Yongyeon Bridge → Tapdong & Yeon-dong Nuwemaru St",
                "muslim_note": "Yeon-dong has many pork BBQ shops; use the WhereHalal-listed Rajmahal, Lamb Restaurant, or Badajanchi below.",
            },
            "ar": {
                "address": "15 Yongduam-gil، مدينة جيجو (قرب حي يوندونغ)",
                "hours": "مفتوح طوال اليوم يومياً (مع إضاءة ليلية)",
                "parking_transit": "موقف يونغدوام العام · ١٠ دقائق بالسيارة من مطار جيجو أو حافلات 315/316/444",
                "zones": "مطل يونغدوام ← الممشى الساحلي ← جسر يونغيون ← ساحة تابونغ وحي يوندونغ",
                "muslim_note": "تكثُر مطاعم الشواء في يوندونغ؛ اختر المطاعم المدرجة في WhereHalal أدناه أو افحص القائمة أولاً.",
            },
            "id": {
                "address": "15 Yongduam-gil, Kota Jeju (dekat Yeon-dong / Sinjeju)",
                "hours": "Buka 24 jam setiap hari (berlampu pada malam hari)",
                "parking_transit": "Parkir umum Yongduam · 10 menit dari Bandara Jeju atau Bus 315/316/444",
                "zones": "Anjungan Yongduam → Jalur pantai → Jembatan Yongyeon → Tapdong & Yeon-dong",
                "muslim_note": "Yeon-dong banyak kedai BBQ babi; prioritaskan Rajmahal, Lamb Restaurant, atau Badajanchi di bawah.",
            },
            "ms": {
                "address": "15 Yongduam-gil, Bandar Jeju (berhampiran Yeon-dong / Sinjeju)",
                "hours": "Dibuka 24 jam setiap hari (bercahaya waktu malam)",
                "parking_transit": "Parkir awam Yongduam · 10 minit dari Lapangan Terbang Jeju atau Bas 315/316/444",
                "zones": "Tinjauan Yongduam → Laluan pantai → Jambatan Yongyeon → Tapdong & Yeon-dong",
                "muslim_note": "Yeon-dong mempunyai banyak kedai BBQ babi; pilih Rajmahal, Lamb Restaurant atau Badajanchi di bawah.",
            },
        },
    },
) + EXTRA_CULTURE_SPOTS


_BOARD_HERO_FALLBACKS: dict[str, str] = {
    "dongmun_snack": "/assets/foods/bingtteok.webp",
    "sunok": "/assets/foods/sunok.webp",
    "olle_galchi": "/assets/foods/olle_galchi.webp",
}

_EXCLUDED_ACTIVE_EXPLORE_IDS = frozenset({"dongmun_snack"})

_VENDOR_GOOGLE_MAPS_QUERY_OVERRIDES: dict[str, str] = {
    "bagdad": "Bagdad Cafe Restaurant Jeju",
    "wardah": "Wardah Restaurant Jeju",
    "sunok": "순옥이네명가 제주시 도두항서길",
    "olle_galchi": "서귀포 매일올레시장 갈치조림",
    "dongmun_bingtteok": "제주 동문재래시장 빙떡",
    "dongmun_snack": "제주 동문재래시장",
}


def _build_google_maps_url(query: str) -> str:
    cleaned = " ".join(query.split()).strip()
    return f"https://www.google.com/maps/search/?api=1&query={quote_plus(cleaned)}"


def _get_vendor_google_maps_url(vendor_id: str, shop_name: str, area: str) -> str:
    if vendor_id in _VENDOR_GOOGLE_MAPS_QUERY_OVERRIDES:
        return _build_google_maps_url(_VENDOR_GOOGLE_MAPS_QUERY_OVERRIDES[vendor_id])
    clean_area = re.sub(r"\([^)]*\)", "", area or "").strip()
    query = f"{shop_name} {clean_area}".strip()
    if "제주" not in query and "서귀포" not in query and "Jeju" not in query:
        query = f"{query} Jeju"
    return _build_google_maps_url(query)


def _get_vendor_coords(vendor_id: str) -> tuple[float, float]:
    raw = CURATED_EXPLORE_VENDORS[vendor_id]
    if "lat" in raw and "lng" in raw:
        return float(raw["lat"]), float(raw["lng"])
    return EXISTING_VENDOR_COORDS[vendor_id]


def _get_vendor_hero_image(vendor_id: str) -> str:
    raw = CURATED_EXPLORE_VENDORS[vendor_id]
    for dish in raw.get("custom_dishes", ()):
        img = dish.get("image_url")
        if img:
            return str(img)
    board_id = raw.get("board_id")
    if board_id and board_id in _BOARD_HERO_FALLBACKS:
        return _BOARD_HERO_FALLBACKS[board_id]
    return "/assets/foods/uribong_bibimbap.webp"


def _compute_spot_vendor_matches() -> tuple[
    dict[str, list[tuple[float, str]]],
    dict[str, tuple[str, float]],
]:
    """Match every active vendor to cultural spots via Haversine distance.

    Each vendor matches every cultural spot within that spot's `radius_km`, and is
    guaranteed to match at least its nearest cultural spot so no DB entry is hidden.
    """
    by_spot: dict[str, list[tuple[float, str]]] = {sp["id"]: [] for sp in CULTURE_SPOTS}
    nearest_by_vendor: dict[str, tuple[str, float]] = {}

    for vid in CURATED_EXPLORE_VENDORS:
        if vid in _EXCLUDED_ACTIVE_EXPLORE_IDS:
            continue
        v_lat, v_lng = _get_vendor_coords(vid)
        dists: list[tuple[float, str, float]] = []
        for sp in CULTURE_SPOTS:
            geo = SPOT_GEO_METADATA[sp["id"]]
            d = haversine_km(geo["lat"], geo["lng"], v_lat, v_lng)
            dists.append((d, sp["id"], float(geo["radius_km"])))
        dists.sort(key=lambda item: item[0])
        nearest_d, nearest_sid, _ = dists[0]
        nearest_by_vendor[vid] = (nearest_sid, round(nearest_d, 1))
        for d, sid, rad in dists:
            if d <= rad or sid == nearest_sid:
                by_spot[sid].append((round(d, 1), vid))

    for sid in by_spot:
        by_spot[sid].sort(key=lambda item: (item[0], CURATED_EXPLORE_VENDORS[item[1]]["shop_name"]))
    return by_spot, nearest_by_vendor


def get_rafiq_extensions(target_lang: str = "ar_gulf") -> dict[str, Any]:
    """Return localized JCC shopping items, distance-matched cultural spots, and all vendors."""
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

    by_spot, nearest_by_vendor = _compute_spot_vendor_matches()
    spot_title_map = {
        sp["id"]: sp["localized"][target_lang]["title"] for sp in CULTURE_SPOTS
    }

    explore = []
    for spot in CULTURE_SPOTS:
        loc = spot["localized"][target_lang]
        geo = SPOT_GEO_METADATA[spot["id"]]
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
            _serialize_curated_vendor(vid, target_lang, distance_km=dist_km)
            for dist_km, vid in by_spot[spot["id"]]
        ]
        details_map = spot.get("market_details")
        details = _pick_localized(details_map, target_lang) if details_map else None
        heritage_raw = spot.get("heritage")
        heritage = None
        if heritage_raw:
            hloc = _pick_localized(heritage_raw["localized"], target_lang)
            if hloc:
                heritage = {
                    "source_label": hloc["source_label"],
                    "source_url": heritage_raw.get("source_url", ""),
                    "highlights": [
                        {"label": h["label"], "text": h["text"]}
                        for h in hloc.get("highlights", ())
                    ],
                }
        explore.append(
            {
                "id": spot["id"],
                "name_ko": spot["name_ko"],
                "bridge_tag": spot["bridge_tag"],
                "lat": geo["lat"],
                "lng": geo["lng"],
                "radius_km": geo["radius_km"],
                "image_url": geo["image_url"],
                "map_url": _build_google_maps_url(geo["google_maps_query"]),
                "title": loc["title"],
                "story": loc["story"],
                "tip": loc["tip"],
                "details": details,
                "heritage": heritage,
                "recommended_vendors": vendors,
                "curated_vendors": curated,
            }
        )

    all_vendors = []
    for vid in CURATED_EXPLORE_VENDORS:
        if vid in _EXCLUDED_ACTIVE_EXPLORE_IDS:
            continue
        nearest_sid, nearest_d = nearest_by_vendor[vid]
        item = _serialize_curated_vendor(
            vid,
            target_lang,
            nearest_spot_id=nearest_sid,
            nearest_spot_name=spot_title_map[nearest_sid],
            nearest_distance_km=nearest_d,
        )
        all_vendors.append(item)

    all_vendors.sort(
        key=lambda v: (
            0 if v["tier"] == "muslim_friendly" else 1,
            0 if v["prayer_room"] else 1,
            v["shop_name"],
        )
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
        "all_vendors": all_vendors,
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
        "area": "제주시 삼도2동 1-2 (동문시장 인근)",
        "hours": "매일 12:00~22:00",
        "tier": "muslim_friendly",
        "prayer_room": True,
        "reference_url": "https://www.wherehalal.com/outlets/jeju-asalam-restaurant",
        "localized": {
            "ko": {
                "tag": "무슬림 친화 · 기도실 보유",
                "reference_label": "출처: VisitJeju · WhereHalal(4.8/5) · HalalNavi 교차 확인",
                "pitch": "동문시장 도보권의 예멘·중동 요리 전문점. 무슬림 친화 메뉴와 매장 내 소규모 기도 공간을 갖추고 있습니다.",
            },
            "en": {
                "tag": "Muslim-Friendly · Prayer Space",
                "reference_label": "Ref: VisitJeju · WhereHalal (4.8/5) · HalalNavi",
                "pitch": "Yemeni & Middle Eastern kitchen within walking distance of Dongmun Market, with an in-house prayer corner.",
            },
            "ar": {
                "tag": "مطعم صديق للمسلمين · مصلى متوفر",
                "reference_label": "المرجع: VisitJeju · WhereHalal (4.8/5) · HalalNavi",
                "pitch": "مطعم عربي ويمني قريب من سوق دونغمون، يقدّم أطباقاً شرق أوسطية مع مساحة مخصصة للصلاة.",
            },
            "id": {
                "tag": "Ramah Muslim · Musala Tersedia",
                "reference_label": "Ref: VisitJeju · WhereHalal (4.8/5) · HalalNavi",
                "pitch": "Restoran masakan Yaman & Timur Tengah dekat Pasar Dongmun, dilengkapi ruang salat kecil.",
            },
            "ms": {
                "tag": "Mesra Muslim · Ruang Solat",
                "reference_label": "Rujukan: VisitJeju · WhereHalal (4.8/5) · HalalNavi",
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
                "image_url": "/assets/foods/asalam.webp",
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
    "dongmun_jerahon": {
        "vendor_id": "dongmun_jerahon",
        "board_id": None,
        "shop_name": "제라헌 본점",
        "area": "제주시 동문로 6-6 (동문시장 2번 게이트 30m)",
        "hours": "매일 08:30~20:00",
        "tier": "pork_free_candidate",
        "prayer_room": False,
        "reference_url": "https://map.naver.com/p/search/%EC%A0%9C%EB%9D%BC%ED%97%8C%20%EC%98%A4%EB%A9%94%EA%B8%B0%EB%96%A1%20%EB%8F%99%EB%AC%B8",
        "localized": {
            "ko": {
                "tag": "동문 2번 게이트 · 오메기떡",
                "reference_label": "라피끄 현장 메뉴 확인: 네이버 지도 · 돼지고기 미취급",
                "pitch": "동문시장 2번 게이트 진입 30m의 오메기떡 전문점. 돼지고기·맛술 메뉴가 없으며, 반죽에 우유를 사용하므로 유제품·견과 여부만 확인하세요.",
            },
            "en": {
                "tag": "Gate 2 · Omegi-tteok",
                "reference_label": "Rafiq Menu Check: Naver Map · Pork-Free Stall",
                "pitch": "30m inside Dongmun Gate 2. Dedicated Jeju omegi-tteok rice cake shop with no pork or cooking alcohol—note dairy milk is used in the dough.",
            },
            "ar": {
                "tag": "بوابة ٢ · حلوى أوميغي",
                "reference_label": "فحص قائمة رفيق: خريطة نافر · بدون لحم خنزير",
                "pitch": "متجر متخصص بحلوى أوميغي على بُعد ٣٠م من بوابة ٢. خالٍ من لحم الخنزير والكحول — يُستخدم الحليب في العجين.",
            },
            "id": {
                "tag": "Gate 2 · Omegi-tteok",
                "reference_label": "Cek Menu Rafiq: Naver Map · Bebas Babi",
                "pitch": "30m dari Gate 2 Dongmun. Spesialis kue omegi-tteok tanpa daging babi atau alkohol masak — adonan memakai susu.",
            },
            "ms": {
                "tag": "Gate 2 · Omegi-tteok",
                "reference_label": "Semakan Menu Rafiq: Naver Map · Bebas Babi",
                "pitch": "30m dari Gate 2 Dongmun. Kedai kuih omegi-tteok tanpa babi atau alkohol — adunan menggunakan susu.",
            },
        },
        "custom_dishes": (
            {
                "id": "jerahon_pat_omegi",
                "menu_name": "팥 오메기떡 (10개입)",
                "price": "12,000원",
                "standard_ko": "차조·쑥 반죽에 팥소와 통팥을 입힌 제주 전통 오메기떡",
                "traffic_light": "green",
                "image_url": "/assets/foods/dongmun_jerahon.webp",
                "food_intro": {
                    "ko": "제주 차조와 쑥을 빚어 달콤한 팥소를 채우고 통팥·흑임자 등을 입힌 동문시장 대표 오메기떡입니다.",
                    "en": "Chewy Jeju millet and mugwort rice cakes filled with sweet red bean paste and rolled in whole red beans.",
                    "ar": "حلوى أرز تقليدية من الدخن والشيح محشوة بمعجون الفاصوليا الحمراء الحلوة ومغطاة بحبوب الفاصوليا.",
                    "id": "Kue beras kenyal dari milet dan mugwort khas Jeju berisi pasta kacang merah manis.",
                    "ms": "Kuih pulut kenyal daripada sekoi dan mugwort Jeju berinti pes kacang merah manis.",
                },
                "localized_summary": {
                    "ko": "돼지고기·알코올 미사용 떡 메뉴 · 반죽에 우유가 들어가니 유제품 알레르기만 확인하세요.",
                    "en": "Pork-free & alcohol-free traditional rice cake — dough uses milk (check for dairy sensitivity).",
                    "ar": "حلوى تقليدية خالية من لحم الخنزير والكحول — تحتوي العجينة على الحليب.",
                    "id": "Bebas babi & alkohol — adonan memakai susu (perhatikan alergi susu).",
                    "ms": "Bebas babi & alkohol — adunan mengandungi susu.",
                },
            },
            {
                "id": "jerahon_peanut_omegi",
                "menu_name": "견과·우도땅콩 오메기떡 (10개입)",
                "price": "13,000원",
                "standard_ko": "우도 땅콩과 견과류를 고소하게 입힌 오메기떡",
                "traffic_light": "green",
                "image_url": None,
                "food_intro": {
                    "ko": "고소한 우도 땅콩과 견과류 토핑을 더해 씹는 식감이 풍부한 오메기떡 선물 세트입니다.",
                    "en": "Jeju omegi-tteok coated in roasted Udo island peanuts and crunchy nuts for extra nutty richness.",
                    "ar": "حلوى أوميغي مغطاة بفول سوداني جزيرة أودو والمكسرات المحمّصة لنكهة غنية ومقرمشة.",
                    "id": "Omegi-tteok dengan taburan kacang tanah pulau Udo dan kacang panggang yang gurih.",
                    "ms": "Omegi-tteok bersalut kacang tanah Pulau Udo dan kekacang rangup.",
                },
                "localized_summary": {
                    "ko": "돼지고기·맛술 미사용 · 땅콩·견과·우유 알레르기만 확인하세요.",
                    "en": "No pork or alcohol — check for nut and dairy allergens.",
                    "ar": "خالٍ من لحم الخنزير والكحول — انتبه لحساسية المكسرات والحليب.",
                    "id": "Tanpa babi & alkohol — perhatikan alergi kacang dan susu.",
                    "ms": "Tanpa babi & alkohol — semak alahan kacang dan susu.",
                },
            },
            {
                "id": "jerahon_cream",
                "menu_name": "제주 우유 크림떡 (8개입)",
                "price": "13,000원",
                "standard_ko": "부드러운 제주 우유 생크림을 채운 찹쌀 크림떡",
                "traffic_light": "yellow",
                "image_url": None,
                "food_intro": {
                    "ko": "쫀득한 찹쌀피 안에 부드러운 제주 우유 크림을 가득 채운 디저트 떡입니다.",
                    "en": "Soft glutinous rice cake filled with chilled Jeju milk cream.",
                    "ar": "حلوى أرز طرية محشوة بكريمة حليب جيجو الطازجة.",
                    "id": "Kue beras ketan lembut berisi krim susu segar Jeju.",
                    "ms": "Kuih pulut lembut berinti krim susu segar Jeju.",
                },
                "localized_summary": {
                    "ko": "육류 미사용 디저트 · 크림 내 젤라틴·유화제 첨가 여부만 3초 카드로 확인하세요.",
                    "en": "Meat-free dessert — confirm no gelatin in the cream filling if you follow a strict filter.",
                    "ar": "حلوى بلا لحم — تأكد سريعاً من خلوّ الكريمة من الجيلاتين عند التصفية الصارمة.",
                    "id": "Dessert tanpa daging — cek apakah krim bebas gelatin untuk filter ketat.",
                    "ms": "Pencuci mulut tanpa daging — sahkan krim bebas gelatin untuk penapis ketat.",
                },
            },
        ),
    },
    "dongmun_bingtteok": {
        "vendor_id": "dongmun_bingtteok",
        "board_id": None,
        "shop_name": "동문빙떡",
        "area": "동문재래시장 1번 게이트 호떡골목",
        "hours": "월~토 10:00~17:00 (일 휴무)",
        "tier": "pork_free_candidate",
        "prayer_room": False,
        "reference_url": "https://www.jejusori.net/news/articleView.html?idxno=423806",
        "localized": {
            "ko": {
                "tag": "동문 1번 게이트 · 제주 빙떡",
                "reference_label": "라피끄 현장 메뉴 확인: 동문시장 1번 게이트 · 메밀·무채 단일",
                "pitch": "메밀전병에 데친 무채를 말아내는 전통 빙떡 전문 좌판. 호떡골목 철판 기름과 무채 양념(액젓·맛술 여부)만 확인하세요.",
            },
            "en": {
                "tag": "Gate 1 · Jeju Bingtteok",
                "reference_label": "Rafiq Menu Check: Gate 1 Alley · Buckwheat & Radish Only",
                "pitch": "Classic Jeju buckwheat crepe rolled with seasoned radish strips in Gate 1 alley. Verify vegetable oil on the shared griddle.",
            },
            "ar": {
                "tag": "بوابة ١ · فطائر بينغ-توك",
                "reference_label": "فحص قائمة رفيق: بوابة ١ · حنطة سوداء وفجل فقط",
                "pitch": "كشك تقليدي لفطائر الحنطة السوداء المحشوة بشرائح الفجل المتبّل عند بوابة ١ — تحقّق فقط من الزيت النباتي على الصاج.",
            },
            "id": {
                "tag": "Gate 1 · Bingtteok Jeju",
                "reference_label": "Cek Menu Rafiq: Gang Gate 1 · Soba & Lobak Saja",
                "pitch": "Kios tradisional krep soba isi lobak putih di gang Gate 1. Cukup cek minyak nabati pada wajan.",
            },
            "ms": {
                "tag": "Gate 1 · Bingtteok Jeju",
                "reference_label": "Semakan Menu Rafiq: Lorong Gate 1 · Soba & Lobak",
                "pitch": "Gerai tradisi lempeng soba berinti lobak putih di lorong Gate 1. Sahkan minyak sayuran pada kuali.",
            },
        },
        "custom_dishes": (
            {
                "id": "dongmun_bingtteok_single",
                "menu_name": "제주 전통 빙떡 (1개)",
                "price": "약 1,200원",
                "standard_ko": "메밀 반죽 전병에 짭조름한 무채를 말아낸 제주 주전부리",
                "traffic_light": "yellow",
                "image_url": "/assets/foods/dongmun_bingtteok.webp",
                "food_intro": {
                    "ko": "얇게 부친 메밀전병 안에 소금·참기름·참깨로 무친 무채를 돌돌 말아낸 동문시장 대표 토속 간식입니다.",
                    "en": "Thin Jeju buckwheat crepe rolled around crunchy radish strips seasoned with salt, sesame oil, and toasted sesame.",
                    "ar": "فطيرة حنطة سوداء رقيقة ملفوفة حول شرائح الفجل الأبيض المتبّل بالملح وزيت السمسم.",
                    "id": "Krep soba tipis khas Jeju berisi lobak putih renyah berbumbu garam dan minyak wijen.",
                    "ms": "Lempeng soba nipis Jeju berinti lobak putih rangup berperisa garam dan minyak bijan.",
                },
                "localized_summary": {
                    "ko": "식물성 중심 간식 · 호떡골목 철판 식용유(돼지기름 미사용)와 무채 액젓 여부만 3초 카드로 확인하세요.",
                    "en": "Plant-based snack — use the 3-second card to confirm vegetable oil only and no fish sauce/mirin.",
                    "ar": "وجبة خفيفة نباتية — تحقّق ببطاقة ٣ ثوانٍ من استخدام الزيت النباتي فقط.",
                    "id": "Camilan nabati — pastikan minyak wajan nabati dan tanpa mirin dengan kartu 3 detik.",
                    "ms": "Snek berasaskan tumbuhan — sahkan minyak sayuran sahaja dengan kad 3 saat.",
                },
            },
        ),
    },
    "dongmun_woori": {
        "vendor_id": "dongmun_woori",
        "board_id": None,
        "shop_name": "동문시장 우리수산",
        "area": "제주시 동문로2길 10 1층 (동문시장 8번 게이트 안쪽)",
        "hours": "매일 10:00~22:00",
        "tier": "pork_free_candidate",
        "prayer_room": False,
        "reference_url": "https://map.naver.com/p/search/%EC%9A%B0%EB%A6%AC%EC%88%98%EC%82%B0%20%EB%8F%99%EB%AC%B8%EC%8B%9C%EC%9E%A5",
        "localized": {
            "ko": {
                "tag": "동문 8번 게이트 · 해산물·전복",
                "reference_label": "라피끄 현장 메뉴 확인: 네이버 지도 · 육류 메뉴 없음",
                "pitch": "8번 게이트 안쪽 해산물 전문점(2층 식사 가능). 전복죽·게우볶음밥·성게미역국·딱새우회 등 전 메뉴가 해산물 기반입니다.",
            },
            "en": {
                "tag": "Gate 8 · Seafood & Abalone",
                "reference_label": "Rafiq Menu Check: Naver Map · Seafood-Only Menu",
                "pitch": "Inside Dongmun Gate 8 with 2F seating. Serves abalone porridge, sea-urchin soup, and Jeju shrimp sashimi with no meat dishes on the menu.",
            },
            "ar": {
                "tag": "بوابة ٨ · مأكولات بحرية وأذن البحر",
                "reference_label": "فحص قائمة رفيق: خريطة نافر · قائمة بحرية فقط",
                "pitch": "داخل بوابة ٨ مع صالة طعام بالطابق الثاني. يقدّم عصيدة أذن البحر وحساء قنفذ البحر وساشيمي الروبيان بلا أطباق لحوم.",
            },
            "id": {
                "tag": "Gate 8 · Seafood & Abalon",
                "reference_label": "Cek Menu Rafiq: Naver Map · Khusus Seafood",
                "pitch": "Di dalam Gate 8 dengan ruang makan lantai 2. Menyajikan bubur abalon, sup bulu babi, dan sashimi udang tanpa menu daging.",
            },
            "ms": {
                "tag": "Gate 8 · Makanan Laut & Abalon",
                "reference_label": "Semakan Menu Rafiq: Naver Map · Menu Makanan Laut",
                "pitch": "Di dalam Gate 8 dengan ruang makan tingkat 2. Menghidangkan bubur abalon, sup landak laut dan sashimi udang tanpa menu daging.",
            },
        },
        "custom_dishes": (
            {
                "id": "woori_jeonbokjuk",
                "menu_name": "전복죽",
                "price": "10,000원",
                "standard_ko": "신선한 제주 전복과 내장을 끓여낸 영양죽",
                "traffic_light": "yellow",
                "image_url": "/assets/foods/dongmun_woori.webp",
                "food_intro": {
                    "ko": "동문시장 8번 게이트 수산 코너에서 바로 손질한 전복으로 끓여낸 담백하고 고소한 전복죽입니다.",
                    "en": "Creamy, savory rice porridge cooked with freshly prepped Jeju abalone right by Gate 8.",
                    "ar": "عصيدة أرز ناعمة ومغذية مطهوة بأذن البحر الطازج عند بوابة ٨.",
                    "id": "Bubur beras gurih lembut dengan abalon segar Jeju di dekat Gate 8.",
                    "ms": "Bubur nasi lembut dengan abalon segar Jeju berhampiran Gate 8.",
                },
                "localized_summary": {
                    "ko": "해산물 단일 메뉴 · 참기름 외 버터·맛술 첨가 여부만 3초 카드로 확인하세요.",
                    "en": "Seafood-only dish — verify no mirin or meat stock with the 3-second card.",
                    "ar": "طبق بحري فقط — تحقّق سريعاً من عدم إضافة الميرين أو مرق اللحم.",
                    "id": "Menu seafood murni — cukup cek tanpa mirin atau kaldu daging.",
                    "ms": "Menu makanan laut — sahkan tiada mirin atau stok daging.",
                },
            },
            {
                "id": "woori_gusal",
                "menu_name": "성게미역국",
                "price": "12,000원",
                "standard_ko": "제주 성게알과 미역을 맑게 끓인 해산물 국",
                "traffic_light": "yellow",
                "image_url": None,
                "food_intro": {
                    "ko": "달큰한 제주 성게알과 부드러운 미역을 맑게 끓여낸 바다 보양국입니다.",
                    "en": "Clear Jeju seaweed soup enriched with sweet local sea urchin.",
                    "ar": "حساء أعشاب البحر الصافي الغني بقنفذ البحر الطازج من جيجو.",
                    "id": "Sup rumput laut bening dengan bulu babi segar khas Jeju.",
                    "ms": "Sup rumpai laut jernih bersama landak laut segar Jeju.",
                },
                "localized_summary": {
                    "ko": "해산물 국물 · 소고기 다시다나 맛술 미사용 여부만 확인하세요.",
                    "en": "Seafood soup — confirm no beef seasoning or cooking alcohol.",
                    "ar": "مرق بحري — تأكد فقط من خلوّه من توابل اللحم أو كحول الطبخ.",
                    "id": "Sup laut — pastikan tanpa kaldu sapi bubuk atau mirin.",
                    "ms": "Sup laut — sahkan tiada perasa daging lembu atau mirin.",
                },
            },
            {
                "id": "woori_ttaksaeu",
                "menu_name": "딱새우회",
                "price": "15,000원~ (시가)",
                "standard_ko": "달콤하고 탱글한 제주 딱새우 활어회",
                "traffic_light": "yellow",
                "image_url": None,
                "food_intro": {
                    "ko": "제주 바다 특산 딱새우를 신선하게 손질해 내는 대표 해산물 회입니다(2층 식사 시 상차림 3,000원).",
                    "en": "Sweet, crisp Jeju red-banded lobster shrimp sashimi, prepped fresh to order.",
                    "ar": "ساشيمي روبيان جيجو الطازج ذو الطعم الحلو والملمس المقرمش.",
                    "id": "Sashimi udang khas Jeju yang manis dan renyah, disajikan segar.",
                    "ms": "Sashimi udang khas Jeju yang manis dan segar.",
                },
                "localized_summary": {
                    "ko": "생해산물 · 초장·간장의 맛술 여부와 2층 밑반찬(젓갈)만 확인하세요.",
                    "en": "Fresh raw seafood — check dipping sauce for mirin and side dishes on 2F.",
                    "ar": "مأكولات بحرية طازجة — تحقّق من صلصة التغميس (الميرين) والمقبلات الجانبية.",
                    "id": "Seafood segar — cek saus cocol (mirin) dan lauk pendamping di lantai 2.",
                    "ms": "Makanan laut segar — semak sos pencicah (mirin) dan lauk sampingan.",
                },
            },
        ),
    },
    "dongmun_chakan": {
        "vendor_id": "dongmun_chakan",
        "board_id": None,
        "shop_name": "착한제주고등어",
        "area": "제주시 동문로11길 5 (동문시장 도보 7~8분)",
        "hours": "화~일 09:00~20:00 (브레이크 14:30~16:30, 월 휴무)",
        "tier": "pork_free_candidate",
        "prayer_room": False,
        "reference_url": "https://map.naver.com/p/search/%EC%B0%A9%ED%95%9C%EC%A0%9C%EC%A3%BC%EA%B3%A0%EB%93%B1%EC%96%B4",
        "localized": {
            "ko": {
                "tag": "동문 도보권 · 생선구이·조림",
                "reference_label": "라피끄 현장 메뉴 확인: 네이버 지도 · 착한가격업소",
                "pitch": "고등어구이·갈치구이·갈치조림 등 생선 정식 전문점(돼지고기 메인 없음). 조림 양념 맛술과 국물 육수만 확인하세요.",
            },
            "en": {
                "tag": "Near Dongmun · Grilled Fish",
                "reference_label": "Rafiq Menu Check: Naver Map · Fish-Only Mains",
                "pitch": "7–8 min walk from Dongmun Market. Affordable Jeju mackerel and hairtail sets with no pork mains—verify braising sauce and soup stock.",
            },
            "ar": {
                "tag": "قرب دونغمون · أسماك مشوية",
                "reference_label": "فحص قائمة رفيق: خريطة نافر · أطباق أسماك فقط",
                "pitch": "على بُعد ٧–٨ دقائق مشياً من السوق. وجبات ماكريل وسمك السيف المشوي والمطهو بلا أطباق لحم خنزير — تحقّق فقط من الصلصة والمرق.",
            },
            "id": {
                "tag": "Dekat Dongmun · Ikan Panggang",
                "reference_label": "Cek Menu Rafiq: Naver Map · Menu Utama Ikan",
                "pitch": "7–8 menit jalan dari Pasar Dongmun. Paket ikan makarel dan layur panggang tanpa menu babi — cek saus semur dan kuah sup.",
            },
            "ms": {
                "tag": "Dekat Dongmun · Ikan Bakar",
                "reference_label": "Semakan Menu Rafiq: Naver Map · Menu Utama Ikan",
                "pitch": "7–8 minit jalan dari Pasar Dongmun. Set ikan kembung dan timah bakar tanpa menu babi — semak sos dan kuah sup.",
            },
        },
        "custom_dishes": (
            {
                "id": "chakan_godeungeo",
                "menu_name": "고등어구이정식",
                "price": "7,000원",
                "standard_ko": "노릇하게 구운 제주 고등어와 밥·국·밑반찬 정식",
                "traffic_light": "yellow",
                "image_url": "/assets/foods/dongmun_chakan.webp",
                "food_intro": {
                    "ko": "합리적인 가격에 바삭하게 구운 제주 고등어와 따뜻한 한식 반상을 즐길 수 있는 대표 메뉴입니다.",
                    "en": "Crisp grilled Jeju mackerel served with steamed rice, soup, and seasonal Korean side dishes at a local-friendly price.",
                    "ar": "سمك ماكريل جيجو المشوي المقرمش مع الأرز والحساء والمقبلات الكورية بسعر مناسب.",
                    "id": "Ikan makarel Jeju panggang renyah dengan nasi, sup, dan lauk rumahan dengan harga terjangkau.",
                    "ms": "Ikan kembung Jeju bakar rangup bersama nasi, sup dan lauk tempatan pada harga berpatutan.",
                },
                "localized_summary": {
                    "ko": "생선구이 정식 · 함께 나오는 국·반찬에 고기 육수나 돼지고기가 없는지 3초 카드로 확인하세요.",
                    "en": "Grilled fish set — use the 3-second card to confirm meat-free soup stock and sides.",
                    "ar": "وجبة سمك مشوي — تحقّق ببطاقة ٣ ثوانٍ من خلوّ الحساء والمقبلات من مرق اللحوم.",
                    "id": "Paket ikan panggang — pastikan sup dan lauk bebas kaldu daging dengan kartu 3 detik.",
                    "ms": "Set ikan bakar — sahkan sup dan lauk bebas stok daging dengan kad 3 saat.",
                },
            },
            {
                "id": "chakan_galchi_gui",
                "menu_name": "갈치구이정식",
                "price": "11,000원",
                "standard_ko": "담백한 제주 은갈치 소금구이 정식",
                "traffic_light": "yellow",
                "image_url": None,
                "food_intro": {
                    "ko": "양념 없이 소금 간으로 담백하게 구워낸 제주 갈치구이 정식으로, 조림보다 맛술 부담이 적습니다.",
                    "en": "Lightly salted grilled Jeju hairtail set—a cleaner pick than braised fish if avoiding mirin.",
                    "ar": "سمك السيف الفضي المشوي بالملح فقط — خيار أنقى وأخف من المطهو بالصلصة.",
                    "id": "Ikan layur Jeju panggang garam ringan — pilihan lebih bersih dibanding versi semur bersaus.",
                    "ms": "Ikan timah perak Jeju bakar bergaram ringan — pilihan lebih bersih berbanding masak sos.",
                },
                "localized_summary": {
                    "ko": "소금구이 생선 · 불판 교차 여부와 국물 육수만 가볍게 확인하세요.",
                    "en": "Salt-grilled fish — confirm clean grill and seafood/veggie soup stock.",
                    "ar": "سمك مشوي بالملح — تحقّق فقط من نظافة الشواية وخلوّ المرق من اللحوم.",
                    "id": "Ikan panggang garam — cek kebersihan panggangan dan kuah sup.",
                    "ms": "Ikan bakar garam — semak pemanggang dan kuah sup sahaja.",
                },
            },
            {
                "id": "chakan_galchi_jorim",
                "menu_name": "갈치조림정식",
                "price": "13,000원",
                "standard_ko": "매콤달콤한 양념에 무와 함께 졸인 갈치조림",
                "traffic_light": "yellow",
                "image_url": None,
                "food_intro": {
                    "ko": "부드러운 갈치와 무를 매콤한 고춧가루 양념에 자작하게 졸여낸 제주 향토 밥도둑 메뉴입니다.",
                    "en": "Jeju hairtail braised with sweet white radish in a spicy-savory red chili sauce.",
                    "ar": "سمك السيف المطهو ببطء مع الفجل الأبيض في صلصة فلفل أحمر غنية.",
                    "id": "Ikan layur Jeju dimasak bersama lobak manis dalam saus cabai merah gurih.",
                    "ms": "Ikan timah perak Jeju direneh bersama lobak putih dalam sos cili merah.",
                },
                "localized_summary": {
                    "ko": "조림 양념 · 맛술(미림)·청주 사용 여부를 반드시 3초 카드로 확인하세요.",
                    "en": "Braised dish — always check whether mirin or cooking wine is used in the sauce.",
                    "ar": "طبق مطهو بصلصة — تأكد دائماً من عدم استخدام الميرين أو كحول الطبخ في الصلصة.",
                    "id": "Masakan berkuah saus — selalu cek apakah saus memakai mirin/alkohol masak.",
                    "ms": "Masakan bersos — sentiasa semak sama ada sos mengandungi mirin atau alkohol masak.",
                },
            },
        ),
    },
    "dongmun_gyulmedal": {
        "vendor_id": "dongmun_gyulmedal",
        "board_id": None,
        "shop_name": "귤메달",
        "area": "제주시 탑동로 17 1층 (동문시장 도보 10분)",
        "hours": "매일 10:00~19:00",
        "tier": "pork_free_candidate",
        "prayer_room": False,
        "reference_url": "https://gyulmedal.com/gyulmedal_house",
        "localized": {
            "ko": {
                "tag": "동문 도보권 · 100% 감귤 주스",
                "reference_label": "라피끄 현장 메뉴 확인: 네이버 지도 · 공식 메뉴",
                "pitch": "제주 시트러스 100% 착즙 주스와 무설탕 감귤 스무디 전문점. 돼지고기·알코올이 전혀 없는 안전한 휴식처입니다.",
            },
            "en": {
                "tag": "Near Dongmun · 100% Citrus Juice",
                "reference_label": "Rafiq Menu Check: Naver Map · Official Menu",
                "pitch": "10 min walk toward Tapdong. 100% cold-pressed Jeju citrus juices and smoothies—completely pork-free and alcohol-free.",
            },
            "ar": {
                "tag": "قرب دونغمون · عصير حمضيات ١٠٠٪",
                "reference_label": "فحص قائمة رفيق: خريطة نافر · القائمة الرسمية",
                "pitch": "متجر عصائر حمضيات جيجو الطازجة ١٠٠٪ والسموذي — خالٍ تماماً من اللحوم والكحول ومثالي للاستراحة.",
            },
            "id": {
                "tag": "Dekat Dongmun · Jus Jeruk 100%",
                "reference_label": "Cek Menu Rafiq: Naver Map · Menu Resmi",
                "pitch": "Spesialis jus jeruk Jeju peras murni 100% dan smoothie — sepenuhnya bebas babi dan alkohol.",
            },
            "ms": {
                "tag": "Dekat Dongmun · Jus Limau 100%",
                "reference_label": "Semakan Menu Rafiq: Naver Map · Menu Rasmi",
                "pitch": "Pakar jus limau perahan tulen 100% Jeju dan smoothie — bebas babi dan alkohol sepenuhnya.",
            },
        },
        "custom_dishes": (
            {
                "id": "gyulmedal_juice",
                "menu_name": "시트러스 100% 착즙 주스",
                "price": "7,000원",
                "standard_ko": "제주 감귤·한라봉·천혜향 등 품종별 100% 생착즙 주스",
                "traffic_light": "green",
                "image_url": "/assets/foods/dongmun_gyulmedal.webp",
                "food_intro": {
                    "ko": "제주에서 자란 다양한 시트러스 품종 중 원하는 맛을 골라 마시는 100% 착즙 주스입니다.",
                    "en": "Choose your favorite Jeju citrus cultivar pressed 100% fresh with no added pork or alcohol.",
                    "ar": "عصير حمضيات جيجو طازج ١٠٠٪ من الأصناف الموسمية المختارة من دون أي إضافات غير مناسبة.",
                    "id": "Jus peras murni 100% dari berbagai varietas jeruk musiman Jeju.",
                    "ms": "Jus perahan segar 100% daripada pelbagai varieti limau bermusim Jeju.",
                },
                "localized_summary": {
                    "ko": "100% 과일 착즙 · 모든 식단 필터에서 안심하고 마실 수 있습니다.",
                    "en": "100% pure fruit juice — suitable across all dietary strictness levels.",
                    "ar": "عصير فواكه طبيعي ١٠٠٪ — مناسب لجميع مستويات التصفية الغذائية.",
                    "id": "Jus buah murni 100% — aman untuk semua tingkat filter.",
                    "ms": "Jus buah tulen 100% — sesuai untuk semua tahap penapis.",
                },
            },
            {
                "id": "gyulmedal_sampler",
                "menu_name": "시트러스 주스 샘플러 (3종)",
                "price": "12,000원",
                "standard_ko": "제주 감귤 품종 3가지를 비교 시음하는 샘플러",
                "traffic_light": "green",
                "image_url": None,
                "food_intro": {
                    "ko": "한라봉·천혜향·레드향 등 제철 제주 시트러스 주스 3종을 한 번에 비교해 맛보는 인기 메뉴입니다.",
                    "en": "Tasting flight of three seasonal Jeju citrus juices side by side.",
                    "ar": "مجموعة تذوّق لثلاثة أنواع مختلفة من عصائر حمضيات جيجو الموسمية.",
                    "id": "Paket cicip 3 jenis jus jeruk musiman Jeju sekaligus.",
                    "ms": "Set rasa 3 jenis jus limau bermusim Jeju sekali gus.",
                },
                "localized_summary": {
                    "ko": "100% 식물성 과일 주스 · 젤리·디저트류 추가 시에만 젤라틴 여부를 확인하세요.",
                    "en": "100% plant-based juices — only check for gelatin if adding jelly desserts.",
                    "ar": "عصائر نباتية ١٠٠٪ — تحقّق من الجيلاتين فقط عند طلب حلويات الجيلي.",
                    "id": "100% nabati — cek gelatin hanya jika memesan camilan jeli.",
                    "ms": "100% berasaskan tumbuhan — semak gelatin hanya jika menambah pencuci mulut jeli.",
                },
            },
        ),
    },
    "olle_halmeoni": {
        "vendor_id": "olle_halmeoni",
        "board_id": None,
        "shop_name": "할머니떡집 오메기떡",
        "area": "서귀포시 중앙로42번길 24 (올레시장 1번 출입구 안쪽)",
        "hours": "매일 08:00~21:00 (화요일 판매 품목 확인 권장)",
        "tier": "pork_free_candidate",
        "prayer_room": False,
        "reference_url": "https://m.place.naver.com/place/13511954",
        "localized": {
            "ko": {
                "tag": "올레 1번 출구 · 오메기떡·감귤모찌",
                "reference_label": "라피끄 현장 메뉴 확인: 네이버 지도 · 육류 미취급",
                "pitch": "올레시장 1번 출입구 바로 안쪽의 인기 오메기떡·감귤모찌 전문점. 육류·돼지고기를 취급하지 않으며, 유제품·젤라틴 여부만 확인하세요.",
            },
            "en": {
                "tag": "Gate 1 · Omegi-tteok & Mochi",
                "reference_label": "Rafiq Menu Check: Naver Map · Meat-Free Shop",
                "pitch": "Just inside Olle Market Gate 1. Beloved for Jeju omegi-tteok and tangerine mochi—no meat on the menu.",
            },
            "ar": {
                "tag": "مدخل ١ · أوميغي وموتشي اليوسفي",
                "reference_label": "فحص قائمة رفيق: خريطة نافر · بلا لحوم",
                "pitch": "داخل مدخل ١ مباشرة في سوق أولي. يشتهر بحلوى أوميغي وموتشي اليوسفي من دون أي لحوم.",
            },
            "id": {
                "tag": "Gate 1 · Omegi-tteok & Mochi",
                "reference_label": "Cek Menu Rafiq: Naver Map · Tanpa Daging",
                "pitch": "Tepat di dalam Gate 1 Pasar Olle. Terkenal dengan omegi-tteok dan mochi jeruk Jeju tanpa menu daging.",
            },
            "ms": {
                "tag": "Gate 1 · Omegi-tteok & Mochi",
                "reference_label": "Semakan Menu Rafiq: Naver Map · Tanpa Daging",
                "pitch": "Di dalam Gate 1 Pasar Olle. Terkenal dengan omegi-tteok dan mochi limau Jeju tanpa daging.",
            },
        },
        "custom_dishes": (
            {
                "id": "halmeoni_omegi6",
                "menu_name": "오메기떡 6개 (통팥+콩고물)",
                "price": "5,000원",
                "standard_ko": "차조 익반죽에 팥소를 넣고 통팥·콩고물을 묻힌 오메기떡",
                "traffic_light": "green",
                "image_url": "/assets/foods/olle_halmeoni.webp",
                "food_intro": {
                    "ko": "서귀포 매일올레시장 1번 출입구 명물로 꼽히는 쫀득한 차조 오메기떡 6개 세트입니다.",
                    "en": "Six chewy Jeju millet rice cakes filled with sweet red bean paste and dusted with red beans or roasted soy powder.",
                    "ar": "٦ قطع من حلوى أوميغي التقليدية بحشوة الفاصوليا الحمراء وتغطية الفاصوليا أو مسحوق الصويا.",
                    "id": "6 potong omegi-tteok kenyal khas Jeju berisi pasta kacang merah dengan balutan kacang merah & bubuk kedelai.",
                    "ms": "6 ketul omegi-tteok kenyal Jeju berinti pes kacang merah bersalut kacang merah & serbuk soya.",
                },
                "localized_summary": {
                    "ko": "육류·알코올 미사용 전통 떡 · 우유·버터·젤라틴 첨가 여부만 가볍게 확인하세요.",
                    "en": "Meat-free & alcohol-free rice cake — simply confirm no dairy/gelatin if needed.",
                    "ar": "حلوى تقليدية خالية من اللحوم والكحول — تأكد فقط من عدم إضافة الجيلاتين.",
                    "id": "Bebas daging & alkohol — cukup konfirmasi tanpa gelatin bila perlu.",
                    "ms": "Bebas daging & alkohol — sahkan tanpa gelatin jika perlu.",
                },
            },
            {
                "id": "halmeoni_mochi",
                "menu_name": "감귤모찌 (1팩)",
                "price": "5,000원",
                "standard_ko": "신선한 제주 감귤을 통째로 넣은 찹쌀 과일모찌",
                "traffic_light": "green",
                "image_url": None,
                "food_intro": {
                    "ko": "달콤한 팥앙금과 상큼한 제주 감귤을 얇은 찹쌀피로 감싼 인기 시장 디저트입니다.",
                    "en": "Juicy whole Jeju tangerine wrapped in sweet red bean paste and delicate glutinous rice mochi.",
                    "ar": "ثمرة يوسفي جيجو كاملة مغلّفة بمعجون الفاصوليا الحلوة وعجينة الأرز الطرية.",
                    "id": "Jeruk Jeju utuh segar dibalut pasta kacang merah manis dan kulit mochi lembut.",
                    "ms": "Limau Jeju segar sebiji dibalut pes kacang merah manis dan kulit mochi lembut.",
                },
                "localized_summary": {
                    "ko": "과일·찹쌀 디저트 · 육류 원재료가 없는 안전한 간식 후보입니다.",
                    "en": "Fruit & rice-cake dessert with no meat ingredients.",
                    "ar": "حلوى فواكه وأرز من دون أي مكونات لحم.",
                    "id": "Dessert buah & beras ketan tanpa bahan daging.",
                    "ms": "Pencuci mulut buah & pulut tanpa bahan daging.",
                },
            },
        ),
    },
    "olle_guksu": {
        "vendor_id": "olle_guksu",
        "board_id": None,
        "shop_name": "서귀포 국수마을",
        "area": "서귀포시 중앙로 41 (올레시장 2번 출구 밖 도보 1~2분)",
        "hours": "07:00~15:00 (라스트오더 14:30, 화 휴무)",
        "tier": "pork_free_candidate",
        "prayer_room": False,
        "reference_url": "https://m.place.naver.com/place/1176535831",
        "localized": {
            "ko": {
                "tag": "올레 2번 출구 · 보말 2종 단일",
                "reference_label": "라피끄 현장 메뉴 확인: 네이버 지도 · 고기 메뉴 없음",
                "pitch": "보말칼국수·보말전복죽 단 2가지 해산물 메뉴만 파는 아침·점심 전문점. 돼지고기 메뉴가 없어 교차오염 부담이 적습니다.",
            },
            "en": {
                "tag": "Gate 2 · Bomal Seafood Only",
                "reference_label": "Rafiq Menu Check: Naver Map · 2 Seafood Dishes Only",
                "pitch": "1–2 min outside Gate 2. Serves only two dishes—bomal sea-snail noodles and abalone porridge—with zero meat items on the menu.",
            },
            "ar": {
                "tag": "مدخل ٢ · نودلز بومال البحرية فقط",
                "reference_label": "فحص قائمة رفيق: خريطة نافر · طبقان بحريان فقط",
                "pitch": "على بُعد دقيقتين من مدخل ٢. يقدّم طبقين بحريين فقط (نودلز بومال وعصيدة أذن البحر) من دون أي لحوم في القائمة.",
            },
            "id": {
                "tag": "Gate 2 · Khusus Seafood Bomal",
                "reference_label": "Cek Menu Rafiq: Naver Map · Hanya 2 Menu Seafood",
                "pitch": "1–2 menit dari Gate 2. Hanya menjual 2 menu seafood (mi bomal & bubur abalon bomal) tanpa menu daging sama sekali.",
            },
            "ms": {
                "tag": "Gate 2 · Makanan Laut Bomal Sahaja",
                "reference_label": "Semakan Menu Rafiq: Naver Map · 2 Menu Laut Sahaja",
                "pitch": "1–2 minit dari Gate 2. Hanya menghidangkan mi bomal & bubur abalon bomal tanpa sebarang menu daging.",
            },
        },
        "custom_dishes": (
            {
                "id": "olle_guksu_bomal",
                "menu_name": "보말칼국수",
                "price": "12,000원",
                "standard_ko": "제주 보말과 미역을 넣은 맑은 해산물 칼국수",
                "traffic_light": "yellow",
                "image_url": "/assets/foods/olle_guksu.webp",
                "food_intro": {
                    "ko": "국산 보말과 미역으로 깔끔하게 끓여낸 서귀포 현지인 아침·점심 인기 칼국수입니다.",
                    "en": "Clean, savory hand-cut noodle soup with Jeju sea snails (bomal) and seaweed—a morning favorite near Olle Market.",
                    "ar": "نودلز عريضة في مرق بحري نقي مع حلزون البحر «بومال» وأعشاب البحر الطازجة.",
                    "id": "Mi potong tangan dalam kuah bening gurih dengan siput laut bomal dan rumput laut lokal.",
                    "ms": "Mi hiris tangan dalam sup jernih bersama siput laut bomal dan rumpai laut Jeju.",
                },
                "localized_summary": {
                    "ko": "고기 메뉴 없는 매장 · 육수 베이스(돼지·사골 미사용)와 김치 액젓만 3초 카드로 확인하세요.",
                    "en": "Meat-free menu shop — verify pure seafood broth and no mirin with the 3-second card.",
                    "ar": "مطعم بلا أطباق لحوم — تحقّق ببطاقة ٣ ثوانٍ من نقاء المرق البحري.",
                    "id": "Kedai tanpa menu daging — pastikan kaldu murni seafood tanpa mirin.",
                    "ms": "Kedai tanpa menu daging — sahkan kuah makanan laut tulen tanpa mirin.",
                },
            },
            {
                "id": "olle_guksu_juk",
                "menu_name": "보말전복죽",
                "price": "15,000원",
                "standard_ko": "보말과 전복 내장을 넣어 진하게 끓인 바다 영양죽",
                "traffic_light": "yellow",
                "image_url": None,
                "food_intro": {
                    "ko": "제주 보말과 전복 내장을 듬뿍 넣어 고소하고 부드럽게 속을 채워주는 한 그릇입니다.",
                    "en": "Rich, comforting rice porridge simmered with Jeju sea snails and fresh abalone.",
                    "ar": "عصيدة أرز غنية ودافئة مطهوة بحلزون البحر بومال وأذن البحر الطازج.",
                    "id": "Bubur nasi hangat dan kaya rasa dengan siput laut bomal dan abalon segar.",
                    "ms": "Bubur nasi hangat berlemak dengan siput laut bomal dan abalon segar.",
                },
                "localized_summary": {
                    "ko": "해산물 영양죽 · 맛술·고기 육수 미사용 여부만 확인하면 안심 후보입니다.",
                    "en": "Seafood porridge — confirm seafood-only stock and no cooking alcohol.",
                    "ar": "عصيدة بحرية — تحقّق فقط من خلوّ المرق من اللحوم وكحول الطبخ.",
                    "id": "Bubur seafood — cukup pastikan tanpa kaldu daging dan mirin.",
                    "ms": "Bubur makanan laut — sahkan tiada stok daging atau mirin.",
                },
            },
        ),
    },
    "olle_woojung": {
        "vendor_id": "olle_woojung",
        "board_id": None,
        "shop_name": "우정회센타 2호점",
        "area": "서귀포시 중앙로54번길 38 (올레시장 4번 출구 공영주차장 맞은편)",
        "hours": "매일 11:30~21:50",
        "tier": "pork_free_candidate",
        "prayer_room": False,
        "reference_url": "https://m.place.naver.com/place/36631530",
        "localized": {
            "ko": {
                "tag": "올레 4번 출구 · 활어회·꽁치김밥",
                "reference_label": "라피끄 현장 메뉴 확인: 네이버 지도 35종 돼지고기 없음 · VisitJeju",
                "pitch": "올레시장 공영주차장 맞은편의 원조 꽁치김밥·활어회 전문점. 등록 메뉴 35종에 돼지고기가 없으며 초장·매운탕 맛술만 확인하세요.",
            },
            "en": {
                "tag": "Gate 4 · Sashimi & Saury Kimbap",
                "reference_label": "Rafiq Menu Check: Naver Map (35 Seafood Items, 0 Pork) · VisitJeju",
                "pitch": "Across from Olle Market's parking building. Famous for whole-saury kimbap and Jeju sashimi with zero pork across 35 menu items.",
            },
            "ar": {
                "tag": "مدخل ٤ · ساشيمي وكيمباب السمك",
                "reference_label": "فحص قائمة رفيق: ٣٥ صنفاً بحرياً بلا لحم خنزير · VisitJeju",
                "pitch": "مقابل مبنى مواقف سوق أولي. يشتهر بكيمباب سمك السوري وساشيمي جيجو الطازج مع عدم وجود أي لحم خنزير في القائمة.",
            },
            "id": {
                "tag": "Gate 4 · Sashimi & Kimbap Ikan",
                "reference_label": "Cek Menu Rafiq: 35 Menu Seafood, 0 Babi · VisitJeju",
                "pitch": "Di seberang gedung parkir Pasar Olle. Terkenal dengan kimbap ikan sauri utuh dan sashimi Jeju tanpa menu babi.",
            },
            "ms": {
                "tag": "Gate 4 · Sashimi & Kimbap Ikan",
                "reference_label": "Semakan Menu Rafiq: 35 Menu Laut, 0 Babi · VisitJeju",
                "pitch": "Bertentangan bangunan parkir Pasar Olle. Terkenal dengan kimbap ikan sauri dan sashimi Jeju tanpa menu babi.",
            },
        },
        "custom_dishes": (
            {
                "id": "woojung_ttaksaeu",
                "menu_name": "딱새우회 (15미)",
                "price": "20,000원",
                "standard_ko": "신선한 제주 딱새우 활어회 포장·식사",
                "traffic_light": "yellow",
                "image_url": "/assets/foods/olle_woojung.webp",
                "food_intro": {
                    "ko": "달큰하고 탱글한 제주 딱새우 15미를 신선하게 손질해 내는 올레시장 대표 회 메뉴입니다.",
                    "en": "15 pieces of sweet, chilled Jeju red-banded shrimp sashimi prepped fresh at Gate 4.",
                    "ar": "١٥ قطعة من ساشيمي روبيان جيجو الطازج الحلو عند مدخل ٤.",
                    "id": "15 potong sashimi udang khas Jeju yang manis dan segar di Gate 4.",
                    "ms": "15 keping sashimi udang segar Jeju di Gate 4.",
                },
                "localized_summary": {
                    "ko": "생해산물 메뉴 · 초장·간장에 맛술 첨가 여부만 3초 카드로 확인하세요.",
                    "en": "Fresh seafood — verify dipping sauces are mirin-free with the 3-second card.",
                    "ar": "مأكولات بحرية طازجة — تحقّق فقط من خلوّ الصلصة من الميرين.",
                    "id": "Seafood segar — cek saus cocol bebas mirin dengan kartu 3 detik.",
                    "ms": "Makanan laut segar — sahkan sos pencicah bebas mirin.",
                },
            },
            {
                "id": "woojung_mackerel",
                "menu_name": "고등어회 / 갈치회",
                "price": "25,000원 / 30,000원",
                "standard_ko": "제주 바다 제철 고등어·은갈치 활어회",
                "traffic_light": "yellow",
                "image_url": None,
                "food_intro": {
                    "ko": "제주에서만 신선하게 맛볼 수 있는 고소한 고등어회와 은빛 갈치회입니다.",
                    "en": "Island-exclusive fresh Jeju mackerel and silver hairtail sashimi.",
                    "ar": "ساشيمي سمك الماكريل وسمك السيف الفضي الطازج الخاص بجزيرة جيجو.",
                    "id": "Sashimi ikan makarel dan ikan layur perak segar khas Pulau Jeju.",
                    "ms": "Sashimi ikan kembung dan ikan timah perak segar khas Pulau Jeju.",
                },
                "localized_summary": {
                    "ko": "돼지고기 없는 횟집 · 매운탕·소스류 맛술 및 육수 여부만 확인하세요.",
                    "en": "Pork-free sashimi shop — check sauces and fish-stew seasoning if ordering extras.",
                    "ar": "متجر ساشيمي بلا لحم خنزير — تحقّق فقط من الصلصات وتتبيلة الحساء.",
                    "id": "Kedai sashimi bebas babi — cek saus dan bumbu sup ikan jika memesan tambahan.",
                    "ms": "Kedai sashimi bebas babi — semak sos dan perasa sup ikan jika menambah pesanan.",
                },
            },
            {
                "id": "woojung_kkongchi",
                "menu_name": "원조 꽁치김밥",
                "price": "5,000원",
                "standard_ko": "구운 꽁치 한 마리와 깻잎을 통째로 말아낸 올레시장 명물 김밥",
                "traffic_light": "yellow",
                "image_url": None,
                "food_intro": {
                    "ko": "햄이나 고기 대신 고소하게 구운 꽁치 한 마리와 깻잎을 말아낸 서귀포 매일올레시장 대표 별미입니다.",
                    "en": "Seogwipo Olle Market's signature kimbap rolled with a whole grilled Pacific saury and perilla leaf—no ham.",
                    "ar": "كيمباب سوق أولي الشهير المحشو بسمكة سوري مشوية كاملة وورق البيريلا من دون أي لحوم.",
                    "id": "Kimbap ikon Pasar Olle berisi satu ekor ikan sauri panggang utuh dan daun perila tanpa ham.",
                    "ms": "Kimbap ikonik Pasar Olle berinti seekor ikan sauri bakar dan daun perila tanpa ham.",
                },
                "localized_summary": {
                    "ko": "햄 없는 생선 김밥 · 꽁치 굽는 기름과 양념 맛술 여부만 확인하세요.",
                    "en": "Ham-free fish kimbap — verify grilling oil and seasoning have no mirin.",
                    "ar": "كيمباب سمك بلا لحم — تحقّق من زيت الشواء وخلوّ التتبيلة من الميرين.",
                    "id": "Kimbap ikan tanpa ham — cek minyak panggang dan bumbu tanpa mirin.",
                    "ms": "Kimbap ikan tanpa ham — sahkan minyak panggang dan perasa bebas mirin.",
                },
            },
        ),
    },
    "olle_hoseong": {
        "vendor_id": "olle_hoseong",
        "board_id": None,
        "shop_name": "호성이네한라봉",
        "area": "서귀포시 중앙로48번길 14-1 (올레시장 3번 출입구 바로 앞)",
        "hours": "매일 09:00~21:00",
        "tier": "pork_free_candidate",
        "prayer_room": False,
        "reference_url": "https://m.place.naver.com/place/1192423913",
        "localized": {
            "ko": {
                "tag": "올레 3번 출구 · 제주 생과일",
                "reference_label": "라피끄 현장 메뉴 확인: 네이버 지도 · 비가공 제주 만감류",
                "pitch": "올레시장 3번 출구 바로 앞 감귤·한라봉 전문점. 시식 후 고를 수 있는 비가공 생과일이며, 같은 매장 건어물·젓갈과 분리 포장을 요청하세요.",
            },
            "en": {
                "tag": "Gate 3 · Fresh Jeju Citrus",
                "reference_label": "Rafiq Menu Check: Naver Map · Unprocessed Fresh Fruit",
                "pitch": "Right outside Olle Gate 3. Taste-and-buy fresh Hallabong, Cheonhyehyang, and Redhyang citrus—ask for separate packing from dried fish.",
            },
            "ar": {
                "tag": "مدخل ٣ · حمضيات جيجو الطازجة",
                "reference_label": "فحص قائمة رفيق: خريطة نافر · فواكه طازجة طبيعية",
                "pitch": "أمام مدخل ٣ مباشرة. فواكه هالابونغ وحمضيات جيجو الطازجة غير المصنّعة — اطلب تغليفها منفصلة عن الأسماك المجففة.",
            },
            "id": {
                "tag": "Gate 3 · Jeruk Segar Jeju",
                "reference_label": "Cek Menu Rafiq: Naver Map · Buah Segar Alami",
                "pitch": "Tepat di depan Gate 3. Buah segar Hallabong dan jeruk Jeju tanpa olahan — minta kemasan terpisah dari ikan kering.",
            },
            "ms": {
                "tag": "Gate 3 · Limau Segar Jeju",
                "reference_label": "Semakan Menu Rafiq: Naver Map · Buah Segar Asli",
                "pitch": "Di hadapan Gate 3. Buah segar Hallabong dan limau Jeju tanpa proses — minta bungkusan berasingan daripada ikan kering.",
            },
        },
        "custom_dishes": (
            {
                "id": "hoseong_citrus",
                "menu_name": "제주 한라봉·천혜향·레드향 (제철 생과일)",
                "price": "시세 (10,000원~)",
                "standard_ko": "현장 시식 후 구매하는 제주 제철 만감류 생과일",
                "traffic_light": "green",
                "image_url": "/assets/foods/olle_hoseong.webp",
                "food_intro": {
                    "ko": "서귀포 따뜻한 햇살을 받고 자란 한라봉·천혜향·레드향·카라향을 직접 시식해 보고 고를 수 있습니다.",
                    "en": "Sun-ripened Seogwipo citrus varieties—Hallabong, Cheonhyehyang, Redhyang—available to sample before buying.",
                    "ar": "أجود حمضيات سيوغويبو الموسمية الطازجة (هالابونغ وتشونهيهيانغ وريدهيانغ) مع إمكانية التذوق قبل الشراء.",
                    "id": "Jeruk premium Seogwipo (Hallabong, Cheonhyehyang, Redhyang) yang bisa dicicipi sebelum membeli.",
                    "ms": "Limau premium Seogwipo (Hallabong, Cheonhyehyang, Redhyang) yang boleh dirasa sebelum dibeli.",
                },
                "localized_summary": {
                    "ko": "100% 비가공 생과일 · 모든 식단 필터에서 안심할 수 있습니다(젓갈·건어물과 분리 포장 요청).",
                    "en": "100% unprocessed fresh fruit — safe for all filters (ask to pack separately from salted seafood).",
                    "ar": "فواكه طازجة طبيعية ١٠٠٪ — مناسبة للجميع (اطلب تغليفها منفصلة عن المأكولات البحرية).",
                    "id": "100% buah segar alami — aman untuk semua filter (minta pisahkan dari ikan asin).",
                    "ms": "100% buah segar asli — selamat untuk semua penapis (minta asingkan daripada hasil laut).",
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
        "reference_url": "https://www.halal-navi.com/explore?venue_type=restaurant&country=KR",
        "localized": {
            "ko": {
                "tag": "무슬림 친화 · 2층 기도실",
                "reference_label": "출처: VisitJeju · HalalNavi(제주 49곳) 교차 안내",
                "pitch": "홈무스·팔라펠·예멘식 치킨 스튜 등 중동 가정식을 즐길 수 있으며 2층에 기도실이 마련되어 있습니다.",
            },
            "en": {
                "tag": "Muslim-Friendly · 2F Prayer Room",
                "reference_label": "Ref: VisitJeju · HalalNavi (Jeju-do 49 listings)",
                "pitch": "Warm Yemeni & Arab home cooking — hummus, falafel, and spiced stews — with a dedicated 2nd-floor prayer room.",
            },
            "ar": {
                "tag": "صديق للمسلمين · مصلى بالطابق الثاني",
                "reference_label": "المرجع: VisitJeju · HalalNavi (جيجو)",
                "pitch": "مأكولات يمنية وعربية أصيلة مثل الحمص والفلافل وعقدة الدجاج، مع مصلى في الطابق الثاني.",
            },
            "id": {
                "tag": "Ramah Muslim · Musala Lantai 2",
                "reference_label": "Ref: VisitJeju · HalalNavi (Jeju-do)",
                "pitch": "Masakan rumahan Yaman & Arab seperti hummus, falafel, dan kari ayam, lengkap dengan musala di lantai 2.",
            },
            "ms": {
                "tag": "Mesra Muslim · Surau Tingkat 2",
                "reference_label": "Rujukan: VisitJeju · HalalNavi (Jeju-do)",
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
                "image_url": "/assets/foods/wardah.webp",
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
        "reference_url": "https://www.halal-navi.com/explore?venue_type=restaurant&country=KR",
        "localized": {
            "ko": {
                "tag": "무슬림 친화 · 인도·중동",
                "reference_label": "출처: VisitJeju · HalalNavi(제주 49곳) 교차 안내",
                "pitch": "제주시에서 오랜 기간 무슬림 여행객에게 사랑받는 북인도·중동 요리 전문점. 버터 치킨·탄두리·비리야니가 인기입니다.",
            },
            "en": {
                "tag": "Muslim-Friendly · Indian & ME",
                "reference_label": "Ref: VisitJeju · HalalNavi (Jeju-do 49 listings)",
                "pitch": "Long-standing Jeju City favorite for butter chicken, tandoori, biryani, and fresh garlic naan.",
            },
            "ar": {
                "tag": "صديق للمسلمين · هندي وشرق أوسطي",
                "reference_label": "المرجع: VisitJeju · HalalNavi (جيجو)",
                "pitch": "مطعم شهير في مدينة جيجو يقدّم الكاري الهندي ودجاج التندوري والبرياني وخبز النان الطازج.",
            },
            "id": {
                "tag": "Ramah Muslim · India & Timur Tengah",
                "reference_label": "Ref: VisitJeju · HalalNavi (Jeju-do)",
                "pitch": "Restoran favorit di Kota Jeju dengan menu butter chicken, tandoori, biryani, dan naan hangat.",
            },
            "ms": {
                "tag": "Mesra Muslim · India & Timur Tengah",
                "reference_label": "Rujukan: VisitJeju · HalalNavi (Jeju-do)",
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
                "image_url": "/assets/foods/bagdad.webp",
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
        "area": "서귀포시 성산읍 일출로 273",
        "tier": "muslim_friendly",
        "prayer_room": False,
        "reference_url": "https://www.wherehalal.com/outlets/ulibong",
        "localized": {
            "ko": {
                "tag": "무슬림 친화 · 한식·해산물",
                "reference_label": "출처: KTO · WhereHalal · HalalNavi 교차 확인",
                "pitch": "한국관광공사 및 WhereHalal에 등재된 성산 인근 한식·해산물 식당. 고등어구이·전복죽·성게미역국을 즐길 수 있습니다.",
            },
            "en": {
                "tag": "Muslim-Friendly · Korean Seafood",
                "reference_label": "Ref: KTO · WhereHalal · HalalNavi",
                "pitch": "Korean seafood venue near Seongsan cross-listed on KTO & WhereHalal — grilled mackerel, abalone porridge, and sea-urchin soup.",
            },
            "ar": {
                "tag": "صديق للمسلمين · مأكولات كورية وبحرية",
                "reference_label": "المرجع: KTO · WhereHalal · HalalNavi",
                "pitch": "مطعم كوري ومأكولات بحرية قرب سونغسان مدرج في KTO وWhereHalal لتجربة السمك المشوي وعصيدة أذن البحر.",
            },
            "id": {
                "tag": "Ramah Muslim · Masakan Korea & Seafood",
                "reference_label": "Ref: KTO · WhereHalal · HalalNavi",
                "pitch": "Restoran Korea & seafood dekat Seongsan yang tercatat di KTO dan WhereHalal — makarel bakar, bubur abalon, dan sup bulu babi.",
            },
            "ms": {
                "tag": "Mesra Muslim · Masakan Korea & Laut",
                "reference_label": "Rujukan: KTO · WhereHalal · HalalNavi",
                "pitch": "Restoran Korea & makanan laut berhampiran Seongsan tersenarai di KTO dan WhereHalal — ikan bakar, bubur abalon dan sup landak laut.",
            },
        },
        "custom_dishes": (
            {
                "id": "uribong_bibimbap",
                "menu_name": "제주 제철 나물 비빔밥",
                "price": "11,000원",
                "standard_ko": "제철 채소 나물과 고소한 참기름 비빔밥",
                "traffic_light": "yellow",
                "image_url": "/assets/foods/uribong.webp",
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
    "mt_everest": {
        "vendor_id": "mt_everest",
        "board_id": None,
        "shop_name": "마운트 에베레스트 (MT. Everest)",
        "area": "제주시 중앙로7길 9 (동문시장 도보권)",
        "hours": "",
        "tier": "muslim_friendly",
        "prayer_room": False,
        "reference_url": "https://www.wherehalal.com/outlets/mt-everest-indian-halal-jeju",
        "localized": {
            "ko": {
                "tag": "무슬림 친화 · 인도·채식",
                "reference_label": "출처: WhereHalal(4.8/5 · 리뷰 591) · HalalNavi 교차 확인",
                "pitch": "제주시 중앙로 동문시장 인근의 인도·네팔 커리 전문점. WhereHalal 평점 4.8점으로 채식·닭고기·양고기 커리 선택지가 넓습니다.",
            },
            "en": {
                "tag": "Muslim-Friendly · Indian & Veg",
                "reference_label": "Ref: WhereHalal (4.8/5 · 591 reviews) · HalalNavi",
                "pitch": "Highly rated Indian & Nepali kitchen near Jungang-ro & Dongmun Market (4.8/5 on WhereHalal) with broad vegetarian and chicken/lamb curry options.",
            },
            "ar": {
                "tag": "صديق للمسلمين · هندي ونباتي",
                "reference_label": "المرجع: WhereHalal (4.8/5 · 591 تقييماً) · HalalNavi",
                "pitch": "مطعم هندي ونيبالي شهير قرب سوق دونغمون بتقييم ٤.٨ على WhereHalal، يقدّم تشكيلة واسعة من الكاري النباتي والدجاج والضأن.",
            },
            "id": {
                "tag": "Ramah Muslim · India & Vegetarian",
                "reference_label": "Ref: WhereHalal (4.8/5 · 591 ulasan) · HalalNavi",
                "pitch": "Restoran India & Nepal berperingkat 4.8 di WhereHalal dekat Pasar Dongmun dengan banyak pilihan kari ayam, domba, dan vegetarian.",
            },
            "ms": {
                "tag": "Mesra Muslim · India & Vegetarian",
                "reference_label": "Rujukan: WhereHalal (4.8/5 · 591 ulasan) · HalalNavi",
                "pitch": "Restoran India & Nepal bertaraf 4.8 di WhereHalal berhampiran Pasar Dongmun dengan pelbagai pilihan kari ayam, kambing dan vegetarian.",
            },
        },
        "custom_dishes": (
            {
                "id": "everest_butter_chicken",
                "menu_name": "치킨 티카 마살라 & 난",
                "price": "15,000원",
                "standard_ko": "향신료 토마토 크림 소스의 인도식 닭고기 커리와 갓 구운 난",
                "traffic_light": "green",
                "image_url": "/assets/foods/mt_everest.webp",
                "food_intro": {
                    "ko": "탄두리 오븐에 구운 닭고기를 진한 토마토·향신료 커리 소스에 끓여 따뜻한 난과 함께 먹는 대표 메뉴입니다.",
                    "en": "Tandoor-roasted chicken simmered in a rich spiced tomato-cream gravy served with warm flatbread.",
                    "ar": "دجاج مشوي في التندور مطهو بصلصة طماطم وكريمة متبّلة غنية يُقدّم مع خبز النان الدافئ.",
                    "id": "Ayam panggang tandoor dalam saus kari tomat berempah kaya rasa disajikan dengan roti naan hangat.",
                    "ms": "Ayam panggang tandoor dalam kuah kari tomato berempah pekat dihidang bersama roti naan panas.",
                },
                "localized_summary": {
                    "ko": "WhereHalal 등재 포크프리 인도 커리 · 방문 시 당일 육류 원산지만 가볍게 확인하세요.",
                    "en": "Listed on WhereHalal (Halal Ingredients tag) — confirm daily meat sourcing on arrival.",
                    "ar": "مدرج في WhereHalal — يُنصح بتأكيد تفاصيل مصدر اللحم اليومي عند الوصول.",
                    "id": "Terdaftar di WhereHalal (tag bahan sesuai) — konfirmasi pasokan daging harian saat tiba.",
                    "ms": "Tersenarai di WhereHalal — sahkan sumber daging harian semasa berkunjung.",
                },
            },
            {
                "id": "everest_palak_paneer",
                "menu_name": "팔락 파니르 (시금치 치즈 커리)",
                "price": "14,000원",
                "standard_ko": "부드러운 시금치 소스에 인도식 수제 치즈를 넣은 채식 커리",
                "traffic_light": "green",
                "image_url": None,
                "food_intro": {
                    "ko": "신선한 시금치를 곱게 갈아 향신료와 함께 끓이고 담백한 파니르 치즈를 더한 고소한 채식 커리입니다.",
                    "en": "Velvety spiced spinach curry studded with soft cubes of Indian cottage cheese (paneer).",
                    "ar": "كاري سبانخ ناعم ومتبّل مع مكعبات جبن البانير الهندي الطري — خيار نباتي مريح.",
                    "id": "Kari bayam lembut berempah dengan potongan keju paneer khas India yang gurih.",
                    "ms": "Kari bayam lembut berempah bersama ketulan keju paneer India — pilihan vegetarian yang selesa.",
                },
                "localized_summary": {
                    "ko": "육류·알코올 미사용 채식 커리 · 유제품(치즈·크림) 알레르기만 참고하세요.",
                    "en": "Meat-free & alcohol-free vegetarian curry — contains dairy (paneer/cream).",
                    "ar": "طبق نباتي خالٍ من اللحوم والكحول — يحتوي على منتجات الألبان.",
                    "id": "Kari vegetarian bebas daging & alkohol — mengandung susu/keju.",
                    "ms": "Kari vegetarian tanpa daging & alkohol — mengandungi tenusu.",
                },
            },
        ),
    },
    "badajanchi": {
        "vendor_id": "badajanchi",
        "board_id": None,
        "shop_name": "바다잔치 (Badajanchi)",
        "area": "제주시 탑동로 79 (탑동 해안)",
        "hours": "",
        "tier": "muslim_friendly",
        "prayer_room": False,
        "reference_url": "https://www.wherehalal.com/outlets/badajanchi",
        "localized": {
            "ko": {
                "tag": "탑동 해안 · 제주 생선요리",
                "reference_label": "출처: WhereHalal · 제주 무슬림 친화 해산물 교차 확인",
                "pitch": "제주시 탑동 해안가에 위치한 제주 향토 생선 전문점. 고등어구이·옥돔구이·갈치조림 등 해산물 중심으로 무슬림 여행객에게 잘 알려져 있습니다.",
            },
            "en": {
                "tag": "Tapdong Coast · Jeju Fish",
                "reference_label": "Ref: WhereHalal · Jeju Muslim-Friendly Seafood",
                "pitch": "Coastal Korean seafood kitchen on Tapdong-ro well known among Muslim travelers for grilled mackerel, red tilefish, and braised hairtail.",
            },
            "ar": {
                "tag": "ساحل تابونغ · أسماك جيجو",
                "reference_label": "المرجع: WhereHalal · مأكولات بحرية صديقة للمسلمين",
                "pitch": "مطعم أسماك كوري على ساحل تابونغ معروف لدى الزوار المسلمين بالماكريل المشوي وسمك الأوكدوم وسمك السيف.",
            },
            "id": {
                "tag": "Pesisir Tapdong · Ikan Jeju",
                "reference_label": "Ref: WhereHalal · Seafood Ramah Muslim Jeju",
                "pitch": "Restoran seafood Korea di tepi laut Tapdong-ro favorit wisatawan Muslim untuk makarel bakar, ikan okdom, dan layur.",
            },
            "ms": {
                "tag": "Pesisir Tapdong · Ikan Jeju",
                "reference_label": "Rujukan: WhereHalal · Makanan Laut Mesra Muslim",
                "pitch": "Restoran makanan laut Korea di pesisir Tapdong-ro terkenal dengan ikan kembung bakar, okdom dan ikan timah.",
            },
        },
        "custom_dishes": (
            {
                "id": "badajanchi_galchi",
                "menu_name": "제주 갈치조림",
                "price": "18,000원",
                "standard_ko": "제주 은갈치와 무를 매콤하게 졸여낸 향토 생선조림",
                "traffic_light": "yellow",
                "image_url": "/assets/foods/badajanchi.webp",
                "food_intro": {
                    "ko": "탑동 바다 전망과 함께 즐기는 제주 은갈치조림으로, 부드러운 갈치살과 달큰한 무가 어우러집니다.",
                    "en": "Jeju silver hairtail braised with sweet white radish in a savory chili sauce along Tapdong's coast.",
                    "ar": "سمك السيف الفضي الطري من جيجو مطهو مع الفجل الأبيض في صلصة متبّلة غنية على ساحل تابونغ.",
                    "id": "Ikan layur perak Jeju dimasak bersama lobak manis dalam bumbu merah gurih di tepi laut Tapdong.",
                    "ms": "Ikan timah perak Jeju direneh bersama lobak putih dalam sos pedas gurih di pesisir Tapdong.",
                },
                "localized_summary": {
                    "ko": "해산물 대표 메뉴 · 조림 양념에 맛술(미림)이 들어가는지만 3초 카드로 확인하세요.",
                    "en": "Signature seafood braise — use the 3-second card to confirm no cooking alcohol (mirin) in the glaze.",
                    "ar": "طبق بحري رئيسي — تحقّق ببطاقة ٣ ثوانٍ من خلوّ الصلصة من كحول الطبخ (الميرين).",
                    "id": "Menu seafood andalan — cek apakah saus bebas mirin dengan kartu 3 detik.",
                    "ms": "Hidangan laut utama — sahkan sos tanpa mirin dengan kad 3 saat.",
                },
            },
            {
                "id": "badajanchi_mackerel",
                "menu_name": "고등어구이 · 옥돔구이",
                "price": "16,000원",
                "standard_ko": "겉은 바삭하고 속은 촉촉한 제주 생선 소금구이",
                "traffic_light": "green",
                "image_url": None,
                "food_intro": {
                    "ko": "기름진 제주 고등어와 담백한 옥돔을 노릇하게 구워내는 깔끔한 소금구이 메뉴입니다.",
                    "en": "Crisp salt-grilled Jeju mackerel and red tilefish highlighting clean island fish flavor.",
                    "ar": "سمك الماكريل وأوكدوم جيجو مشويان بالملح الخفيف بقشرة مقرمشة وطعم بحري نقي.",
                    "id": "Ikan makarel dan okdom Jeju panggang garam dengan kulit renyah dan rasa laut murni.",
                    "ms": "Ikan kembung dan okdom Jeju bakar garam berkulit rangup dengan rasa asli laut.",
                },
                "localized_summary": {
                    "ko": "돼지고기·양념 없는 생선구이 후보 · 불판 교차 여부만 가볍게 확인하세요.",
                    "en": "Pork-free plain grilled fish — just confirm separate grill/pan use.",
                    "ar": "سمك مشوي خالٍ من لحم الخنزير والصلصات — تأكد فقط من نظافة الشواية.",
                    "id": "Ikan bakar tanpa babi & saus — cukup pastikan panggangan terpisah.",
                    "ms": "Ikan bakar tanpa babi & sos — sahkan pemanggang berasingan sahaja.",
                },
            },
        ),
    },
    "badapunggyeong": {
        "vendor_id": "badapunggyeong",
        "board_id": None,
        "shop_name": "바다풍경 (Badapunggyeong)",
        "area": "제주시 서해안로 654 (도두·용담 해안도로)",
        "hours": "",
        "tier": "muslim_friendly",
        "prayer_room": False,
        "reference_url": "https://www.wherehalal.com/outlets/badapunggyeong",
        "localized": {
            "ko": {
                "tag": "서해안로 · 전복해물탕",
                "reference_label": "출처: WhereHalal · 제주 해안 해산물 교차 확인",
                "pitch": "공항과 애월을 잇는 서해안로 오션뷰 해산물 전문점. WhereHalal에 등재된 전복 해물전골·생선구이 맛집입니다.",
            },
            "en": {
                "tag": "Coastal Road · Abalone Hot Pot",
                "reference_label": "Ref: WhereHalal · Jeju Coastal Seafood",
                "pitch": "Ocean-view seafood kitchen along Seohaean-ro between Jeju Airport and Aewol, listed on WhereHalal for abalone seafood hot pot.",
            },
            "ar": {
                "tag": "طريق الساحل · قدر أذن البحر",
                "reference_label": "المرجع: WhereHalal · مأكولات بحرية على الساحل",
                "pitch": "مطعم مأكولات بحرية مطل على البحر على طريق الساحل الغربي، مدرج في WhereHalal بطبق قدر أذن البحر الساخن.",
            },
            "id": {
                "tag": "Jalan Pesisir · Sup Abalon",
                "reference_label": "Ref: WhereHalal · Seafood Pesisir Jeju",
                "pitch": "Restoran seafood pemandangan laut di Seohaean-ro antara bandara dan Aewol, terdaftar di WhereHalal untuk sup abalon seafood.",
            },
            "ms": {
                "tag": "Jalan Pesisir · Sup Abalon",
                "reference_label": "Rujukan: WhereHalal · Makanan Laut Pesisir",
                "pitch": "Restoran makanan laut tepi laut di Seohaean-ro yang tersenarai di WhereHalal dengan hidangan periuk panas abalon.",
            },
        },
        "custom_dishes": (
            {
                "id": "badapunggyeong_hotpot",
                "menu_name": "전복 해물전골",
                "price": "20,000원",
                "standard_ko": "활전복·조개·문어를 듬뿍 넣어 끓여내는 제주 해물탕",
                "traffic_light": "yellow",
                "image_url": "/assets/foods/badapunggyeong.webp",
                "food_intro": {
                    "ko": "제주 활전복과 각종 조개·해산물을 맑고 얼큰한 바다 육수에 푸짐하게 끓여내는 대표 전골 요리입니다.",
                    "en": "Generous Jeju seafood hot pot loaded with fresh abalone, clams, and local catch in a coastal broth.",
                    "ar": "قدر مأكولات بحرية غني بأذن البحر الطازج والمحار من سواحل جيجو في مرق بحري دافئ.",
                    "id": "Hot pot seafood melimpah berisi abalon segar, kerang, dan hasil laut Jeju dalam kuah laut hangat.",
                    "ms": "Periuk panas makanan laut dengan abalon segar, kerang dan hasil laut Jeju dalam kuah laut yang harum.",
                },
                "localized_summary": {
                    "ko": "전 메뉴 해산물 기반 · 국물 맛술·소고기 다시다 미사용 여부만 3초 카드로 확인하세요.",
                    "en": "Seafood-based hot pot — confirm no mirin or beef seasoning in the broth via 3-second card.",
                    "ar": "قدر بحري — تحقّق ببطاقة ٣ ثوانٍ من خلوّ المرق من الميرين أو توابل اللحم.",
                    "id": "Kuah seafood — pastikan tanpa mirin atau kaldu sapi bubuk dengan kartu 3 detik.",
                    "ms": "Sup makanan laut — sahkan tanpa mirin atau perasa daging lembu dengan kad 3 saat.",
                },
            },
        ),
    },
    "indian_kitchen": {
        "vendor_id": "indian_kitchen",
        "board_id": None,
        "shop_name": "인디언 키친 (Indian Kitchen)",
        "area": "제주시 애월읍 애원로 191",
        "hours": "",
        "tier": "muslim_friendly",
        "prayer_room": False,
        "reference_url": "https://www.wherehalal.com/outlets/indian-kitchen",
        "localized": {
            "ko": {
                "tag": "애월 · 무슬림 운영 인도요리",
                "reference_label": "출처: WhereHalal(4.6/5 · 리뷰 1,396) 교차 확인",
                "pitch": "애월 대표 무슬림 운영 인도 요리 전문점(WhereHalal 평점 4.6 · 리뷰 1,396건). 탄두리 치킨·양고기 비리야니·새우 커리가 인기입니다.",
            },
            "en": {
                "tag": "Aewol · Muslim-Owned Indian",
                "reference_label": "Ref: WhereHalal (4.6/5 · 1,396 reviews)",
                "pitch": "Popular Muslim-owned Indian restaurant in Aewol (4.6/5 across 1,396 reviews on WhereHalal) serving tandoori chicken, lamb biryani, and shrimp curry.",
            },
            "ar": {
                "tag": "أيوول · مطعم هندي بإدارة مسلمة",
                "reference_label": "المرجع: WhereHalal (4.6/5 · 1,396 تقييماً)",
                "pitch": "مطعم هندي شهير في أيوول بإدارة مسلمة وتقييم ٤.٦ على WhereHalal، يشتهر ببرياني الضأن ودجاج التندوري وكاري الروبيان.",
            },
            "id": {
                "tag": "Aewol · Restoran India Milik Muslim",
                "reference_label": "Ref: WhereHalal (4.6/5 · 1.396 ulasan)",
                "pitch": "Restoran India milik Muslim terpopuler di Aewol (4.6/5 dari 1.396 ulasan di WhereHalal) dengan menu tandoori, biryani domba, dan kari udang.",
            },
            "ms": {
                "tag": "Aewol · Restoran India Milik Muslim",
                "reference_label": "Rujukan: WhereHalal (4.6/5 · 1,396 ulasan)",
                "pitch": "Restoran India milik Muslim popular di Aewol (4.6/5 daripada 1,396 ulasan di WhereHalal) menyajikan ayam tandoori, briyani kambing dan kari udang.",
            },
        },
        "custom_dishes": (
            {
                "id": "indian_kitchen_biryani",
                "menu_name": "양고기 비리야니 & 탄두리 치킨",
                "price": "17,000원",
                "standard_ko": "향신료 바스마티 라이스 양고기 비리야니와 숯불 탄두리 치킨",
                "traffic_light": "green",
                "image_url": "/assets/foods/indian_kitchen.webp",
                "food_intro": {
                    "ko": "향긋한 바스마티 쌀에 부드러운 양고기와 인도 향신료를 쪄낸 비리야니와 화덕 탄두리 치킨 대표 메뉴입니다.",
                    "en": "Fragrant spiced basmati rice layered with tender lamb alongside smoky tandoor-roasted chicken.",
                    "ar": "برياني لحم ضأن طري مع أرز بسمتي معطّر بالتوابل الهندية إلى جانب دجاج التندوري المشوي.",
                    "id": "Nasi basmati biryani rempah dengan daging domba empuk bersama ayam tandoori panggang arang.",
                    "ms": "Nasi briyani basmati berempah bersama daging kambing lembut dan ayam tandoori panggang.",
                },
                "localized_summary": {
                    "ko": "WhereHalal 무슬림 운영 등재 · 방문 시 당일 식재료 수급만 가볍게 확인하세요.",
                    "en": "Listed as Muslim-owned on WhereHalal — confirm daily ingredient details on arrival.",
                    "ar": "مدرج كمطعم بإدارة مسلمة في WhereHalal — يُنصح بتأكيد تفاصيل المكونات عند الزيارة.",
                    "id": "Tercatat milik Muslim di WhereHalal — tetap konfirmasi detail bahan harian saat berkunjung.",
                    "ms": "Tersenarai sebagai milik Muslim di WhereHalal — sahkan butiran ramuan semasa berkunjung.",
                },
            },
            {
                "id": "indian_kitchen_shrimp",
                "menu_name": "새우 마살라 커리",
                "price": "16,000원",
                "standard_ko": "통통한 새우를 진한 인도 향신료 소스에 끓여낸 해산물 커리",
                "traffic_light": "green",
                "image_url": None,
                "food_intro": {
                    "ko": "탱글한 새우와 토마토·양파·인도 향신료를 깊게 졸여낸 고소한 해산물 커리입니다.",
                    "en": "Plump shrimp simmered in an aromatic spiced onion-and-tomato masala curry.",
                    "ar": "روبيان طري مطهو في صلصة ماسالا غنية بالطماطم والبصل والتوابل الهندية العطرية.",
                    "id": "Udang segar dimasak dalam kuah kari masala tomat dan bawang yang harum.",
                    "ms": "Udang segar direneh dalam kuah kari masala tomato dan bawang yang beraroma.",
                },
                "localized_summary": {
                    "ko": "해산물 인도 커리 · 육류·돼지고기 미사용 메뉴입니다.",
                    "en": "Pork-free seafood curry option — pair with steamed rice or plain naan.",
                    "ar": "كاري بحري خالٍ من لحم الخنزير — مثالي مع الأرز أو خبز النان.",
                    "id": "Kari seafood bebas babi — cocok disantap bersama nasi atau naan.",
                    "ms": "Kari makanan laut tanpa babi — sesuai bersama nasi atau roti naan.",
                },
            },
        ),
    },
    "rajmahal": {
        "vendor_id": "rajmahal",
        "board_id": None,
        "shop_name": "라지마할 (Rajmahal)",
        "area": "제주시 신광로 43 (연동 신제주)",
        "hours": "",
        "tier": "muslim_friendly",
        "prayer_room": False,
        "reference_url": "https://www.wherehalal.com/outlets/rajmahal",
        "localized": {
            "ko": {
                "tag": "연동 신제주 · 무슬림 운영 인도·아랍",
                "reference_label": "출처: WhereHalal(4.0/5 · 리뷰 624) · HalalNavi 교차 확인",
                "pitch": "제주공항 10분 거리 연동 중심가의 무슬림 운영 인도·아랍 요리 전문점. 탄두리 치킨·양고기 탄두리·치킨 커리가 대표 메뉴입니다.",
            },
            "en": {
                "tag": "Yeon-dong · Muslim-Owned Indian",
                "reference_label": "Ref: WhereHalal (4.0/5 · 624 reviews) · HalalNavi",
                "pitch": "Muslim-owned Indian & Arab kitchen in central Yeon-dong (10 min from Jeju Airport), known for tandoori chicken, tandoori lamb, and curries.",
            },
            "ar": {
                "tag": "يوندونغ · هندي وعربي بإدارة مسلمة",
                "reference_label": "المرجع: WhereHalal (4.0/5 · 624 تقييماً) · HalalNavi",
                "pitch": "مطعم هندي وعربي بإدارة مسلمة في قلب حي يوندونغ قرب المطار، يقدم دجاج وضأن التندوري والكاري المتبّل.",
            },
            "id": {
                "tag": "Yeon-dong · India & Arab Milik Muslim",
                "reference_label": "Ref: WhereHalal (4.0/5 · 624 ulasan) · HalalNavi",
                "pitch": "Restoran India & Arab milik Muslim di pusat Yeon-dong (10 menit dari bandara), terkenal dengan ayam & domba tandoori serta kari.",
            },
            "ms": {
                "tag": "Yeon-dong · India & Arab Milik Muslim",
                "reference_label": "Rujukan: WhereHalal (4.0/5 · 624 ulasan) · HalalNavi",
                "pitch": "Restoran India & Arab milik Muslim di pusat Yeon-dong (10 minit dari lapangan terbang) dengan ayam & kambing tandoori serta kari.",
            },
        },
        "custom_dishes": (
            {
                "id": "rajmahal_tandoori",
                "menu_name": "탄두리 치킨 & 양고기 구이",
                "price": "18,000원",
                "standard_ko": "요거트와 향신료에 재워 탄두르 화덕에 구운 닭고기·양고기",
                "traffic_light": "green",
                "image_url": "/assets/foods/rajmahal.webp",
                "food_intro": {
                    "ko": "향신료와 요거트로 숙성한 닭고기·양고기를 화덕에서 담백하게 구워낸 연동 대표 무슬림 친화 메뉴입니다.",
                    "en": "Yogurt-and-spice marinated chicken and lamb roasted smoky in a clay tandoor oven in Yeon-dong.",
                    "ar": "دجاج ولحم ضأن متبّل بالزبادي والبهارات ومشوي في فرن التندور الفخاري في حي يوندونغ.",
                    "id": "Ayam dan daging domba marinasi yogurt rempah yang dipanggang harum di oven tandoor.",
                    "ms": "Ayam dan kambing perapan yogurt berempah dibakar harum di dalam ketuhar tandoor.",
                },
                "localized_summary": {
                    "ko": "WhereHalal 무슬림 운영 등재 · 공항 이동 전후 식사로 편리합니다.",
                    "en": "Listed as Muslim-owned on WhereHalal — convenient near Jeju Airport; confirm daily sourcing on arrival.",
                    "ar": "مدرج كمطعم بإدارة مسلمة في WhereHalal — موقع مريح قرب المطار.",
                    "id": "Tercatat milik Muslim di WhereHalal — lokasi praktis dekat Bandara Jeju.",
                    "ms": "Tersenarai milik Muslim di WhereHalal — lokasi mudah berhampiran Lapangan Terbang Jeju.",
                },
            },
        ),
    },
    "yatri": {
        "vendor_id": "yatri",
        "board_id": None,
        "shop_name": "야뜨리 (Yatri Indian)",
        "area": "서귀포시 서귀동 10-1 (매일올레시장 도보권)",
        "hours": "",
        "tier": "muslim_friendly",
        "prayer_room": False,
        "reference_url": "https://www.wherehalal.com/outlets/yatri-indian-restaurant-seogwipo",
        "localized": {
            "ko": {
                "tag": "서귀포 · 인도·채식 (주류 병행 주의)",
                "reference_label": "출처: WhereHalal(3.9/5 · 리뷰 245 · 주류 판매 표기)",
                "pitch": "서귀포 올레시장 인근의 인도·채식 커리 전문점. WhereHalal에 무슬림 친화 식재료 사용으로 등재되어 있으나 매장 내 주류를 함께 판매하므로 엄격 기준 시 참고하세요.",
            },
            "en": {
                "tag": "Seogwipo · Indian (Serves Alcohol)",
                "reference_label": "Ref: WhereHalal (3.9/5 · 245 reviews · Serves Alcohol note)",
                "pitch": "Indian & vegetarian kitchen near Seogwipo Olle Market. Listed on WhereHalal with suitable meat sourcing, but note the venue serves alcohol.",
            },
            "ar": {
                "tag": "سيوغويبو · هندي (يقدّم الكحول — تنبيه)",
                "reference_label": "المرجع: WhereHalal (3.9/5 · تنبيه: يقدّم الكحول)",
                "pitch": "مطعم هندي ونباتي قرب سوق سيوغويبو أولي. مدرج في WhereHalal بخيارات نباتية ومكونات مناسبة، مع تنبيه واضح بأنه يقدّم مشروبات كحولية.",
            },
            "id": {
                "tag": "Seogwipo · India (Ada Alkohol — Perhatian)",
                "reference_label": "Ref: WhereHalal (3.9/5 · 245 ulasan · Catatan Alkohol)",
                "pitch": "Restoran India & vegetarian dekat Pasar Olle Seogwipo. Terdaftar di WhereHalal, namun perlu diperhatikan tempat ini juga menjual alkohol.",
            },
            "ms": {
                "tag": "Seogwipo · India (Ada Alkohol — Amaran)",
                "reference_label": "Rujukan: WhereHalal (3.9/5 · 245 ulasan · Nota Alkohol)",
                "pitch": "Restoran India & vegetarian berhampiran Pasar Olle Seogwipo. Tersenarai di WhereHalal, namun premis turut menjual alkohol.",
            },
        },
        "custom_dishes": (
            {
                "id": "yatri_veg_curry",
                "menu_name": "베지터블 커리 & 갈릭 난",
                "price": "14,000원",
                "standard_ko": "제철 채소와 인도 향신료로 끓여낸 채식 커리와 난",
                "traffic_light": "yellow",
                "image_url": "/assets/foods/yatri.webp",
                "food_intro": {
                    "ko": "서귀포 시내에서 즐길 수 있는 담백한 인도식 채소 커리와 화덕 난 메뉴입니다.",
                    "en": "Fragrant mixed-vegetable Indian curry paired with oven-baked garlic naan in central Seogwipo.",
                    "ar": "كاري خضار هندي عطري مع خبز النان بالثوم في وسط سيوغويبو.",
                    "id": "Kari sayuran khas India yang harum disajikan bersama roti naan bawang putih di Seogwipo.",
                    "ms": "Kari sayur India yang harum bersama roti naan bawang putih di pusat Seogwipo.",
                },
                "localized_summary": {
                    "ko": "채식 커리 · 단, WhereHalal 기준 매장 내 주류 판매 업소이므로 엄격 기준 시 방문 전 확인하세요.",
                    "en": "Vegetarian curry — note WhereHalal flags that this restaurant serves alcohol on site.",
                    "ar": "كاري نباتي — يُرجى الانتباه إلى أن WhereHalal ينبّه لبيع الكحول في هذا المطعم.",
                    "id": "Kari vegetarian — perhatikan catatan WhereHalal bahwa restoran ini menyajikan alkohol.",
                    "ms": "Kari vegetarian — ambil maklum nota WhereHalal bahawa premis ini menghidangkan alkohol.",
                },
            },
        ),
    },
    "lamb_jeju": {
        "vendor_id": "lamb_jeju",
        "board_id": None,
        "shop_name": "제주 양고기 전문점 (Lamb Restaurant)",
        "area": "제주시 성신로1길 23",
        "hours": "",
        "tier": "muslim_friendly",
        "prayer_room": False,
        "reference_url": "https://www.wherehalal.com/outlets/lamb-restaurant-jeju",
        "localized": {
            "ko": {
                "tag": "제주시 · 양고기 구이 (4.9/5)",
                "reference_label": "출처: WhereHalal(4.9/5 · 리뷰 47) 교차 확인",
                "pitch": "제주시 성신로 인근의 양고기 전문 구이집(WhereHalal 평점 4.9/5). 돼지고기 대신 양고기 구이를 즐기고 싶을 때 방문 전 소스와 불판 교차를 3초 카드로 확인하세요.",
            },
            "en": {
                "tag": "Jeju City · Lamb Grill (4.9/5)",
                "reference_label": "Ref: WhereHalal (4.9/5 · 47 reviews)",
                "pitch": "Top-rated Korean lamb grill spot in Jeju City (4.9/5 on WhereHalal). Great pork-free BBQ alternative — confirm marinade & grill details on arrival.",
            },
            "ar": {
                "tag": "مدينة جيجو · مشاوي لحم الضأن (4.9/5)",
                "reference_label": "المرجع: WhereHalal (4.9/5 · 47 تقييماً)",
                "pitch": "مطعم مشاوي لحم ضأن كوري بتقييم ٤.٩ على WhereHalal في مدينة جيجو — خيار بديل للشواء، يُنصح بتأكيد التتبيلة عند الوصول.",
            },
            "id": {
                "tag": "Kota Jeju · Panggang Domba (4.9/5)",
                "reference_label": "Ref: WhereHalal (4.9/5 · 47 ulasan)",
                "pitch": "Restoran panggang daging domba berperingkat 4.9 di WhereHalal di Kota Jeju — konfirmasi bumbu marinasi & panggangan saat tiba.",
            },
            "ms": {
                "tag": "Bandar Jeju · Kambing Bakar (4.9/5)",
                "reference_label": "Rujukan: WhereHalal (4.9/5 · 47 ulasan)",
                "pitch": "Restoran kambing bakar bertaraf 4.9 di WhereHalal di Bandar Jeju — sahkan perapan dan pemanggang semasa berkunjung.",
            },
        },
        "custom_dishes": (
            {
                "id": "lamb_jeju_grill",
                "menu_name": "양갈비 · 양고기 숯불구이",
                "price": "24,000원",
                "standard_ko": "담백하고 부드러운 양갈비·양고기 숯불구이",
                "traffic_light": "yellow",
                "image_url": "/assets/foods/lamb_jeju.webp",
                "food_intro": {
                    "ko": "잡내 없이 부드럽게 손질한 양갈비와 양고기를 숯불에 구워 먹는 제주시 양고기 전문 메뉴입니다.",
                    "en": "Tender charcoal-grilled lamb ribs and cuts served Korean BBQ style in Jeju City.",
                    "ar": "أضلاع وشرائح لحم ضأن طرية مشوية على الفحم على الطريقة الكورية في مدينة جيجو.",
                    "id": "Iga dan potongan daging domba empuk panggang arang ala BBQ Korea di Kota Jeju.",
                    "ms": "Rusuk dan hirisan daging kambing lembut panggang arang gaya BBQ Korea di Bandar Jeju.",
                },
                "localized_summary": {
                    "ko": "WhereHalal 등재 양고기 구이 · 당일 도축 인증서 유무와 찍어 먹는 소스의 맛술 여부를 3초 카드로 확인하세요.",
                    "en": "Listed on WhereHalal (Halal Ingredients tag) — verify meat certificate & dipping sauce (mirin) with the 3-second card.",
                    "ar": "مدرج في WhereHalal — تحقّق ببطاقة ٣ ثوانٍ من مصدر لحم الضأن وخلوّ صلصة التغميس من الميرين.",
                    "id": "Terdaftar di WhereHalal — cek sertifikat daging domba & saus cocol bebas mirin dengan kartu 3 detik.",
                    "ms": "Tersenarai di WhereHalal — sahkan sumber kambing & sos pencicah bebas mirin dengan kad 3 saat.",
                },
            },
        ),
    },
}

CURATED_EXPLORE_VENDORS.update(EXTRA_REFERENCE_VENDORS)
for _vid, (_lat, _lng) in EXISTING_VENDOR_COORDS.items():
    if _vid in CURATED_EXPLORE_VENDORS:
        CURATED_EXPLORE_VENDORS[_vid].setdefault("lat", _lat)
        CURATED_EXPLORE_VENDORS[_vid].setdefault("lng", _lng)


def _pick_localized(mapping: dict[str, Any], target_lang: str) -> Any:
    if target_lang in mapping:
        return mapping[target_lang]
    if target_lang.startswith("ar_") and "ar" in mapping:
        return mapping["ar"]
    return mapping.get("en") or mapping.get("ko")


def _serialize_curated_vendor(
    vendor_id: str,
    target_lang: str,
    *,
    distance_km: float | None = None,
    nearest_spot_id: str | None = None,
    nearest_spot_name: str | None = None,
    nearest_distance_km: float | None = None,
) -> dict[str, Any]:
    raw = CURATED_EXPLORE_VENDORS[vendor_id]
    loc = _pick_localized(raw["localized"], target_lang)
    v_lat, v_lng = _get_vendor_coords(vendor_id)
    payload: dict[str, Any] = {
        "vendor_id": raw["vendor_id"],
        "board_id": raw["board_id"],
        "shop_name": raw["shop_name"],
        "area": raw["area"],
        "hours": raw.get("hours", ""),
        "tier": raw["tier"],
        "prayer_room": bool(raw.get("prayer_room")),
        "lat": v_lat,
        "lng": v_lng,
        "hero_image_url": _get_vendor_hero_image(vendor_id),
        "map_url": _get_vendor_google_maps_url(vendor_id, raw["shop_name"], raw["area"]),
        "reference_label": loc["reference_label"],
        "reference_url": raw.get("reference_url", ""),
        "tag": loc["tag"],
        "pitch": loc["pitch"],
    }
    if distance_km is not None:
        payload["distance_km"] = distance_km
    if nearest_spot_id is not None:
        payload["nearest_spot_id"] = nearest_spot_id
    if nearest_spot_name is not None:
        payload["nearest_spot_name"] = nearest_spot_name
    if nearest_distance_km is not None:
        payload["nearest_distance_km"] = nearest_distance_km
    return payload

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
    if board_id in CURATED_EXPLORE_VENDORS:
        v_lat, v_lng = _get_vendor_coords(board_id)
        nearest_sp = min(
            CULTURE_SPOTS,
            key=lambda sp: haversine_km(
                SPOT_GEO_METADATA[sp["id"]]["lat"],
                SPOT_GEO_METADATA[sp["id"]]["lng"],
                v_lat,
                v_lng,
            ),
        )
        sloc = nearest_sp["localized"][target_lang]
        spot_info = {
            "id": nearest_sp["id"],
            "title": sloc["title"],
            "tip": sloc["tip"],
        }
    else:
        for sp in CULTURE_SPOTS:
            rec_ids = tuple(v["board_id"] for v in sp.get("recommended_vendors", ()))
            if board_id in rec_ids:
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
                    "reply_options": default_reply_options_for_intent("pork_broth", target_lang),
                },
                {
                    "id": "mirin",
                    "risk_type": "alcohol",
                    "tourist_text": q_mirin,
                    "merchant_korean": "양념이나 조리할 때 맛술(미림)·술이 들어가나요?",
                    "merchant_jeju": "사장님, 양념에 맛술이나 술 쪼끔이라도 놩수과?",
                    "reply_options": default_reply_options_for_intent("mirin", target_lang),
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
            "map_url": _get_vendor_google_maps_url(board["id"], board["shop_name"], board.get("area", "")),
            "reference_label": "",
            "reference_url": "",
            "tag": "",
            "pitch": "",
        }

    scan = scan_menu_board(board["raw_menu"], target_lang=target_lang, strictness=strictness)
    dishes = []
    hero_image_url = _get_vendor_hero_image(board_id) if curated else None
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
