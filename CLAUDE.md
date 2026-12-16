# AI-Based Lost and Found System (LFMS): project handoff

This is the AAUP Computer Systems Engineering senior project (Senior 1 now, Senior 2 next).
This file explains the whole project, so a new teammate or a new Claude session can pick it up.
Claude Code reads this file automatically when it is opened in this folder.

## Working rules for the team and for Claude

- **Language:** talk to the team in Palestinian Arabic. Code, comments and report text are in English. Explain step by step and keep it simple.
- **Report values:** the report contains only chosen or measured values. Never put assumed numbers in it. Mark unknowns as `[ ]` until they are measured.
- **Formatting:** report formatting and numbering are fixed at the very end, not now.
- **Secrets:**
  - Real accounts live in `lfms_backend/seed_users.json`. It is gitignored.
  - Never put passwords in code or chat. Never commit `seed_users.json`, `lfms.db`, `uploads/` or `.venv/`.
- **University accounts are a core security feature.** Every report, claim and locker opening is tied to a real, identifiable student, so any misuse traces straight back to its owner. There is no anonymous use and no open sign-up; keep it that way and highlight this in the report.
- **Microsoft 365 login is built and works on the Android emulator (2026-12-07); not tried on a real phone.** The app `LFMS` is registered in the team's own Entra tenant (multitenant; client ID in `app/config.py` and `lib/services/microsoft_sign_in.dart`). Entra needs the redirect URI `edu.aaup.lfms://auth` under "Mobile and desktop applications". `POST /auth/microsoft` verifies the ID token (`app/microsoft.py`) and creates a student on first sign-in.
  - **The AAUP tenant check is on by default** (`MS_TENANT_ID` in `app/config.py`, decided 2026-12-07), so only accounts issued by the university sign in, and admins may also use Microsoft login. Highlight this in the report.
- **Tests:**
  - After changing code, run the tests: backend `pytest`, app `flutter test` and `flutter analyze`.
  - After adding a package or asset, do a full Stop + Run of the app; hot reload is not enough.

## Folder contents

| Path | What it is |
|---|---|
| `lfms_app/` | Flutter app (students and admin), Flutter 3.41.x |
| `lfms_backend/` | FastAPI backend (SQLAlchemy, SQLite for now, PostgreSQL later) |
| `New folder/LFMS Senior 1 Report.docx` | Chapters 1-3 laid out in the older team's report format (built 2026-12-16 from CH 1+2.docx; names filled, student IDs blank) |
| `New folder/CH 1+2.docx` | The report (chapters 1, 2 and most of 3: hardware, circuits, sequence diagrams, ERD, 3.1.10 algorithms). Older versions sit next to it as `CH 1+2 - before ....docx` |
| `diagrams/` | Sources of the report's diagrams: `algorithms/flowcharts.py` (8 flowcharts), `er_diagram.py`, `sequence_1_found_item_registration.py`; each writes a PNG and a `.drawio` |
| GitHub | `wajeehjabribrahim/Senior` (branch `main`) holds the report (`CH 1+2.docx`) and `diagrams/`. The code is not there yet |
| `Smart-Donation-Box-Using-Computer-Vision senior 1 (1).docx` | An older team's report, given by the supervisor as a reference for structure |
| `Ch2/` | Related-work research |
| `lfms_proposal.docx` | Original proposal |
| `locker_wiring_realistic.jpg` | Old wiring picture; its power wiring is wrong (see Hardware below) |

## Supervisor changes (2026-12-03), override the flow below where they differ

