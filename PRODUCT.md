# JejuHufs Product Truth

## What It Is
A calm, 3-step mobile web app for Muslim travelers visiting local Jeju restaurants and traditional markets (Dongmun Market, Olle Market, old town eateries).

## Core 3-Step User Flow
1. **Scan Menu Board**: Photograph/scan a Jeju dialect menu board (`몸국`, `고기국수`, `멸치국수`, `빙떡`, `객주리조림`, `구살국`) to get immediate first-pass dietary status (Avoid / Verify / Safe) powered by a Jeju culinary RAG DB.
2. **Tap Dish -> Suspect-Ingredient Questions**: Instead of asking *"Is this halal?"* (which local elderly merchants cannot answer), the app suggests the exact hidden-ingredient questions for that specific dish (e.g. `멸치국수` -> *"Is pork broth mixed in?"*, `빙떡` -> *"Is pork lard used on the griddle?"*).
3. **Ammiya <-> Jeju Dialect Interpreter**: The traveler taps a suggested question or asks in Arabic Ammiya (Gulf / Egypt / Levant) or SE Asian languages; the app presents clean Jeju dialect / polite Korean to the merchant. When the merchant replies freely in Jeju dialect, our on-device Jeju SLM (`Qwen3-0.6B/4B`) decodes it, translates it back to Ammiya (RTL), and updates the dish status live — while strictly blocking uncertified `حلال` overclaims.

## Aesthetic & Brand Direction
- **Apple HIG clarity & restraint**: ultra-clean, generous whitespace, calm neutral surfaces, crisp typography, zero AI slop (no emoji-as-icons, no decorative gradients, no cluttered dashboards).
- **Jeju signature companion**: a minimalist, friendly Dol Hareubang character guiding the traveler warmly without visual noise.
