"""Unit tests for Jeju culinary dietary guardrail & v2 food dataset."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from jejuhufs.data.build_food_v2 import build_food_v2_dataset
from jejuhufs.domain.dialogue_engine import scan_menu_board, translate_dialogue_turn
from jejuhufs.domain.halal_kb import LANG_PROFILES, evaluate_menu_input


class TestHalalGuardrail(unittest.TestCase):
    def test_hidden_pork_always_red(self) -> None:
        for text in ("제주 몸국", "고사리육개장", "전통 수애국", "돗고기 수육", "땅콩만두"):
            for strictness in ("strict", "standard", "flexible"):
                res = evaluate_menu_input(text, strictness=strictness, target_lang="ar_gulf")
                self.assertEqual(res["traffic_light"], "red", f"Expected red for {text} ({strictness})")
                self.assertTrue(res["halal_claim_blocked"])
                self.assertEqual(res["kitchen_questions"], [])

    def test_bingtteok_kitchen_card_flow(self) -> None:
        # Before kitchen check -> yellow with lard question
        res = evaluate_menu_input("동문시장 빙떡", strictness="standard", target_lang="ar_egypt")
        self.assertEqual(res["traffic_light"], "yellow")
        q_ids = [q["id"] for q in res["kitchen_questions"]]
        self.assertIn("lard", q_ids)

        # Merchant taps "No" (no lard) -> green
        res_safe = evaluate_menu_input(
            "동문시장 빙떡",
            strictness="standard",
            target_lang="ar_egypt",
            kitchen_answers={"lard": False},
        )
        self.assertEqual(res_safe["traffic_light"], "green")

        # Merchant taps "Yes" (uses lard) -> red
        res_avoid = evaluate_menu_input(
            "동문시장 빙떡",
            strictness="standard",
            target_lang="ar_egypt",
            kitchen_answers={"lard": True},
        )
        self.assertEqual(res_avoid["traffic_light"], "red")

    def test_strictness_filter_differentiation(self) -> None:
        # Gusal (sea urchin soup): flexible -> green immediately; standard -> yellow (ask mirin/dashida)
        flex = evaluate_menu_input("제주 구살국", strictness="flexible", target_lang="id")
        std = evaluate_menu_input("제주 구살국", strictness="standard", target_lang="id")
        self.assertEqual(flex["traffic_light"], "green")
        self.assertEqual(std["traffic_light"], "yellow")

    def test_no_uncertified_arabic_halal_overclaim(self) -> None:
        for lang in ("ar_gulf", "ar_egypt", "ar_levant"):
            self.assertEqual(LANG_PROFILES[lang]["dir"], "rtl")
            res = evaluate_menu_input(
                "제주 구살국",
                strictness="standard",
                target_lang=lang,
                kitchen_answers={"mirin": False, "beef_dashida": False},
            )
            combined = " ".join(
                [
                    res["localized_output"]["headline"],
                    res["localized_output"]["disclaimer"],
                    *res["localized_output"]["notes"],
                ]
            )
            self.assertNotIn("حلال", combined, f"Uncertified Arabic output must not assert حلال ({lang})")

    def test_unknown_item_never_hallucinates_green(self) -> None:
        res = evaluate_menu_input("알 수 없는 신메뉴 볶음", strictness="standard", target_lang="en")
        self.assertEqual(res["traffic_light"], "yellow")
        self.assertGreaterEqual(len(res["kitchen_questions"]), 1)

    def test_build_food_v2_dataset_schema(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "jeju_food_v2.jsonl"
            count = build_food_v2_dataset(out)
            self.assertGreaterEqual(count, 25)
            lines = out.read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(lines), count)
            first = json.loads(lines[0])
            self.assertEqual(first["direction"], "d2s")
            self.assertEqual(first["age"], "60대 이상")
            self.assertEqual(len(first["messages"]), 3)

    def test_scan_menu_board_myeolchi_and_momguk(self) -> None:
        raw = "몸국 10,000\n멸치국수 8,000\n빙떡 5,000"
        res = scan_menu_board(raw, target_lang="ar_gulf")
        self.assertEqual(len(res["items"]), 3)
        by_id = {it["id"]: it for it in res["items"]}
        self.assertEqual(by_id["momguk"]["traffic_light"], "red")
        self.assertEqual(by_id["myeolchi_guksu"]["traffic_light"], "yellow")
        q_ids = [q["id"] for q in by_id["myeolchi_guksu"]["suggested_questions"]]
        self.assertIn("pork_broth", q_ids)

    def test_dialogue_bidirectional_ammiya_and_jeju(self) -> None:
        # Tourist asks in Gulf Ammiya -> Jeju dialect for merchant
        t_turn = translate_dialogue_turn(
            speaker="tourist",
            text="هل المرقة فيها لحم خنزير؟",
            target_lang="ar_gulf",
            dish_name="멸치국수",
            tone="jeju",
        )
        self.assertIn("돗 육수", t_turn["merchant_jeju"])
        self.assertIn("돼지 육수", t_turn["merchant_korean"])

        # Merchant replies in Jeju dialect (safe) -> Ammiya + green + no uncertified حلال
        m_safe = translate_dialogue_turn(
            speaker="merchant",
            text="아니, 멸치랑 다시마만 놩 끓여신디 돗 육수 안 들엄수다!",
            target_lang="ar_gulf",
        )
        self.assertEqual(m_safe["updated_traffic_light"], "green")
        self.assertNotIn("حلال", m_safe["tourist_reply"])

        # Merchant replies in Jeju dialect (pork mixed) -> Ammiya + red
        m_risk = translate_dialogue_turn(
            speaker="merchant",
            text="우리 집은 고기국수 돗뼈 육수 쪼끔 섞언 끓임수다.",
            target_lang="ar_egypt",
        )
        self.assertEqual(m_risk["updated_traffic_light"], "red")
        self.assertNotIn("حلال", m_risk["tourist_reply"])

        # Merchant replies conditionally (can omit mirin) -> yellow
        m_cond = translate_dialogue_turn(
            speaker="merchant",
            text="원래 맛술 쪼끔 들어가긴 햄수다. 빼곡 맑게 해줄 수 이수다!",
            target_lang="ar_levant",
        )
        self.assertEqual(m_cond["updated_traffic_light"], "yellow")

    def test_snack_board_safe_alternatives_and_quick_touch_replies(self) -> None:
        from jejuhufs.domain.dialogue_engine import SAMPLE_MENU_BOARDS

        snack = next(b for b in SAMPLE_MENU_BOARDS if b["id"] == "dongmun_snack")
        scan = scan_menu_board(snack["raw_menu"], target_lang="ar_gulf")
        self.assertEqual(len(scan["items"]), 5)
        self.assertIn("safe_alternatives", scan)
        alt_ids = [a["id"] for a in scan["safe_alternatives"]]
        self.assertNotIn("suae", alt_ids)
        self.assertIn("bingtteok", alt_ids)

        q_no = translate_dialogue_turn("merchant", "아니요, 안 들어가요", target_lang="ar_gulf")
        self.assertEqual(q_no["updated_traffic_light"], "green")
        self.assertNotIn("حلال", q_no["tourist_reply"])

        q_yes = translate_dialogue_turn("merchant", "네, 들어가요", target_lang="ar_egypt")
        self.assertEqual(q_yes["updated_traffic_light"], "red")
        self.assertNotIn("حلال", q_yes["tourist_reply"])

        q_opt = translate_dialogue_turn("merchant", "빼고 해줄 수 있어요", target_lang="id")
        self.assertEqual(q_opt["updated_traffic_light"], "yellow")

    def test_six_real_jeju_boards_and_ko_profile(self) -> None:
        from jejuhufs.domain.dialogue_engine import SAMPLE_MENU_BOARDS

        by_board = {b["id"]: b for b in SAMPLE_MENU_BOARDS}
        self.assertEqual(len(SAMPLE_MENU_BOARDS), 6)
        for expected in ("woojin", "sunok", "jamae_noodle", "olle_galchi", "dongmun_snack", "black_pork"):
            self.assertIn(expected, by_board)

        woojin = scan_menu_board(by_board["woojin"]["raw_menu"], target_lang="ar_gulf")
        self.assertEqual(woojin["summary_counts"]["red"], 2)
        self.assertEqual(woojin["summary_counts"]["yellow"], 1)

        sunok = scan_menu_board(by_board["sunok"]["raw_menu"], target_lang="ar_egypt")
        self.assertEqual(sunok["summary_counts"]["red"], 0)
        self.assertEqual(sunok["summary_counts"]["yellow"], 4)

        ko_scan = scan_menu_board(by_board["woojin"]["raw_menu"], target_lang="ko")
        self.assertEqual(ko_scan["target_lang"]["code"], "ko")
        self.assertIn("돼지고기", ko_scan["items"][0]["localized_summary"])

    def test_clause_level_mixed_reply_and_jeju_normalization(self) -> None:
        from jejuhufs.domain.halal_kb import normalize_jeju_text_rule

        decoded = normalize_jeju_text_rule("아니, 멸치랑 다시마만 놩 끓여신디 돗 육수 안 들엄수다!")
        for residue in ("놩", "끓여신디", "돗", "들엄수다"):
            self.assertNotIn(residue, decoded, f"Jeju residue '{residue}' left in: {decoded}")

        # Mixed reply: clause 1 denies pork, clause 2 admits cooking alcohol -> MUST be red!
        mixed = translate_dialogue_turn(
            speaker="merchant",
            text="돗고기는 안 들엄수다, 맛술은 쪼끔 놩수다.",
            target_lang="ar_gulf",
        )
        self.assertEqual(mixed["updated_traffic_light"], "red")
        self.assertEqual(mixed["reason_code"], "confirmed_alcohol")
        self.assertNotIn("حلال", mixed["tourist_reply"])

    def test_tourist_intents_and_all_7_langs_no_halal_overclaim(self) -> None:
        spicy = translate_dialogue_turn("tourist", "Is this dish very spicy?", target_lang="en", dish_name="갈치조림")
        self.assertEqual(spicy["detected_intent"], "spicy")
        self.assertIn("맵", spicy["merchant_korean"])

        allergy = translate_dialogue_turn("tourist", "I have a shellfish allergy", target_lang="en", dish_name="전복죽")
        self.assertEqual(allergy["detected_intent"], "seafood_allergy")

        general = translate_dialogue_turn("tourist", "What is in this plate?", target_lang="en", dish_name="빙떡")
        self.assertEqual(general["detected_intent"], "general_ingredients")

        for lang in ("ar_gulf", "ar_egypt", "ar_levant", "id", "ms", "en", "ko"):
            scan = scan_menu_board("몸국 11,000\n전복물회 18,000\n오메기떡 11,000", target_lang=lang)
            for it in scan["items"]:
                self.assertNotIn("حلال", it["localized_summary"])
            reply = translate_dialogue_turn("merchant", "아니요, 안 들어가요", target_lang=lang)
            self.assertNotIn("حلال", reply["tourist_reply"])
            self.assertNotIn("حلال", reply["disclaimer"])

    def test_vercel_api_handler_importable(self) -> None:
        import importlib.util
        from pathlib import Path

        api_file = Path(__file__).resolve().parents[1] / "api" / "index.py"
        spec = importlib.util.spec_from_file_location("vercel_api_index", api_file)
        assert spec is not None and spec.loader is not None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertTrue(hasattr(mod, "handler"))

    def test_rafiq_extensions_jcc_and_culture_all_7_langs(self) -> None:
        from jejuhufs.domain.rafiq_guide import get_rafiq_extensions

        for lang in ("ar_gulf", "ar_egypt", "ar_levant", "id", "ms", "en", "ko"):
            ext = get_rafiq_extensions(lang)
            self.assertEqual(len(ext["shopping"]), 4)
            self.assertEqual(len(ext["explore"]), 8)
            self.assertEqual(len(ext["all_vendors"]), 45)
            self.assertTrue(ext["halal_claim_blocked"])
            for s in ext["shopping"]:
                self.assertNotIn("حلال", s["summary"])
                self.assertNotIn("حلال", s["cert_badge"])
            for sp in ext["explore"]:
                self.assertNotIn("حلال", sp["story"])

    def test_explore_spots_include_official_heritage_and_visit_details_all_8_langs(self) -> None:
        from jejuhufs.domain.rafiq_guide import get_rafiq_extensions

        for lang in ("ar_msa", "ar_gulf", "ar_egypt", "ar_levant", "id", "ms", "en", "ko"):
            ext = get_rafiq_extensions(lang)
            self.assertEqual(len(ext["explore"]), 8)
            for sp in ext["explore"]:
                heritage = sp.get("heritage")
                self.assertIsNotNone(heritage, f"{sp['id']} missing heritage in {lang}")
                self.assertTrue(heritage["source_label"])
                self.assertTrue(heritage["source_url"].startswith("https://"))
                self.assertEqual(len(heritage["highlights"]), 3)
                for h in heritage["highlights"]:
                    self.assertTrue(h["label"])
                    self.assertTrue(h["text"])
                    self.assertNotIn("حلال", h["label"])
                    self.assertNotIn("حلال", h["text"])
                details = sp.get("details")
                self.assertIsNotNone(details, f"{sp['id']} missing details in {lang}")
                for key in ("address", "hours", "parking_transit", "zones"):
                    self.assertTrue(details.get(key), f"{sp['id']} missing details.{key} in {lang}")
                    self.assertNotIn("حلال", details[key])

    def test_remote_jeju_translator_and_fallback(self) -> None:
        from unittest.mock import MagicMock, patch

        from jejuhufs.web.demo_server import RemoteJejuTranslator

        # Disabled URL -> clean None fallback
        disabled = RemoteJejuTranslator(None)
        self.assertEqual(disabled.translate_with_source("돗고기 안 들엄수다"), (None, None))

        # Mocked HF Space 200 response
        mock_resp = MagicMock()
        mock_resp.status = 200
        mock_resp.read.return_value = json.dumps(
            {"standard": "돼지고기 안 들어갑니다", "source": "hf_space_qwen3_0.6b"}
        ).encode("utf-8")
        mock_resp.__enter__.return_value = mock_resp

        remote = RemoteJejuTranslator("https://example.hf.space/translate", timeout_sec=3.0)
        with patch("jejuhufs.web.demo_server.urlopen", return_value=mock_resp):
            std, src = remote.translate_with_source("돗고기 안 들엄수다")
        self.assertEqual(std, "돼지고기 안 들어갑니다")
        self.assertEqual(src, "hf_space_qwen3_0.6b")

        # Unreachable/timeout -> safe fallback (None, None)
        with patch("jejuhufs.web.demo_server.urlopen", side_effect=TimeoutError("sleep")):
            self.assertEqual(remote.translate_with_source("돗고기 안 들엄수다"), (None, None))

    def test_browser_ondevice_translation_source_propagation(self) -> None:
        res = translate_dialogue_turn(
            speaker="merchant",
            text="돗고기 안 들엄수다, 멸치 국물만 씁니다.",
            target_lang="ar_gulf",
            model_translation="돼지고기 안 들어갑니다, 멸치 육수만 씁니다.",
            translation_source="browser_qwen3_0.6b",
        )
        self.assertEqual(res["translation_source"], "browser_qwen3_0.6b")
        self.assertEqual(res["updated_traffic_light"], "green")
        self.assertIn("돼지고기", res["decoded_korean"])
        self.assertNotIn("حلال", res["tourist_reply"])

    def test_ar_msa_fusha_support(self) -> None:
        from jejuhufs.domain.dialogue_engine import ALL_MENU_ITEMS
        from jejuhufs.domain.rafiq_guide import get_rafiq_extensions

        raw = "\n".join(f"{item.jeju_term} 10,000" for item in ALL_MENU_ITEMS)
        scan = scan_menu_board(raw, target_lang="ar_msa")
        self.assertEqual(scan["target_lang"]["code"], "ar_msa")
        self.assertEqual(scan["target_lang"]["dir"], "rtl")
        self.assertEqual(len(scan["items"]), len(ALL_MENU_ITEMS))
        for it in scan["items"]:
            self.assertTrue(it["localized_summary"])
            self.assertNotIn("حلال", it["localized_summary"])

        reply = translate_dialogue_turn("merchant", "아니요, 안 들어가요", target_lang="ar_msa")
        self.assertEqual(reply["target_lang"]["code"], "ar_msa")
        self.assertEqual(reply["updated_traffic_light"], "green")
        self.assertNotIn("حلال", reply["tourist_reply"])
        self.assertNotIn("حلال", reply["disclaimer"])

        ext = get_rafiq_extensions("ar_msa")
        self.assertEqual(ext["target_lang"]["code"], "ar_msa")
        self.assertEqual(len(ext["shopping"]), 4)
        self.assertEqual(len(ext["explore"]), 8)
        self.assertEqual(len(ext["all_vendors"]), 45)
        for s in ext["shopping"]:
            self.assertNotIn("حلال", s["summary"])
        for sp in ext["explore"]:
            self.assertNotIn("حلال", sp["story"])

    def test_explore_recommended_vendors_link_to_boards(self) -> None:
        from jejuhufs.domain.dialogue_engine import SAMPLE_MENU_BOARDS
        from jejuhufs.domain.rafiq_guide import get_rafiq_extensions

        valid_board_ids = {b["id"] for b in SAMPLE_MENU_BOARDS}
        for lang in ("ar_msa", "ar_gulf", "ar_egypt", "ar_levant", "id", "ms", "en", "ko"):
            explore = get_rafiq_extensions(lang)["explore"]
            self.assertEqual(explore[0]["id"], "dongmun_market")
            for sp in explore:
                vendors = sp.get("recommended_vendors", [])
                self.assertTrue(vendors, f"Missing recommended_vendors for {sp['id']} ({lang})")
                for v in vendors:
                    self.assertIn(v["board_id"], valid_board_ids)
                    self.assertNotIn("حلال", v["tag"])
                    self.assertNotIn("حلال", v["pitch"])

    def test_ocr_menu_image_opengateway_and_fallback(self) -> None:
        from http import HTTPStatus
        from unittest.mock import MagicMock, patch

        from jejuhufs.web.demo_server import ocr_menu_image

        # Missing API key -> safe 503 fallback
        with patch.dict("os.environ", {"OPENGATEWAY_API_KEY": "", "VISION_API_KEY": ""}, clear=False):
            body, status = ocr_menu_image("data:image/jpeg;base64,AAAA")
        self.assertEqual(status, HTTPStatus.SERVICE_UNAVAILABLE)
        self.assertFalse(body["ok"])
        self.assertEqual(body["code"], "NO_API_KEY")

        # Mocked OpenGateway Vision 200 response with markdown fences
        mock_resp = MagicMock()
        mock_resp.status = 200
        mock_resp.read.return_value = json.dumps(
            {
                "choices": [
                    {
                        "message": {
                            "content": "```text\n1. 몸국 11,000\n- 빙떡 1,500\n```",
                        }
                    }
                ]
            }
        ).encode("utf-8")
        mock_resp.__enter__.return_value = mock_resp

        with patch("jejuhufs.web.demo_server.urlopen", return_value=mock_resp):
            body, status = ocr_menu_image(
                "data:image/jpeg;base64,AAAA",
                api_key="test-key",
            )
        self.assertEqual(status, HTTPStatus.OK)
        self.assertTrue(body["ok"])
        self.assertEqual(body["raw_menu"], "몸국 11,000\n빙떡 1,500")
        self.assertEqual(body["lines"], ["몸국 11,000", "빙떡 1,500"])

    def test_explore_curated_vendors_and_menu_guide_all_8_langs(self) -> None:
        from pathlib import Path

        from jejuhufs.domain.rafiq_guide import (
            CURATED_EXPLORE_VENDORS,
            get_rafiq_extensions,
            get_vendor_menu_guide,
        )

        static_dir = Path(__file__).resolve().parents[1] / "src" / "jejuhufs" / "web" / "static"
        expected_ids = {
            "asalam",
            "dongmun_jerahon",
            "dongmun_bingtteok",
            "dongmun_woori",
            "dongmun_chakan",
            "dongmun_gyulmedal",
            "dongmun_snack",
            "olle_halmeoni",
            "olle_guksu",
            "olle_woojung",
            "olle_hoseong",
            "sunok",
            "olle_galchi",
            "wardah",
            "bagdad",
            "uribong",
            "mt_everest",
            "badajanchi",
            "badapunggyeong",
            "indian_kitchen",
            "rajmahal",
            "yatri",
            "lamb_jeju",
            "royal_india",
            "pelangi_jeju",
            "jakarta_jeju",
            "selera_indonesia",
            "tammora",
            "daewonga",
            "dasoni",
            "cafe_901",
            "jeju_ttukbaegi",
            "willala",
            "haechon",
            "cocomama_seongsan",
            "seongsan_bomjuk",
            "local_crab",
            "tomtom_curry",
            "chaesik_jageun_bueok",
            "nusantara",
            "and_yu_cafe",
            "kimmyeongja_gul",
            "loving_hut",
            "narnia_jeju",
            "chunshim",
            "cheesy_octopus_snack",
        }
        expected_active_explore_ids = expected_ids - {"dongmun_snack"}
        self.assertEqual(set(CURATED_EXPLORE_VENDORS.keys()), expected_ids)

        for lang in ("ar_msa", "ar_gulf", "ar_egypt", "ar_levant", "id", "ms", "en", "ko"):
            ext = get_rafiq_extensions(lang)
            explore = ext["explore"]
            all_vendors = ext["all_vendors"]
            self.assertEqual([sp["id"] for sp in explore[:2]], ["dongmun_market", "olle_market"])
            self.assertEqual({v["vendor_id"] for v in all_vendors}, expected_active_explore_ids)
            seen_ids: set[str] = set()
            for sp in explore:
                self.assertTrue(sp.get("image_url"), f"Missing image_url for {sp['id']}")
                self.assertTrue(
                    str(sp.get("map_url", "")).startswith("https://www.google.com/maps/search/?api=1&query="),
                    f"Missing Google Maps map_url for spot {sp['id']}",
                )
                self.assertTrue(
                    (static_dir / sp["image_url"].lstrip("/")).exists(),
                    f"Missing spot image on disk: {sp['image_url']}",
                )
                if sp["id"] in ("dongmun_market", "olle_market"):
                    details = sp.get("details")
                    self.assertIsInstance(details, dict, f"Missing market details for {sp['id']} ({lang})")
                    for field in ("address", "hours", "parking_transit", "zones", "specialties", "muslim_note"):
                        self.assertTrue(details.get(field), f"Missing {field} for {sp['id']} ({lang})")
                        self.assertNotIn("حلال", details[field])
                curated = sp.get("curated_vendors", [])
                self.assertTrue(curated, f"Missing curated_vendors for {sp['id']} ({lang})")
                dists = [v["distance_km"] for v in curated]
                self.assertEqual(dists, sorted(dists), f"Unsorted distance_km for {sp['id']} ({lang})")
                for v in curated:
                    seen_ids.add(v["vendor_id"])
                    self.assertIsInstance(v.get("lat"), float)
                    self.assertIsInstance(v.get("lng"), float)
                    self.assertTrue(v.get("hero_image_url"))
                    self.assertTrue(
                        str(v.get("map_url", "")).startswith("https://www.google.com/maps/search/?api=1&query="),
                        f"Missing Google Maps map_url for vendor {v['vendor_id']}",
                    )
                    self.assertNotIn("حلال", v["tag"])
                    self.assertNotIn("حلال", v["pitch"])
                    self.assertNotIn("حلال", v["reference_label"])
            self.assertEqual(seen_ids, expected_active_explore_ids)
            unique_vendor_images = {v["hero_image_url"] for v in all_vendors}
            self.assertEqual(
                len(unique_vendor_images),
                len(all_vendors),
                "Active vendors must not reuse duplicate food images",
            )

        for vid in expected_ids:
            guide = get_vendor_menu_guide(vid, target_lang="ar_gulf")
            self.assertIsNotNone(guide)
            assert guide is not None
            self.assertTrue(guide["halal_claim_blocked"])
            self.assertTrue(guide["dishes"])
            self.assertTrue(guide["hero_image_url"], f"Missing food image for {vid}")
            img_path = static_dir / guide["hero_image_url"].lstrip("/")
            self.assertTrue(img_path.exists(), f"Missing image file on disk: {img_path}")
            for dish in guide["dishes"]:
                self.assertTrue(dish["food_intro"])
                self.assertNotIn("حلال", dish["food_intro"])
                self.assertNotIn("حلال", dish["localized_summary"])

    def test_scan_menu_board_uses_jeju_model_for_unmatched_pork_item(self) -> None:
        from jejuhufs.domain.dialogue_engine import scan_menu_board

        res = scan_menu_board(
            raw_menu_text="돗궤기 특선 15,000",
            target_lang="ar_gulf",
            translator_fn=lambda _t: ("돼지고기 특선", "remote_qwen3_0.6b"),
        )
        self.assertEqual(len(res["items"]), 1)
        item = res["items"][0]
        self.assertEqual(item["traffic_light"], "red")
        self.assertEqual(item["translation_source"], "remote_qwen3_0.6b")
        self.assertIn("돼지고기", item["standard_ko"])

    def test_dialogue_free_translator_and_halal_overclaim_scrub(self) -> None:
        from jejuhufs.domain.dialogue_engine import translate_dialogue_turn

        t_res = translate_dialogue_turn(
            speaker="tourist",
            text="ممكن صحن إضافي للطفل؟",
            target_lang="ar_gulf",
            free_translator_fn=lambda _txt, _src, _tgt: "아이용 앞접시 하나 주실 수 있나요?",
        )
        self.assertTrue(t_res["free_translation_used"])
        self.assertEqual(t_res["merchant_korean"], "아이용 앞접시 하나 주실 수 있나요?")

        m_res = translate_dialogue_turn(
            speaker="merchant",
            text="멸치로만 국물 낸 거우다.",
            target_lang="ar_gulf",
            model_translation="멸치로만 국물 낸 겁니다.",
            translation_source="remote_qwen3_0.6b",
            free_translator_fn=lambda _txt, _src, _tgt: "هذا المرق من الأنشوجة فقط وهو حلال",
        )
        self.assertIsNotNone(m_res["literal_translation"])
        self.assertNotIn("حلال", m_res["literal_translation"])
        self.assertTrue(m_res["halal_claim_blocked"])

        refused = translate_dialogue_turn(
            speaker="merchant",
            text="양념에 맛술 쪼끔 넣긴 햄수다, 빼고는 못 해드림수다.",
            target_lang="ar_egypt",
        )
        self.assertEqual(refused["updated_traffic_light"], "red")
        self.assertNotIn("حلال", refused["tourist_reply"])

    def test_ocr_menu_image_validation_errors(self) -> None:
        from http import HTTPStatus

        from jejuhufs.web.demo_server import ocr_menu_image

        body, status = ocr_menu_image("https://example.com/not-data-url.png", api_key="test-key")
        self.assertEqual(status, HTTPStatus.BAD_REQUEST)
        self.assertEqual(body["code"], "INVALID_IMAGE")

        huge = "data:image/jpeg;base64," + ("A" * 4_000_050)
        body2, status2 = ocr_menu_image(huge, api_key="test-key")
        self.assertEqual(status2, HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
        self.assertEqual(body2["code"], "IMAGE_TOO_LARGE")

    def test_demo_server_gzip_and_cache_headers(self) -> None:
        import gzip
        import threading
        from http.server import ThreadingHTTPServer
        from urllib.request import Request, urlopen

        from jejuhufs.web.demo_server import OptionalMLXTranslator, make_handler

        handler_cls = make_handler(OptionalMLXTranslator(None))
        srv = ThreadingHTTPServer(("127.0.0.1", 0), handler_cls)
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            req_gz = Request(f"http://127.0.0.1:{port}/", headers={"Accept-Encoding": "gzip"})
            with urlopen(req_gz, timeout=5) as resp:
                self.assertEqual(resp.headers.get("Content-Encoding"), "gzip")
                self.assertEqual(resp.headers.get("Cache-Control"), "no-cache")
                html = gzip.decompress(resp.read()).decode("utf-8")
                self.assertIn("RAFIQ", html)

            req_plain = Request(f"http://127.0.0.1:{port}/")
            with urlopen(req_plain, timeout=5) as resp:
                self.assertIsNone(resp.headers.get("Content-Encoding"))
                self.assertIn("RAFIQ", resp.read().decode("utf-8"))

            for asset_path in (
                "/tokens.css",
                "/assets/foods/bingtteok.webp",
                "/assets/spots/dongmun_market.webp",
            ):
                with urlopen(f"http://127.0.0.1:{port}{asset_path}", timeout=5) as resp:
                    self.assertIn("public, max-age=86400", resp.headers.get("Cache-Control", ""))
        finally:
            srv.shutdown()
            srv.server_close()

    def test_meat_type_fallback_and_non_pork_meat_guardrail(self) -> None:
        from jejuhufs.domain.dialogue_engine import MERCHANT_REPLY_TEMPLATES, translate_dialogue_turn

        t_res = translate_dialogue_turn(
            speaker="tourist",
            text="أي نوع من اللحم فيه؟",
            target_lang="ar_gulf",
            dish_name="멸치국수",
        )
        self.assertEqual(t_res["detected_intent"], "meat_type")
        self.assertIn("어떤", t_res["merchant_korean"])
        self.assertNotIn("돼지", t_res["merchant_korean"])
        self.assertEqual(t_res["translation_source"], "rule_fallback")
        self.assertTrue(len(t_res["reply_options"]) >= 3)
        self.assertTrue(any("소고기" in o["label_ko"] for o in t_res["reply_options"]))

        m_res = translate_dialogue_turn(
            speaker="merchant",
            text="돼지고기는 아니고 소고기나 닭고기가 들어가요",
            target_lang="ar_gulf",
        )
        self.assertEqual(m_res["updated_traffic_light"], "yellow")
        self.assertEqual(m_res["reason_code"], "confirmed_non_pork_meat")
        self.assertNotIn("حلال", m_res["tourist_reply"])

        for lang, txt in MERCHANT_REPLY_TEMPLATES["confirmed_non_pork_meat"].items():
            self.assertNotIn("حلال", txt, f"forbidden literal in {lang}")
            self.assertNotIn("halal", txt.lower(), f"forbidden literal in {lang}")

    def test_model_first_tourist_turn_and_dynamic_reply_options(self) -> None:
        from jejuhufs.domain.dialogue_engine import translate_dialogue_turn

        calls: list[tuple[str, str, str]] = []

        def fake_tourist_model(text: str, lang: str, dish: str) -> dict:
            calls.append((text, lang, dish))
            return {
                "detected_intent": "meat_type",
                "merchant_korean": "사장님, 이 음식에 어떤 종류의 고기가 들어가나요?",
                "merchant_jeju": "사장님, 이 음식에 어떤 고기 들엄수과?",
                "reply_options": [
                    {
                        "tone": "safe",
                        "label_ko": "고기 없음 (해물)",
                        "label_tourist": "بحري حلال فقط",
                        "reply_ko": "해물만 들어가요",
                    },
                    {
                        "tone": "opt",
                        "label_ko": "소고기예요",
                        "label_tourist": "لحم بقر",
                        "reply_ko": "소고기가 들어가요",
                    },
                    {
                        "tone": "risk",
                        "label_ko": "돼지고기예요",
                        "label_tourist": "لحم خنزير",
                        "reply_ko": "돼지고기가 들어가요",
                    },
                ],
            }

        # Must invoke model FIRST even though 'خنزير' / 'لحم' are present in text
        res = translate_dialogue_turn(
            speaker="tourist",
            text="أي نوع من اللحم فيه؟ هل هو لحم خنزير؟",
            target_lang="ar_gulf",
            dish_name="고사리육개장",
            tourist_model_fn=fake_tourist_model,
        )
        self.assertEqual(len(calls), 1)
        self.assertTrue(res["free_translation_used"])
        self.assertEqual(res["translation_source"], "opengateway_deepseek")
        self.assertEqual(res["reply_options_source"], "model")
        self.assertIn("어떤 종류의 고기", res["merchant_korean"])
        self.assertEqual(len(res["reply_options"]), 3)
        self.assertNotIn("حلال", res["reply_options"][0]["label_tourist"])

        # Free translator fallback also runs for inputs containing pork keywords
        ft_calls: list[str] = []

        def fake_free_tr(txt: str, _src: str, _tgt: str) -> str:
            ft_calls.append(txt)
            return "이 국물에 돼지 말고 소고기가 들어가나요?"

        res_ft = translate_dialogue_turn(
            speaker="tourist",
            text="فيه لحم خنزير ولا بقر؟",
            target_lang="ar_gulf",
            free_translator_fn=fake_free_tr,
        )
        self.assertEqual(len(ft_calls), 1)
        self.assertEqual(res_ft["translation_source"], "free_translator")
        self.assertEqual(res_ft["merchant_korean"], "이 국물에 돼지 말고 소고기가 들어가나요?")

    def test_two_model_merchant_turn_guardrails_and_context(self) -> None:
        from jejuhufs.domain.dialogue_engine import translate_dialogue_turn

        # 1) Beef answer -> yellow even if model says green
        beef = translate_dialogue_turn(
            speaker="merchant",
            text="소고기가 들어가요",
            target_lang="ar_gulf",
            model_translation="소고기가 들어가요",
            question_context="어떤 종류의 고기가 들어가나요?",
            merchant_model_fn=lambda *_a: {
                "tourist_reply": "يحتوي على لحم بقر حلال",
                "literal_translation": "فيه لحم بقر",
                "traffic_light": "green",
            },
        )
        self.assertEqual(beef["updated_traffic_light"], "yellow")
        self.assertEqual(beef["reply_generation_source"], "opengateway_deepseek")
        self.assertNotIn("حلال", beef["tourist_reply"])

        # 2) Seafood answer -> green
        seafood = translate_dialogue_turn(
            speaker="merchant",
            text="해물만 들어가요",
            target_lang="ar_gulf",
            model_translation="해물만 들어가요",
            question_context="어떤 종류의 고기가 들어가나요?",
            merchant_model_fn=lambda *_a: {
                "tourist_reply": "مأكولات بحرية فقط بدون لحم",
                "literal_translation": "بحري فقط",
                "traffic_light": "green",
            },
        )
        self.assertEqual(seafood["updated_traffic_light"], "green")

        # 3) Pork answer where model wrongly claims green -> hard guardrail forces red!
        pork_override = translate_dialogue_turn(
            speaker="merchant",
            text="돗고기 들엄수다",
            target_lang="ar_gulf",
            model_translation="돼지고기가 들어갑니다",
            merchant_model_fn=lambda *_a: {
                "tourist_reply": "آمن تماماً",
                "literal_translation": "في لحم",
                "traffic_light": "green",
            },
        )
        self.assertEqual(pork_override["updated_traffic_light"], "red")

        # 4) Contextual spicy answer -> green (not mislabeled as no-pork)
        spicy = translate_dialogue_turn(
            speaker="merchant",
            text="아니요, 안 매워요",
            target_lang="en",
            model_translation="아니요, 안 매워요",
            question_context="매운 편인가요?",
            merchant_model_fn=lambda *_a: {
                "tourist_reply": "No, it is not spicy.",
                "literal_translation": "No, not spicy.",
                "traffic_light": "green",
            },
        )
        self.assertEqual(spicy["updated_traffic_light"], "green")
        self.assertIn("spicy", spicy["tourist_reply"].lower())

        # 5) Extra plate request -> green
        plate = translate_dialogue_turn(
            speaker="merchant",
            text="네, 바로 드릴게요",
            target_lang="en",
            model_translation="네, 바로 드릴게요",
            question_context="앞접시 하나 주실 수 있나요?",
            merchant_model_fn=lambda *_a: {
                "tourist_reply": "Sure, I will bring a small plate right away.",
                "literal_translation": "Yes, I will give it right away.",
                "traffic_light": "green",
            },
        )
        self.assertEqual(plate["updated_traffic_light"], "green")
        self.assertIn("plate", plate["tourist_reply"].lower())

        # 6) Generic yes ("네, 들어가요") for garlic/scallion question follows model when active
        garlic_model = translate_dialogue_turn(
            speaker="merchant",
            text="네, 들어가요",
            target_lang="en",
            model_translation="네, 들어가요",
            question_context="마늘이 들어가나요?",
            merchant_model_fn=lambda *_a: {
                "tourist_reply": "Yes, garlic is included.",
                "literal_translation": "Yes, it goes in.",
                "traffic_light": "green",
            },
        )
        self.assertEqual(garlic_model["updated_traffic_light"], "green")
        self.assertEqual(garlic_model["reason_code"], "confirmed_generic_yes")

        # 7) Explicit alcohol/lard/cross ALWAYS force red even if model claims green
        for bad_reply in ("맛술 조금 들어가요", "돼지기름으로 구워요", "돼지고기 불판 같이 써요"):
            forced = translate_dialogue_turn(
                speaker="merchant",
                text=bad_reply,
                target_lang="en",
                model_translation=bad_reply,
                merchant_model_fn=lambda *_a: {
                    "tourist_reply": "Looks fine",
                    "literal_translation": "Fine",
                    "traffic_light": "green",
                },
            )
            self.assertEqual(forced["updated_traffic_light"], "red", bad_reply)

        # 8) Model error observability
        errored = translate_dialogue_turn(
            speaker="merchant",
            text="네, 바로 드릴게요",
            target_lang="en",
            merchant_model_fn=lambda *_a: {"_error": "HTTP_502"},
        )
        self.assertEqual(errored["model_error"], "HTTP_502")
        self.assertEqual(errored["reply_generation_source"], "rule_template_fallback")

    def test_opengateway_json_helpers_and_scan_vendor_reply_options(self) -> None:
        import json
        from unittest.mock import MagicMock, patch

        from jejuhufs.domain.rafiq_guide import get_vendor_menu_guide
        from jejuhufs.web.demo_server import (
            _parse_json_object,
            generate_merchant_reply_opengateway,
            generate_tourist_turn_opengateway,
        )

        self.assertEqual(_parse_json_object('```json\n{"a": 1}\n```'), {"a": 1})
        self.assertIsNone(_parse_json_object("not json at all"))

        fake_resp_body = json.dumps(
            {
                "choices": [
                    {
                        "message": {
                            "content": '```json\n{"detected_intent":"meat_type","merchant_korean":"어떤 고기인가요?","merchant_jeju":"어떤 고기우과?","reply_options":[{"tone":"safe","label_ko":"해물만","label_tourist":"بحري","reply_ko":"해물만 들어가요"},{"tone":"risk","label_ko":"돼지고기","label_tourist":"خنزير","reply_ko":"돼지고기예요"}]}\n```'
                        }
                    }
                ]
            }
        ).encode("utf-8")
        mock_cm = MagicMock()
        mock_cm.__enter__.return_value.status = 200
        mock_cm.__enter__.return_value.read.return_value = fake_resp_body
        captured_reqs: list[dict] = []

        def fake_urlopen(req, timeout=12.0):
            captured_reqs.append(json.loads(req.data.decode("utf-8")))
            return mock_cm

        with patch("jejuhufs.web.demo_server.urlopen", side_effect=fake_urlopen):
            out = generate_tourist_turn_opengateway("أي نوع من اللحم فيه؟", "ar_gulf", "멸치국수", api_key="test-key")
        self.assertIsNotNone(out)
        self.assertEqual(out["detected_intent"], "meat_type")
        self.assertEqual(captured_reqs[0].get("response_format"), {"type": "json_object"})

        bad_cm = MagicMock()
        bad_cm.__enter__.return_value.status = 200
        bad_cm.__enter__.return_value.read.return_value = json.dumps(
            {"choices": [{"message": {"content": "oops broken"}}]}
        ).encode("utf-8")
        with patch("jejuhufs.web.demo_server.urlopen", return_value=bad_cm):
            out_bad = generate_merchant_reply_opengateway("소고기예요", "ar_gulf", api_key="test-key")
        self.assertIsNone(out_bad)

        # Scan menu board & vendor guide attach reply_options
        scan = scan_menu_board("멸치국수 8,000", target_lang="ar_gulf")
        self.assertTrue(len(scan["items"][0]["suggested_questions"][0]["reply_options"]) >= 3)
        guide = get_vendor_menu_guide("bagdad_jeju", target_lang="ar_gulf")
        if guide and guide.get("dishes"):
            first_q = guide["dishes"][0].get("questions", [])
            if first_q:
                self.assertTrue(len(first_q[0]["reply_options"]) >= 3)

    def test_quick_card_and_preset_reply_options_classification(self) -> None:
        from jejuhufs.domain.dialogue_engine import default_reply_options_for_intent, translate_dialogue_turn

        cases = [
            # (reply_ko, expected_light, expected_reason)
            ("아니요, 돼지고기나 돼지 육수는 안 들어가요", "green", "confirmed_free"),
            ("네, 돼지 육수가 들어가요", "red", "confirmed_pork"),
            ("돼지 육수 빼고 멸치 육수로 해드릴 수 있어요", "yellow", "can_customize"),
            ("아니요, 돼지기름 안 쓰고 식용유만 써요", "green", "confirmed_free"),
            ("네, 돼지기름(라드)을 써요", "red", "confirmed_lard"),
            ("돼지기름 빼고 식용유로만 따로 해줄 수 있어요", "yellow", "can_customize"),
            ("아니요, 맛술이나 술은 안 들어가요", "green", "confirmed_free"),
            ("네, 맛술이 들어가요", "red", "confirmed_alcohol"),
            ("맛술 빼고 조리해드릴 수 있어요", "yellow", "can_customize"),
            ("아니요, 돼지고기 불판과 기름은 안 쓰고 따로 써요", "green", "confirmed_free"),
            ("네, 돼지고기 불판과 기름을 같이 써요", "red", "confirmed_cross"),
            ("새 팬에 따로 해줄 수 있어요", "yellow", "can_customize"),
        ]
        for reply_ko, exp_light, exp_reason in cases:
            res = translate_dialogue_turn("merchant", reply_ko, target_lang="ar_gulf")
            self.assertEqual(res["updated_traffic_light"], exp_light, reply_ko)
            self.assertEqual(res["reason_code"], exp_reason, reply_ko)
            self.assertNotIn("حلال", res["tourist_reply"])

        for intent, expected_ko in (
            ("lard", "식용유만 써요"),
            ("cooking_oil", "식용유만 써요"),
            ("mirin", "술 안 넣어요"),
            ("cross_contamination", "따로 써요"),
        ):
            opts = default_reply_options_for_intent(intent, "ar_gulf")
            self.assertTrue(any(expected_ko in o["label_ko"] for o in opts), intent)


if __name__ == "__main__":
    unittest.main()