- **Storage:** the supervisor asked for category slots (phone, wallet, watch, card, glasses). **The team decided (2026-12-16) to keep the original design: one locker and one station** (see Hardware below). Not yet agreed with the supervisor.
- **No NLP:** no free text to understand; everything is questions with ready-made answers. This replaces the dialect reader, mCLIP text matching and free descriptions.
- **AI:** the supervisor says a CNN is enough: category and attribute classifiers (transfer learning, MobileNetV2 proposed; ResNet50 and EfficientNet for comparison) and photo similarity. Verification becomes multiple-choice questions.
- **Dataset (started):** target about 1500-2000 photos, which needs many different items (about 6-8 per type), split by item. Collected with `lfms_backend/ai_lab/photos/server.py` (phone page; types and choices in `photos/schema.json`) into `ai_lab/dataset/cnn/` (gitignored). Never photograph real personal data on cards.
- **Report section 3.1.10 and its flowcharts were updated to the CNN + choice-questions design (2026-12-16)**; backup `New folder/CH 1+2 - before cnn.docx`. Sections 3.2-3.7 (specifications, standards, constraints, alternatives, requirements, test plan) were written the same day, in `New folder/CH 1+2.docx`. The ERD and both sequence diagrams were updated too (old versions in `diagrams/before_cnn/`). The use case diagram and chapter 1 were updated too. The code and the text below still describe the old design.

## How the system works (agreed flow)

