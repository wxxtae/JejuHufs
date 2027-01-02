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
            self.assertEqual(len(ext["explore"]), 6)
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
            self.assertEqual(len(ext["explore"]), 6)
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
        self.assertEqual(len(ext["explore"]), 6)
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
        }
        expected_active_explore_ids = expected_ids - {"dongmun_snack"}
        self.assertEqual(set(CURATED_EXPLORE_VENDORS.keys()), expected_ids)

        for lang in ("ar_msa", "ar_gulf", "ar_egypt", "ar_levant", "id", "ms", "en", "ko"):
            explore = get_rafiq_extensions(lang)["explore"]
            self.assertEqual([sp["id"] for sp in explore[:2]], ["dongmun_market", "olle_market"])
            seen_ids: set[str] = set()
            for sp in explore:
                if sp["id"] in ("dongmun_market", "olle_market"):
                    details = sp.get("details")
                    self.assertIsInstance(details, dict, f"Missing market details for {sp['id']} ({lang})")
                    for field in ("address", "hours", "parking_transit", "zones", "specialties", "muslim_note"):
                        self.assertTrue(details.get(field), f"Missing {field} for {sp['id']} ({lang})")
                        self.assertNotIn("حلال", details[field])
                curated = sp.get("curated_vendors", [])
                self.assertTrue(curated, f"Missing curated_vendors for {sp['id']} ({lang})")
                for v in curated:
                    seen_ids.add(v["vendor_id"])
                    self.assertNotIn("حلال", v["tag"])
                    self.assertNotIn("حلال", v["pitch"])
                    self.assertNotIn("حلال", v["reference_label"])
            self.assertEqual(seen_ids, expected_active_explore_ids)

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

            for asset_path in ("/tokens.css", "/assets/foods/bingtteok.webp"):
                with urlopen(f"http://127.0.0.1:{port}{asset_path}", timeout=5) as resp:
                    self.assertIn("public, max-age=86400", resp.headers.get("Cache-Control", ""))
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
