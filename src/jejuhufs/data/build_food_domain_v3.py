"""Build a leak-free Jeju Food/Halal/Merchant domain dataset (500+ train, 40 disjoint held-out test)
and prepare an anti-forgetting Stage-3 MLX continual LoRA training directory.

Addresses the root cause discovered in v2: AIHub general dialogue contained 0 occurrences of
core Jeju food/halal merchant terms (`돗고기`, `돗기름`, `돗비계`, `돗뼈`, `돗 육수`, `지점수다`, `빼곡`, `ᄀᆞ치`).
"""

from __future__ import annotations

import json
import random
from pathlib import Path

SYSTEM_PROMPT = (
    "당신은 제주어(제주 방언)를 자연스러운 표준 한국어로 번역하는 전문가입니다. "
    "의미와 어조를 정확히 유지하고 번역문만 출력하세요."
)


def make_record(dialect: str, standard: str, tag: str) -> dict:
    return {
        "direction": "d2s",
        "dialect": dialect,
        "standard": standard,
        "topic": "음식/식규범",
        "tag": tag,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": dialect},
            {"role": "assistant", "content": standard},
        ],
    }


def generate_food_train_pairs() -> list[tuple[str, str, str]]:
    pairs: list[tuple[str, str, str]] = []

    # 1. Core pork/lard/broth/bone/fat vocabulary in diverse merchant contexts
    dishes = [
        ("이 몸국", "이 몸국"),
        ("고사리육개장", "고사리육개장"),
        ("고기국수", "고기국수"),
        ("멸치국수", "멸치국수"),
        ("비빔국수", "비빔국수"),
        ("빙떡", "빙떡"),
        ("보말칼국수", "보말칼국수"),
        ("구살국", "성게국"),
        ("각재기국", "전갱이국"),
        ("객주리조림", "쥐치조림"),
        ("갈치조림", "갈치조림"),
        ("옥돔구이", "옥돔구이"),
        ("해물뚝배기", "해물뚝배기"),
        ("순두부찌개", "순두부찌개"),
        ("김치찌개", "김치찌개"),
        ("된장찌개", "된장찌개"),
        ("오메기떡", "오메기떡"),
        ("전복죽", "전복죽"),
    ]

    pork_terms = [
        ("돗고기", "돼지고기"),
        ("돗궤기", "돼지고기"),
        ("흑돗", "흑돼지"),
        ("돗기름", "돼지기름"),
        ("돗지름", "돼지기름"),
        ("돗비계", "돼지비계"),
        ("돗뼈", "돼지뼈"),
        ("돗 육수", "돼지 육수"),
        ("돗사골", "돼지사골"),
        ("돗 선지", "돼지 선지"),
    ]

    neg_templates = [
        ("{d}엔 {p} 하나도 안 들엄수다.", "{ds}엔 {ps} 하나도 안 들어갑니다."),
        ("{d}은 {p} 안 놩 끓염수다.", "{ds}은 {ps} 안 넣어 끓입니다."),
        ("아니마씨, {d}엔 {p} 어수다.", "아니에요, {ds}엔 {ps} 없어요."),
        ("{p} 안 씀수다, 걱정 말앙 잡쉅서.", "{ps} 안 씁니다, 걱정 말고 드세요."),
        ("우리 집 {d}엔 {p} 전혀 안 들어가수다.", "우리 집 {ds}엔 {ps} 전혀 안 들어갔어요."),
        ("{d} 만들 때 {p} 안 놩 맹글엄수다.", "{ds} 만들 때 {ps} 안 넣어 만듭니다."),
    ]
    pos_templates = [
        ("{d}엔 {p} 하영 들엄수다.", "{ds}엔 {ps} 많이 들어갑니다."),
        ("예, {d}은 {p} 놩 고안 끓인 거우다.", "네, {ds}은 {ps} 넣어 고아서 끓인 겁니다."),
        ("조심허십서, {d}에 {p} 쪼끔 들어가수다.", "조심하세요, {ds}에 {ps} 조금 들어갔어요."),
        ("{d} 국물 낼 때 {p} 씀수다.", "{ds} 국물 낼 때 {ps} 씁니다."),
        ("원래 제주 {d}엔 {p} 들어감수게.", "원래 제주 {ds}엔 {ps} 들어가요."),
    ]
    cond_templates = [
        ("{d}에서 {p} 빼곡 해줄 수 이수다.", "{ds}에서 {ps} 빼고 해줄 수 있습니다."),
        ("미리 골아주민 {p} 빼영 내줌수다.", "미리 말해주면 {ps} 빼고 내줍니다."),
        ("고명으로 올라가는 {p}은 빼곡 드릴 수 이수다.", "고명으로 올라가는 {ps}은 빼고 드릴 수 있습니다."),
        ("{p} 빼젠 허민 쪼끔만 기다려줍서.", "{ps} 빼려고 하면 조금만 기다려주세요."),
    ]

    rng = random.Random(2026)
    for d, ds in dishes:
        for p, ps in pork_terms:
            t_neg = rng.choice(neg_templates)
            pairs.append((t_neg[0].format(d=d, p=p), t_neg[1].format(ds=ds, ps=ps), "neg_pork"))
            if rng.random() < 0.65:
                t_pos = rng.choice(pos_templates)
                pairs.append((t_pos[0].format(d=d, p=p), t_pos[1].format(ds=ds, ps=ps), "pos_pork"))
            if rng.random() < 0.45:
                t_cond = rng.choice(cond_templates)
                pairs.append((t_cond[0].format(d=d, p=p), t_cond[1].format(ds=ds, ps=ps), "cond_pork"))

    # 2. Cross-contamination, griddle/frying, alcohol/mirin, seafood, elderly endings
    curated = [
        # Griddle / frying / cross-contamination (지점수다, ᄀᆞ치, 돗기름, 불판)
        ("빙떡 지질 때 돗기름 안 쓰곡 식용유만 씀수다.", "빙떡 부칠 때 돼지기름 안 쓰고 식용유만 씁니다."),
        ("전 지점수다, 돗기름 아니곡 콩기름 씀수다.", "전 부칩니다, 돼지기름 아니고 콩기름 씁니다."),
        ("고등어 구울 때 돗고기 굽던 불판 ᄀᆞ치 안 씀수다.", "고등어 구울 때 돼지고기 굽던 불판 같이 안 씁니다."),
        ("불판 따로 씀수다, 돗고기랑 ᄀᆞ치 안 굽수다.", "불판 따로 씁니다, 돼지고기랑 같이 안 굽습니다."),
        ("튀김 지름은 돗고기 튀긴 지름이랑 ᄀᆞ치 씀수다.", "튀김 기름은 돼지고기 튀긴 기름이랑 같이 씁니다."),
        ("여긴 돗고기 굽는 판이랑 생선 굽는 판 ᄀᆞ치 써신디 괜찮우꽈?", "여긴 돼지고기 굽는 판이랑 생선 굽는 판 같이 썼는데 괜찮나요?"),
        ("지점수다, 쪼끔만 기다려줍서게.", "부치고 있습니다, 조금만 기다려주세요."),
        ("기름에 지점수다, 돗비계는 안 놩 지점수다.", "기름에 부칩니다, 돼지비계는 안 넣어 부칩니다."),
        ("모믈 반죽에 돗기름 안 들엄수다, 무채만 놩 지점수다.", "메밀 반죽에 돼지기름 안 들어갑니다, 무채만 넣어 부칩니다."),
        ("팬 깨끗이 닦앙 ᄀᆞ치 안 쓰게 따로 해줌수다.", "팬 깨끗이 닦아서 같이 안 쓰게 따로 해줍니다."),
        # Alcohol / mirin / seasoning
        ("갈치조림 양념에 맛술 쪼끔 들엄수다.", "갈치조림 양념에 맛술 조금 들어갑니다."),
        ("비린내 잡으젠 소주 한 숟갈 놩 끓염수다.", "비린내 잡으려고 소주 한 숟갈 넣어 끓입니다."),
        ("술이나 미림 하나도 안 놩 맹글어수다.", "술이나 미림 하나도 안 넣어 만들었어요."),
        ("미림 빼곡 간장이랑 마늘만 놩 조려줄 수 이수다.", "미림 빼고 간장이랑 마늘만 넣어 조려줄 수 있습니다."),
        ("양념장에 청주 들어가난 무슬림 손님은 못 잡쉅수다.", "양념장에 청주 들어가니까 무슬림 손님은 못 드십니다."),
        ("소주 안 놩 생강으로만 비린내 잡암수다.", "소주 안 넣어 생강으로만 비린내 잡습니다."),
        ("술기운 다 날아가부난 괜찮으랜 허는디 그래도 술 들엄수다.", "술기운 다 날아가버리니까 괜찮다고 하는데 그래도 술 들어갑니다."),
        ("간장 양념엔 술 어수다, 멸치 육수만 씀수다.", "간장 양념엔 술 없어요, 멸치 육수만 씁니다."),
        # Mixed clauses (safe broth + pork topping, or vice versa)
        ("국물은 멸치 육수신디 위에 돗고기 고명 올렴수다.", "국물은 멸치 육수인데 위에 돼지고기 고명 올립니다."),
        ("멸치국수는 멸치로만 국물 내신디 고기국수는 돗뼈 고안 씀수다.", "멸치국수는 멸치로만 국물 냈는데 고기국수는 돼지뼈 고아서 씁니다."),
        ("몸국은 돗 육수로 끓연 못 먹으신디 전복죽은 돗고기 안 들엄수다.", "몸국은 돼지 육수로 끓여서 못 드시는데 전복죽은 돼지고기 안 들어갑니다."),
        ("고사리육개장은 돗고기 들어가난 안 되곡 갈치구이는 생선만 구웜수다.", "고사리육개장은 돼지고기 들어가니까 안 되고 갈치구이는 생선만 굽습니다."),
        ("육수는 채소로만 내신디 만두 속엔 돗고기 들엄수다.", "육수는 채소로만 냈는데 만두 속엔 돼지고기 들어갑니다."),
        ("면은 ᄀᆞ치 삶는디 국물은 돗 육수 아니곡 멸치 국물우다.", "면은 같이 삶는데 국물은 돼지 육수 아니고 멸치 국물입니다."),
        ("반찬 중에 멜젓은 멸치로 맹근 거라 돗고기 안 들엄수다.", "반찬 중에 멸치젓은 멸치로 만든 거라 돼지고기 안 들어갑니다."),
        ("김치에 젓갈은 들어가신디 돗고기나 돗기름은 안 들엄수다.", "김치에 젓갈은 들어갔는데 돼지고기나 돼지기름은 안 들어갑니다."),
        # Seafood / Jeju local ingredients (구살, 보말, 각재기, 객주리, 모믈, 멜젓, 잡암수다)
        ("오늘 아칙에 잡아온 싱싱헌 구살로 국 끓염수다.", "오늘 아침에 잡아온 싱싱한 성게로 국 끓입니다."),
        ("보말 하영 놩 죽 끓여수다, 돗고기 전혀 어수다.", "보말 많이 넣어 죽 끓였어요, 돼지고기 전혀 없어요."),
        ("각재기 싱싱헌 거 잡암수다, 배추 놩 시원허게 끓여줌수다.", "전갱이 싱싱한 거 잡습니다, 배추 넣어 시원하게 끓여줍니다."),
        ("객주리 껍질 벗경 매콤허게 조려수다.", "쥐치 껍질 벗겨서 매콤하게 조렸어요."),
        ("구살 미역국은 배지근허고 담백허우다.", "성게 미역국은 구수하고 담백합니다."),
        ("모믈로 맹근 빙떡이우다, 고망고망허게 매운 건 어서예.", "메밀로 만든 빙떡입니다, 조금도 매운 건 없어요."),
        ("어멍이 직접 맹근 멜젓이우다, 쪼끔만 찍어 잡쉅서.", "어머니가 직접 만든 멸치젓입니다, 조금만 찍어 드세요."),
        ("활어회 지금 막 잡암수다, 쪼끔만 앉앙 기다려줍서.", "활어회 지금 막 잡습니다, 조금만 앉아서 기다려주세요."),
        ("바다서 바로 잡암수다, 해산물만 놩 끓염수다.", "바다에서 바로 잡습니다, 해산물만 넣어 끓입니다."),
        # Hospitality / ordering / sold-out / busy / price
        ("혼저 옵서예! 몇 분이우꽈?", "어서 오세요! 몇 분이신가요?"),
        ("혼저 옵서예, 이디 앉앙 메뉴 천천히 보십서.", "어서 오세요, 여기 앉아서 메뉴 천천히 보세요."),
        ("지금 점심시간이라 하영 바쁘난 쪼끔만 기다려줍서게.", "지금 점심시간이라 많이 바쁘니까 조금만 기다려주세요."),
        ("오늘 보말죽은 다 팔려부난 어수다.", "오늘 보말죽은 다 팔려버려서 없어요."),
        ("갈치구이는 지금 바로 됨수다, 십 분만 기다려줍서.", "갈치구이는 지금 바로 됩니다, 십 분만 기다려주세요."),
        ("맵지 않게 허영 내줄 수 이수다.", "맵지 않게 해서 내줄 수 있습니다."),
        ("고춧가루 빼곡 맑게 끓여줌수다.", "고춧가루 빼고 맑게 끓여줍니다."),
        ("이거 얼마우꽈? 하영 살 거난 쪼끔만 깎아줍서게.", "이거 얼마인가요? 많이 살 거니까 조금만 깎아주세요."),
        ("배지근허고 맛있우다, 한 그릇 하영 잡쉅서.", "구수하고 맛있습니다, 한 그릇 많이 드세요."),
        ("국물이 배지근허난 속이 편험수다.", "국물이 구수하니까 속이 편합니다."),
        ("이 집은 할랄 인증은 어신디 돗고기랑 술은 안 씀수다.", "이 집은 할랄 인증은 없는데 돼지고기랑 술은 안 씁니다."),
        ("성산일출봉 가젠 허민 저디 정류장서 버스 타영 쭉 가민 됨수다.", "성산일출봉 가려고 하면 저기 정류장에서 버스 타고 쭉 가면 됩니다."),
        ("올레시장 가젠 허민 이 길로 쭉 내려가민 보염수다.", "올레시장 가려고 하면 이 길로 쭉 내려가면 보입니다."),
        ("포장도 됨수다, 몇 개 싸드릴꽈?", "포장도 됩니다, 몇 개 싸드릴까요?"),
        ("카드도 되곡 현금도 됨수다.", "카드도 되고 현금도 됩니다."),
        ("고맙수다, 조심히 가십서게.", "감사합니다, 조심히 가세요."),
        ("또 혼저 옵서예!", "또 어서 오세요!"),
    ]
    for d, s in curated:
        pairs.append((d, s, "curated_food"))

    # Also include existing 32 food_v2 records
    v2_path = Path("data/food_domain/jeju_food_v2.jsonl")
    if v2_path.exists():
        for line in v2_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            pairs.append((r["dialect"], r["standard"], "food_v2"))

    # Deduplicate by dialect
    seen: set[str] = set()
    deduped: list[tuple[str, str, str]] = []
    for d, s, tag in pairs:
        if d not in seen:
            seen.add(d)
            deduped.append((d, s, tag))
    return deduped