1. **Owner reports a lost item** in the app. The owner picks a category and answers questions. A photo is optional. **Decision (2026-12-02): the category questions stay optional, as they are today**; only the category and the description (10+ characters) are required. (Considered and dropped: required questions with a "not sure" answer. Real group posts are one line, item + place, so if the classmates' descriptions turn out too weak to match, revisit this.)
2. **Finder reports a found item** in the app first, with only the category, place, date and a short description (agreed 2026-11-30; the detailed per-category questions moved to the station as a fallback).
3. **The finder goes to the Smart Station**, a Raspberry Pi with a camera and a screen next to the locker.
   - The screen shows a per-session (dynamic) QR. The finder scans it with the app.
   - If the finder has a found report, the station screen shows which angle to photograph. The finder presses the **physical button** on the station to take each photo. Pressing it again during the [ ] s preview retakes the photo. After the last angle the finder taps Done in the app.
   - **Attribute confirmation:** a vision-language model (Qwen2.5-VL, on the server) extracts the brand, model, colours, printed text and distinctive marks from the photos. The finder marks each fact correct / wrong / edit in the app and can add marks in free text. Only confirmed facts are kept; they are secret (finder and admins only) and become the answer key for verification.
   - **Fallback:** if the model fails or takes longer than [ ] s, the app shows the fixed per-category questions (`seed.py`) and the finder's answers become the answer key. No admin needed.
   - The finder then puts the item in the locker.
   - If the locker is full, this is shown **only on the station screen**, and the finder is told to hand the item to the office. The app's next-steps screen must not mention it.
4. **AI matching runs on the server, not on the Pi.**
   - It filters by category, then ranks by embedding cosine similarity.
   - Owners usually have no photo, so the main match is the owner's **text description against the found item's photo** (CLIP-style). Image-to-image matching is used only when the owner adds a photo.
5. **Owner verification.**
   - The owner is only told "your item may be here, continue to verification". The item photo is never shown.
   - The owner answers open questions built from templates using only the finder-confirmed facts. Questions are never yes/no and never reveal their answer. Colour and location are picked from a full list.
   - Answers are normalised: Arabic letter forms, Arabic-Indic digits (٣٠٨ = 308), brand names written in Arabic letters (ايفون = Apple) and a Palestinian dialect dictionary (no Arabizi: our students write Arabic or English; the Arabizi code in `answer_slots.py` is unused and can be removed). Rules then extract the facts, and fixed rules decide match / mismatch / unclear (`ai_lab/answer_slots.py`). A language model may only extract facts, never reject.
   - A contradiction on a key fact rejects the claim. [ ] matches with no contradiction approve it. Otherwise the owner gets another question, and when none are left the claim goes to an admin.
6. **Pickup.**
   - The owner scans the **fixed QR on the locker**. That QR only identifies the locker; it is not a credential.
   - The backend authorizes the owner and sends the unlock command to the ESP32.
   - Pickup then calls `mark_found_collected()`, which thanks the finder.
7. **Unclaimed items.** After a configurable number of days (2–3; the exact value is not decided), unclaimed items go to the admin and the archive. An admin can open any locker by scanning its QR.

### Status of the questions: built vs only designed

| Part | State |
|---|---|
| Lost form: 3 common questions (colour, brand, marks) + per-category ones, 10 categories, Arabic and English | **Built**, but every question is optional; only the description (10+ characters) and the category are required |
| Found form | **Still the old flow** in the code: category questions are asked and the choice ones are required. The agreed flow (category, place, optional room, date, short description only) is **not built** |
| Station: VLM extraction, finder confirms (correct / wrong / edit), fallback to the fixed questions | **Designed** (report 3.1.10.3, flowchart). No code, no `FoundFact` table. The extraction itself is tested in `ai_lab/extract_attributes.py` |
| Owner verification (open template questions, rules decide) | **Designed**. The reader and rules are in `ai_lab/answer_slots.py` and tested, but not wired into the app or backend. `Claim`/`ClaimAnswer` exist in the models in their old form, with no endpoints |

**Scale:** the project has one locker and one station. A real deployment would have several per faculty, so the design must allow many lockers and stations.

**Wiring:** the Pi and the ESP32 are **not wired together**. Both talk to the backend over Wi-Fi: the Pi over HTTPS, the ESP32 over MQTT with TLS and a token. Only the backend authorizes an unlock.

## Hardware (decided; parts not bought yet)

**Station:**
- Raspberry Pi 4 Model B 4GB with the official 15W USB-C power supply and a microSD card.
- USB camera and LED lighting.
- The team's existing **ordinary HDMI monitor**. It is **not a touchscreen**, so it needs a micro-HDMI to HDMI cable.
- **Capture button** (agreed 2026-11-30): a plain momentary push button on the front of the station, with no LED (dropped; the screen tells the finder when to press). It is wired between a Pi GPIO pin and GND, uses the internal pull-up and software debounce. One press captures; a press during the preview retakes. It works only in an active session started by the station QR scan. The model is not bought yet.
- Starting the session (QR scan), Done, and confirming the extracted facts go through the phone app.

**Locker:**
- ESP32 and a **fail-secure 12V slam-latch solenoid lock** (angled tongue). It relocks when the door is pushed shut. Keep a manual key.
- **There is no reed switch and no load cell.** Both were removed, so the system cannot detect a door left open. The report states this as a limitation.
- **Switching circuit:**
  - An IRLZ44N logic-level MOSFET switches the lock's low side (not an IRF520).
  - The gate is driven from GPIO26 through a 220Ω resistor, with a 10kΩ pull-down.
  - A 1N5819 flyback diode sits across the lock.
  - The unlock pulse lasts a few seconds, with a timeout.
- **Power:**
  - A 12V adapter feeds an inline fuse and a 470µF/25V capacitor.
  - An LM2596 buck converter, set to 5V **before** connecting, feeds the ESP32 VIN.
  - The Pi has its own supply and is electrically separate from the locker.
- **Enclosure:** wood (plywood or MDF) with a service compartment and the fixed locker QR on the door.
- **Values to finalize:** the fuse rating and the PSU current depend on the lock you actually buy. Check its datasheet and measure its current, then fill in the values.
- **Known problems in `CH 1+2.docx`:**
  - Section 3.1.2 now has two separate circuit images (Smart Station, Smart Locker); the old diagram with the swapped power is gone. Labels still wrong in the station image: "7 Inch LCD Screen" (we use the ordinary HDMI monitor), a 64GB microSD (report says 32 GB) and a Logitech webcam (not chosen). In the locker image, the buck IN- is not drawn to GND.
  - The 3D figure doesn't match the text.
  - Some text describes app screens that no longer exist: "How it works", "My Claims", user registration, and the "UniConnect" name.

## AI plan

- Start with pretrained models only and compare them: DINOv2-small, CLIP, MobileNetV2, ResNet50 and EfficientNet.
- Filter by category, then use cosine similarity. With several photos, combine scores using max or mean.
- Set thresholds on real data, not guessed.
- **Dataset:** 20–30 items with 5–10 photos each, with IDs like `BAG_001`. Split train and test by item. Today there are only 2 items (`CALC_001`, `CALC_002`). Classmates' descriptions come from `ai_lab/collect/server.py` (owner sessions from memory, plus blind/informed impostor sessions that measure how often a non-owner is accepted). `ai_lab/dataset/LFMS_Synthetic_Dataset_Examples.xlsx` is a **synthetic** example file (20 items, 100 owner-style descriptions, 80 templated impostor attempts, a dialect dictionary): used only as a development set for the reader and as a format guide. Its labels are unreliable and its impostor answers are templated, so never take an accuracy or FAR number from it.
- **Metrics:** precision, recall, F1, Top-K accuracy and time.
- Use a Siamese network or fine-tuning only if time remains.
- `ai_lab/dataset/item random reports/` holds screenshots of real AAUP Facebook/WhatsApp posts. It is a **language reference only** (dialect, Arabic-Indic digits, brand names in Arabic letters, very short posts), not a benchmark. It contains personal data (ID cards, names, phone numbers): keep it local, never commit it, never copy names or numbers, and don't send it to external services.
- The Hugging Face dataset `University_CommonLostItems` was checked and is **not useful**: it is a 37 GB subset of Google Open Images (15 generic classes, object-detection labels, objects small in busy scenes), not lost-item photos.

### Measured so far in `ai_lab/` (2 items only: indications, not final results)

- **Attribute extraction** (Qwen2.5-VL, our prompt): 3B on the laptop GPU (4-bit, RTX 3050 Ti 4 GB) takes about 23 s per item; 7B on a Kaggle T4 x2 about 57 s per item (without model loading). The 7B read the brand, model and the orange/blue keys correctly and invented nothing big; the 3B still invented marks (a missing button, a missing battery cover). A self-check pass on the 3B could not separate real marks from invented ones, which is why the finder confirms the facts.
- **Judging answers written in dialect** (55 answers we wrote, plus 33 written after the rules were frozen): a language model judging alone got 67% (3B) and 75% (7B) and accepted wrong answers (8 of 24 and 3 of 24). The word-list rules got 100% on the first set (written with them, so biased) and 82% on the new set, with **zero wrong accepts**; what they did not understand came out "unclear". So: the model only extracts, the rules decide.
- These numbers come from answers we wrote ourselves. Redo them with classmates' descriptions before using any of them in the report.

## Backend: `lfms_backend/`

**Run:**

```powershell
cd lfms_backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy seed_users.example.json seed_users.json   # then set names/passwords/roles
$env:LFMS_JWT_SECRET = "a-long-random-string"
.venv\Scripts\uvicorn app.main:app --reload
```

- API docs are at http://127.0.0.1:8000/docs.
- Tests: `.venv\Scripts\python -m pytest -q`.
- There are no migrations yet. After a schema change, delete the dev `lfms.db`.
- To reach the server from a real phone, run uvicorn with `--host 0.0.0.0`, put the phone on the same Wi-Fi and allow port 8000 in the firewall.

**Accounts:** there is no sign-up. Accounts mimic ready-made university accounts.
- They are loaded on startup from `seed_users.json`.
- Each entry has an email (only `@student.aaup.edu` or `@aaup.edu`), `full_name`, a password of 8+ characters, and a role (`student` or `admin`).
- A restart applies changes to the name, role **and password**.

**Key files:**

| File | Role |
|---|---|
| `app/models.py` | All tables and status values |
| `app/seed.py` | 10 categories with per-category questions (bilingual), 19 campus places plus "other", demo station `ST-01` and locker `LK-01` |
| `app/reports_common.py` | Shared answer and place validation |
| `app/routers/lost_reports.py`, `found_reports.py` | Create a report, list my reports, report details. Found answers are visible only to the finder and admins. |
| `app/images.py` | Lost-report photos: JPG/PNG checked by magic bytes, max 5 MB, max 3 per report, stored in `uploads/` |
| `app/status_rules.py` | Which status changes an admin may make |
| `app/handover.py` | `mark_found_collected()` is **the only place** that closes a found report. It frees the locker and creates a "thank you" notification for the finder. |
| `app/routers/admin.py`, `admin_stats.py` | Admin lists (filters: status, category, place), status changes, statistics |
| `app/routers/admin_lockers.py` | `POST /admin/lockers/open` with a QR; returns the item inside and logs a `LockerEvent` |
| `app/locker_commands.py` | `send_unlock()` is **the only place** to wire the ESP32/MQTT. It returns `False` for now, and the app then says "not connected" instead of claiming the locker opened. |
| `app/routers/notifications.py` | In-app notifications (bilingual); no push yet |
| `app/ai/embeddings.py`, `matching.py` | Pretrained models (dinov2, clip, mclip for Arabic, resnet50, mobilenetv2) to embeddings, and cosine ranking. Needs `requirements-ai.txt` |
| `app/ai/service.py` | AI matching in the backend, run as background tasks: a lost report (mclip text, DINOv2 owner photos) against found items' station photos (CLIP, DINOv2) of the same category. Creates `Match` rows (method text/image/both), moves the lost report to `possible_match`, notifies the owner. On when the AI packages are installed (`LFMS_AI_ENABLED`); thresholds in `config.py` are PROVISIONAL until measured |
| `app/routers/admin_ai.py` | Station stand-in: admin uploads a found item's photos (`registered` → `captured`, starts matching); view station photos; list/rerun a lost report's matches; `/admin/ai/status` |
| `ai_lab/` | `evaluate.py` compares the models on our own photos (phone photos stand in for the station); `search.py` tries one search. The photo protocol is in `ai_lab/README.md`. `ai_lab/collect/server.py` is a local phone page that collects descriptions of our test items from classmates (anonymous, from memory) into `dataset/descriptions.csv`; `evaluate_descriptions.py` measures them (Top-1/Top-3/MRR) |

**Locker QR format:** `LFMS-LOCKER:<code>`, for example `LFMS-LOCKER:LK-01`. Typing just `LK-01` also works.

**Statuses:**
- Found report: `registered`, `captured`, `in_locker`, `reserved`, `collected`, `at_office`, `archived`.
- Lost report: `open`, `possible_match`, `verifying`, `cancelled`.

## App: `lfms_app/` (Flutter)

- **Run:** `flutter pub get`, then `flutter run --dart-define=API_BASE_URL=http://<server>:8000`. The Android emulator default is `10.0.2.2`.
- **Tests:** `flutter test` uses `test/fake_backend.dart`, a mock HTTP server, so it needs no real server. Then run `flutter analyze`.
- **Design:**
  - Based on a Figma file.
  - Colors: maroon `#9A0000`, green `#1E8A3C`, red `#D0101F`, ink `#1F2937`, muted `#6B7280`, background `#F5F5F5`.
  - Fonts: Inter, and Almarai for Arabic.
  - The logo is `assets/images/aaup_logo_trimmed.png`.
- **Languages:** English and Arabic (RTL). Strings are in `lib/l10n/app_strings.dart`. The language toggle is saved with shared_preferences.

**Screens built:**
- `login_screen.dart`: the Microsoft button first; a link opens the email + password form (admins and test accounts from `seed_users.json`). The web build has no Microsoft button and shows the form. Only AAUP domains are accepted, and the backend checks this too.
- `home_screen.dart` (students): three cards for lost, found and "My reports", plus a notification bell.
- `report_form_screen.dart`: one form for both lost and found reports, with a category, questions, place and date. Lost reports can have up to 3 photos. After a listed place (a faculty or area) is chosen, a small **optional** field (`roomField`) takes the hall or room, e.g. "Hall 305"; it is stored in `location` and shown after the place ("Near the Faculty of Engineering · Hall 305"). For "Other place" the same text is the required place description (`locationField`).
- `found_next_steps_screen.dart`: tells the finder what to do at the station.
- `my_reports_screen.dart`: Lost and Found tabs with status chips and a details screen. Admins reuse it to see the reporter and the secret answers.
  - Admin extras on the details screen: **Add station photo** on a found item (camera/gallery, stands in for the station until it is built; starts AI matching), and an **AI matches** card on a lost report.
- `admin_home_screen.dart`, with three tabs:
  - Statistics (`admin_stats_view.dart`).
  - Found and Lost lists, with filters and one button per allowed status change.
  - An "Open locker" button.
- `locker_scan_screen.dart`: the admin scans a locker QR (`mobile_scanner`) or types the code.
- `notifications_screen.dart`.

**Services:** `api_client.dart`, `auth_service.dart` (token in secure storage), `reports_service.dart`, `notifications_service.dart`, `photo_picker.dart`.

**Running on an iPhone** needs a Mac to build. The options are:
- Codemagic (cloud macOS build) plus Sideloadly on Windows with a free Apple ID. The install expires after 7 days.
- Codemagic plus TestFlight, which needs the $99/year Apple Developer account.

## Still to do (roughly in order)

0. **Questions and data (next):**
   - Change the found form and backend to the agreed flow (no category questions in the form).
   - Add the models from the new ERD: `FoundFact`, the new `ClaimAnswer`; add `clip_embedding`/`dino_embedding`, `text_embedding` and `Match.method` to the report's ERD only if they differ from `models.py`.
   - Collect the real dataset: 20–30 items (several similar ones per category) with station-style photos, then descriptions from classmates, then run `ai_lab/evaluate_descriptions.py` and set the thresholds from the data.
1. **Station flow:**
   - A dynamic station QR.
   - An app screen that controls the capture (capture, retake, done).
   - Pi software: camera, screen, the capture button, and upload of the photos to the backend.
   - The finder's confirmation screen (extracted facts: correct / wrong / edit) with the fixed-questions fallback.
2. **Owner pickup:** the owner scans the locker QR, the backend authorizes, and the backend calls `mark_found_collected()`.
3. **ESP32 firmware** and MQTT, wired into `send_unlock()`.
4. **AI service:**
   - Done: embeddings and matching in the backend (`app/ai/service.py`).
   - Measure thresholds with `ai_lab/` on the full dataset and set them in `config.py`.
   - The station will upload photos itself instead of the admin endpoint.
   - The ownership verification flow: questions from templates, the rules in `answer_slots.py`, approve / reject / more questions / admin.
5. **Remaining items:**
   - Auto-archive after the unclaimed period.
   - Notify the owner when an admin closes a lost report.
   - Cancel or edit a report.
   - Push notifications (FCM).
   - Forgot password.
6. **Report:**
   - Finish the hardware section and fix the circuit diagram.
   - Add the measured values.
   - The report now lives in `New folder/CH 1+2.docx`. Section 3.1.10 ALGORITHMS DESIGN (8 algorithms, each with a flowchart) is written. The flowcharts come from `diagrams/algorithms/flowcharts.py`, which writes a PNG and a `.drawio` file for each.
   - ERD (3.1.9) redrawn by `diagrams/er_diagram.py` (PNG + .drawio; the script checks for lines through boxes). Report ERD changes: new `FoundFact` (finder-confirmed facts and fallback answers, optional question_id), `FoundAnswer` removed, images have `clip_embedding` + `dino_embedding`, `LostReport.text_embedding`, `Match.method`, `ClaimAnswer` = fact_id / question / answer / verdict, `Claim.verification_score` removed. The backend `app/models.py` does NOT have these yet (FoundFact, ClaimAnswer changes); build them with the verification flow.
   - Sequence diagram 1 is drawn by `diagrams/sequence_1_found_item_registration.py` (photos first, then the locker check).
   - 3.1.10.9 Neural Network Background (ANN, CNN, Vision Transformer, why embeddings; figures from `diagrams/nn_background.py`) was added 2026-12-03; Pretrained Models is now 3.1.10.10. Its citations are `[ref]` placeholders.
   - Write the rest of chapter 3 (specifications, standards, constraints, alternatives, requirements), then do the formatting at the end.
