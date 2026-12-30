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
        "id": "manjanggul",
        "name_ko": "만장굴",
        "bridge_tag": "사우디 움 지르산 용암동굴 연결",
        "localized": {
            "ar_gulf": {
                "title": "كهف مانجانغ-غول ← يشبه كهف أم جرسان في السعودية",
                "story": "مثل كهف أم جرسان البركاني في حرة خيبر بالسعودية، تشكّل هذا النفق عندما برد سطح الحمم وبقي الداخل يتدفق. تمشي هنا داخل ممر بركاني حقيقي من آلاف السنين.",
                "tip": "مدة الزيارة ~٥٠ دقيقة · الحرارة داخل الكهف ١١ إلى ٢١ درجة، خذ معك جاكيت خفيف وحذاء غير منزلق.",
            },
            "ar_egypt": {
                "title": "كهف مانجانج-جول ← زي كهف أم جرسان البركاني في السعودية",
                "story": "زي كهف أم جرسان في السعودية، النفق ده اتكون لما الحمم البركانية بردت من بره وفضلت ماشية من جوه. هتمشي جوه ممر بركاني طبيعي عمره آلاف السنين.",
                "tip": "الزيارة حوالي ٥٠ دقيقة · الجو جوه بارد (١١–٢١ درجة)، هات جاكيت خفيف وكوتشي مريح.",
            },
            "ar_levant": {
                "title": "كهف مانجانغ-غول ← بيشبه كهف أم جرسان بالسعودية",
                "story": "متل كهف أم جرسان البركاني بالسعودية، تشكل هاد النفق لما بردت الحمم عالسطح وظلت تجري من جوا. تجربة مشي هادية جوا ممر بركاني طبيعي.",
                "tip": "مدة الجولة ~٥٠ دقيقة · الحرارة جوا ١١–٢١ درجة، خذ جاكيت خفيف وحذاء ثابت.",
            },
            "id": {
                "title": "Gua Manjanggul — Serupa Gua Lava Umm Jirsan di Arab Saudi",
                "story": "Seperti gua lava Umm Jirsan di Harrat Khaybar, terowongan ini terbentuk saat permukaan lava mendingin sementara lava di dalamnya terus mengalir ribuan tahun lalu.",
                "tip": "Durasi ~50 menit · Suhu di dalam 11–21°C, bawa jaket tipis dan sepatu antiselip.",
            },
            "ms": {
                "title": "Gua Manjanggul — Seperti Gua Lava Umm Jirsan di Arab Saudi",
                "story": "Seperti gua lava Umm Jirsan, terowong ini terbentuk apabila lapisan luar lava menyejuk sementara aliran dalam terus bergerak ribuan tahun lalu.",
                "tip": "Tempoh ~50 minit · Suhu dalaman 11–21°C, bawa jaket nipis dan kasut tidak licin.",
            },
            "en": {
                "title": "Manjanggul Lava Tube — Like Saudi Arabia's Umm Jirsan",
                "story": "Just like the volcanic Umm Jirsan lava tube in Harrat Khaybar, this tunnel formed when outer lava cooled into stone while molten rock flowed beneath.",
                "tip": "Allow ~50 min · Inside temp stays 11–21°C; wear non-slip shoes and a light layer.",
            },
            "ko": {
                "title": "만장굴 — 사우디 '움 지르산' 용암동굴과 잇는 이야기",
                "story": "사우디 하라트 카이바르의 용암동굴 움 지르산처럼, 용암 겉면이 먼저 식고 안쪽이 계속 흘러나가며 만들어진 천연 용암 통로입니다.",
                "tip": "관람 약 50분 · 동굴 안 온도 11~21℃, 얇은 겉옷과 미끄럼 방지 신발을 권장합니다.",
            },
        },
    },
    {
        "id": "haenyeo",
        "name_ko": "제주 해녀 문화",
        "bridge_tag": "걸프 옛 진주잡이(غوص اللؤلؤ) 연결",
        "localized": {
            "ar_gulf": {
                "title": "غواصات جيجو (هاينيو) ← مثل غوص اللؤلؤ القديم في الخليج",
                "story": "مثل غواصي اللؤلؤ في الخليج قديماً، تغوص نساء جيجو بدون أجهزة أكسجين وبنفس واحد فقط لجمع أذن البحر وقنفذ البحر، مع روح تعاون قوية تحمي البحر للأجيال القادمة.",
                "tip": "أفضل وقت للزيارة: صباحاً قرب سونغسان أو متحف الهاينيو · يمكنك تنسيق الرجوع قبل وقت صلاة المغرب.",
            },
            "ar_egypt": {
                "title": "غواصات جيجو (هاينيو) ← زي غوص اللؤلؤ زمان في الخليج",
                "story": "زي غواصين اللؤلؤ في الخليج زمان، ستات جيجو بيغوصوا في البحر من غير أنبوبة أكسجين وبنفس واحد بس عشان يجمعوا أذن البحر وقنفذ البحر بروح جماعية جميلة.",
                "tip": "أحلى وقت الصبح عند سونجسان أو متحف الهاينيو، وتقدر ترتب الرجوع قبل وقت الصلاة.",
            },
            "ar_levant": {
                "title": "غواصات جيجو (هاينيو) ← متل غوص اللؤلؤ القديم بالخليج",
                "story": "متل غواصي اللؤلؤ بالخليج زمان، نساء جيجو بيغوصوا بدون أكسجين وبنفس واحد ليجمعوا أذن البحر وقنفذ البحر، وبيحافظوا عالبحر بتقاليد مشتركة.",
                "tip": "الوقت الأنسب صباحاً قرب سونغسان أو متحف الهاينيو مع مراعاة أوقات الصلاة.",
            },
            "id": {
                "title": "Haenyeo Jeju — Serupa Penyelam Mutiara Tradisional Teluk",
                "story": "Seperti penyelam mutiara tradisional di Teluk Arab, para perempuan Haenyeo Jeju menyelam tanpa tabung oksigen dalam satu tarikan napas untuk memanen hasil laut secara lestari.",
                "tip": "Waktu terbaik: pagi di Seongsan atau Museum Haenyeo · Rencanakan rute pulang sesuai waktu salat.",
            },
            "ms": {
                "title": "Haenyeo Jeju — Seperti Penyelam Mutiara Tradisional Teluk",
                "story": "Seperti penyelam mutiara tradisional di Teluk, wanita Haenyeo menyelam tanpa tangki oksigen dengan satu nafas bagi menuai hasil laut secara mampan.",
                "tip": "Masa terbaik: pagi berhampiran Seongsan atau Muzium Haenyeo · Rancang perjalanan mengikut waktu solat.",
            },
            "en": {
                "title": "Jeju Haenyeo Divers — Echoing Gulf Pearl Diving Heritage",
                "story": "Like historic pearl divers of the Arabian Gulf, Jeju's Haenyeo women free-dive on a single breath without oxygen tanks, harvesting seafood under strict community conservation rules.",
                "tip": "Best visited in the morning near Seongsan or Haenyeo Museum · Plan return around prayer times.",
            },
            "ko": {
                "title": "제주 해녀 — 걸프의 옛 진주잡이 문화와 잇는 이야기",
                "story": "걸프의 옛 진주잡이처럼 산소통 없이 한 숨만으로 바다에 들어가 전복과 성게를 채취하고, 바다를 함께 지키는 공동체 문화를 이어왔습니다.",
                "tip": "추천 시간: 오전 성산·해녀박물관 방문 · 기도 시간에 맞춰 이동 동선을 여유 있게 잡으세요.",
            },
        },
    },
    {
        "id": "dongmun_market",
        "name_ko": "동문시장 · 원도심 야시장",
        "bridge_tag": "중동 전통 수크(سوق) 연결",
        "localized": {
            "ar_gulf": {
                "title": "سوق دونغمون التقليدي ← أجواء قريبة من السوق الشعبي",
                "story": "مثل الأسواق الشعبية الحيّة في مدننا، يجمع سوق دونغمون بين الفواكه الطازجة والمأكولات البحرية وأكشاك المساء. استخدم تبويب «الأكل» قبل الطلب للتأكد من المكونات بسهولة.",
                "tip": "الممر الرئيسي مزدحم مساءً · لو البائع مشغول لا تضغط، جرّب كشك المأكولات البحرية أو فطائر الحنطة السوداء المجاورة.",
            },
            "ar_egypt": {
                "title": "سوق دونجمون التقليدي ← أجواء شبه السوق الشعبي",
                "story": "زي الأسواق الشعبية الحلوة عندنا، سوق دونجمون مليان فواكه جيجو وأكلات بحرية. استخدم قسم «الأكل» عشان تتأكد من المكونات في ٣ ثواني.",
                "tip": "السوق بيزحم بالليل · لو البائع مشغول مفيش مشكلة، فيه محلات سمك ومأكولات بحرية كتير حواليك.",
            },
            "ar_levant": {
                "title": "سوق دونغمون التقليدي ← أجواء قريبة من السوق الشعبي",
                "story": "متل الأسواق الشعبية عندنا، سوق دونغمون بيجمع الفواكه والمأكولات البحرية وأكشاك المساء. افتح قسم «الأكل» قبل ما تطلب لتتأكد بسرعة.",
                "tip": "السوق مزدحم بالمسا · إذا البائع مشغول جرّب كشك المأكولات البحرية القريب.",
            },
            "id": {
                "title": "Pasar Dongmun — Nuansa Pasar Tradisional (Souq)",
                "story": "Layaknya pasar tradisional yang ramai, Pasar Dongmun memadukan jeruk Jeju, seafood segar, dan jajanan malam. Gunakan tab 'Makan' untuk mengecek bahan ke dapur.",
                "tip": "Ramai di malam hari · Jika penjual sibuk, pindah ke kios seafood segar terdekat tanpa terburu-buru.",
            },
            "ms": {
                "title": "Pasar Dongmun — Suasana Pasar Tradisional (Souq)",
                "story": "Seperti pasar tradisional yang meriah, Pasar Dongmun menghimpunkan hasil laut segar dan snek malam. Gunakan tab 'Makan' untuk semakan pantas bersama peniaga.",
                "tip": "Sesak pada waktu malam · Jika peniaga sibuk, pilih gerai makanan laut berdekatan.",
            },
            "en": {
                "title": "Dongmun Traditional Market — Like a Lively Night Souq",
                "story": "Much like a bustling traditional souq, Dongmun blends Jeju citrus, fresh seafood, and evening stalls. Switch to the 'Eat' tab anytime to verify ingredients in 3 seconds.",
                "tip": "Peak crowd after sunset · If a vendor is busy, move calmly to verified seafood stalls nearby.",
            },
            "ko": {
                "title": "동문시장 — 활기찬 중동 전통 수크(Souq)와 닮은 야시장",
                "story": "감귤·해산물·야시장 먹거리가 어우러진 제주 대표 전통시장입니다. 주문 전 '먹기' 탭으로 재료를 3초 만에 확인해 보세요.",
                "tip": "저녁 시간대 혼잡 · 상인이 바쁘면 무리하지 말고 옆 해산물·검증 후보 매장을 이용하세요.",
            },
        },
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
        explore.append(
            {
                "id": spot["id"],
                "name_ko": spot["name_ko"],
                "bridge_tag": spot["bridge_tag"],
                "title": loc["title"],
                "story": loc["story"],
                "tip": loc["tip"],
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