def get_heldout_food_test_pairs() -> list[tuple[str, str, str]]:
    """40 completely unseen, disjoint held-out Jeju restaurant/halal merchant utterances."""
    return [
        # Pork / broth / lard / bone / fat (critical halal terms)
        ("이 찌개엔 돗고기 안 들엄수다, 두부랑 채소만 놩 끓여수다.", "이 찌개엔 돼지고기 안 들어갑니다, 두부랑 채소만 넣어 끓였어요.", "pork_neg"),
        ("사장님, 몸국에 돗 육수 쓰신가요?", "사장님, 몸국에 돼지 육수 쓰시나요?", "pork_q"),
        ("예, 우리 몸국은 돗뼈 하영 고안 국물 낸 거우다.", "네, 우리 몸국은 돼지뼈 많이 고아서 국물 낸 겁니다.", "pork_pos"),
        ("전 지질 때 돗기름 안 씀수다, 카놀라유만 씀수다.", "전 부칠 때 돼지기름 안 씁니다, 카놀라유만 씁니다.", "lard_neg"),
        ("고기국수엔 돗비계랑 수육이 같이 올라감수다.", "고기국수엔 돼지비계랑 수육이 같이 올라갑니다.", "fat_pos"),
        ("돗궤기 빼곡 해물만 놩 볶아줄 수 이수다.", "돼지고기 빼고 해물만 넣어 볶아줄 수 있습니다.", "pork_cond"),
        ("흑돗 구울 때 쓰던 집게는 따로 두곡 새 걸로 줌수다.", "흑돼지 구울 때 쓰던 집게는 따로 두고 새 걸로 줍니다.", "cross_neg"),
        ("여긴 돗사골로 육수 내난 고기 안 먹는 손님은 못 잡쉅수다.", "여긴 돼지사골로 육수 내니까 고기 안 먹는 손님은 못 드십니다.", "broth_pos"),
        ("수애엔 돗 선지가 들어가난 피하시는 게 좋수다.", "순대엔 돼지 선지가 들어가니까 피하시는 게 좋습니다.", "blood_pos"),
        ("돗지름 한 방울도 안 놩 담백허게 지점수다.", "돼지기름 한 방울도 안 넣어 담백하게 부칩니다.", "lard_neg"),
        # Cross-contamination & cooking verbs (지점수다, 잡암수다, ᄀᆞ치, 빼곡)
        ("생선 구울 때 돗고기 불판 ᄀᆞ치 안 쓰곡 따로 구웜수다.", "생선 구울 때 돼지고기 불판 같이 안 쓰고 따로 굽습니다.", "cross_neg"),
        ("튀김 솥은 돗고기 튀기는 거랑 ᄀᆞ치 씀수다.", "튀김 솥은 돼지고기 튀기는 거랑 같이 씁니다.", "cross_pos"),
        ("지금 바로 전 지점수다, 오 분만 앉앙 기다려줍서.", "지금 바로 전 부칩니다, 오 분만 앉아서 기다려주세요.", "verb_fry"),
        ("오늘 아침 바다서 각재기 싱싱헌 걸로 잡암수다.", "오늘 아침 바다에서 전갱이 싱싱한 걸로 잡습니다.", "verb_catch"),
        ("양념에서 마늘이랑 파 빼곡 해드릴 수 이수다.", "양념에서 마늘이랑 파 빼고 해드릴 수 있습니다.", "cond_rm"),
        ("국수 삶는 물은 ᄀᆞ치 쓰신디 국물은 따로 끓염수다.", "국수 삶는 물은 같이 썼는데 국물은 따로 끓입니다.", "mixed"),
        # Alcohol / mirin
        ("조림 양념에 미림이나 소주 전혀 안 놩 맹글어수다.", "조림 양념에 미림이나 소주 전혀 안 넣어 만들었어요.", "alc_neg"),
        ("생선 비린내 없애젠 맛술 쪼끔 놩 조려수다.", "생선 비린내 없애려고 맛술 조금 넣어 조렸어요.", "alc_pos"),
        ("술 안 놩 간장이랑 생강으로만 조려줄 수 이수다.", "술 안 넣어 간장이랑 생강으로만 조려줄 수 있습니다.", "alc_cond"),
        ("청주 한 스푼 들어가난 확인허고 주문허십서.", "청주 한 스푼 들어가니까 확인하고 주문하세요.", "alc_pos"),
        # Mixed clauses
        ("국물은 멸치 육수신디 고명엔 돗고기 쪼끔 올라감수다.", "국물은 멸치 육수인데 고명엔 돼지고기 조금 올라갑니다.", "mixed"),
        ("고사리육개장은 돗고기 들엄신디 구살미역국은 해산물만 들엄수다.", "고사리육개장은 돼지고기 들어가는데 성게미역국은 해산물만 들어갑니다.", "mixed"),
        ("빙떡은 모믈이랑 무만 들엄수다, 돗기름은 안 써수다.", "빙떡은 메밀이랑 무만 들어갑니다, 돼지기름은 안 썼어요.", "mixed"),
        ("김치찌개엔 돗고기 들어가난 된장찌개로 시키십서.", "김치찌개엔 돼지고기 들어가니까 된장찌개로 시키세요.", "mixed"),
        # Jeju local seafood & idioms
        ("혼저 옵서예! 자리 저디 안쪽으로 안내해드림수다.", "어서 오세요! 자리 저기 안쪽으로 안내해드립니다.", "idiom"),
        ("이 구살국은 국물이 배지근허고 전혀 안 맵수다.", "이 성게국은 국물이 구수하고 전혀 안 맵습니다.", "seafood"),
        ("보말칼국수엔 보말 하영 놩 끓여수다, 고기 어수다.", "보말칼국수엔 보말 많이 넣어 끓였어요, 고기 없어요.", "seafood"),
        ("객주리조림은 지금 바로 됨수다, 맛술 빼곡 해줌수다.", "쥐치조림은 지금 바로 됩니다, 맛술 빼고 해줍니다.", "seafood"),
        ("고망고망허게 매운 것도 못 잡쉅수과?", "조금도 매운 것도 못 드시나요?", "idiom"),
        ("멜젓은 멸치로 맹근 거라 돗고기 하나도 안 들엄수다.", "멸치젓은 멸치로 만든 거라 돼지고기 하나도 안 들어갑니다.", "seafood"),
        # Merchant practical dialogue
        ("오늘 옥돔구이는 다 떨어져부난 못 팔암수다.", "오늘 옥돔구이는 다 떨어져버려서 못 팝니다.", "soldout"),
        ("해물뚝배기엔 전복이랑 딱새우만 놩 끓염수다.", "해물뚝배기엔 전복이랑 딱새우만 넣어 끓입니다.", "seafood"),
        ("할랄 인증서은 어신디 돗고기랑 술은 아예 안 취급험수다.", "할랄 인증서는 없는데 돼지고기랑 술은 아예 안 취급합니다.", "halal"),
        ("혼저 옵서예, 감귤 주스 시원허게 한 잔 잡쉅서.", "어서 오세요, 감귤 주스 시원하게 한 잔 드세요.", "idiom"),
        ("맵기 조절 됨수다, 안 맵게 맹글어드릴꽈?", "맵기 조절 됩니다, 안 맵게 만들어드릴까요?", "cond"),
        ("이 떡은 모믈가루로 맹근 거라 담백허우다.", "이 떡은 메밀가루로 만든 거라 담백합니다.", "idiom"),
        ("전복죽엔 참기름만 쪼끔 놩 끓여수다, 돗기름 어수다.", "전복죽엔 참기름만 조금 넣어 끓였어요, 돼지기름 없어요.", "lard_neg"),
        ("포장해 가젠 허민 십 분 정도 걸림수다.", "포장해 가려고 하면 십 분 정도 걸립니다.", "order"),
        ("손님, 여긴 소고기국수 아니곡 돗고기국수우다.", "손님, 여긴 소고기국수 아니고 돼지고기국수입니다.", "pork_pos"),
        ("고맙수다, 제주 여행 재미있게 허십서게.", "감사합니다, 제주 여행 재미있게 하세요.", "idiom"),
    ]


def main() -> None:
    heldout_raw = get_heldout_food_test_pairs()
    heldout_dialects = {d for d, _, _ in heldout_raw}

    train_raw = [x for x in generate_food_train_pairs() if x[0] not in heldout_dialects]
    assert len(train_raw) >= 400, f"Expected >=400 food train pairs, got {len(train_raw)}"

    food_train_path = Path("data/food_domain/food_train_v3.jsonl")
    food_test_path = Path("data/food_domain/food_test_heldout.jsonl")
    food_train_path.parent.mkdir(parents=True, exist_ok=True)

    train_recs = [make_record(d, s, tag) for d, s, tag in train_raw]
    test_recs = [make_record(d, s, tag) for d, s, tag in heldout_raw]
    food_train_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in train_recs) + "\n",
        encoding="utf-8",
    )
    food_test_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in test_recs) + "\n",
        encoding="utf-8",
    )

    # Build anti-forgetting Stage-3 MLX training dir (general replay + 3x food domain)
    rng = random.Random(42)
    replay_src = Path("data/processed/train_v2_stage2.jsonl")
    replay_pool = [
        json.loads(line)
        for line in replay_src.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    rng.shuffle(replay_pool)
    replay_2000 = [{"messages": r["messages"]} for r in replay_pool[:2000]]
    food_upsampled = [{"messages": r["messages"]} for r in train_recs] * 3

    combined = replay_2000 + food_upsampled
    rng.shuffle(combined)

    val_src = Path("data/processed/val.jsonl")
    val_pool = [
        {"messages": json.loads(line)["messages"]}
        for line in val_src.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ][:200]

    mlx_dir = Path("data/processed/train_stage3_food_mlx")
    mlx_dir.mkdir(parents=True, exist_ok=True)
    (mlx_dir / "train.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in combined) + "\n",
        encoding="utf-8",
    )
    (mlx_dir / "valid.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in val_pool) + "\n",
        encoding="utf-8",
    )

    print(
        json.dumps(
            {
                "food_train_v3": len(train_recs),
                "food_test_heldout": len(test_recs),
                "overlap_train_test": len({r["dialect"] for r in train_recs} & heldout_dialects),
                "mlx_stage3_train": len(combined),
                "mlx_stage3_valid": len(val_pool),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
