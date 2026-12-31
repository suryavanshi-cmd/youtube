# Channel Series Bible — Krishna Stories (Hindi & English)

Paired animated storytelling channels bringing Lord Krishna's stories to life in original 3D animation for **kids and adults watching together** — entertaining, emotionally gripping, and packed with a clear real-life lesson in every episode.

## 1. Paired Channels (`factory/channels.json`)
Because `explainer/brief.py` validates one language per channel ID, Hindi and English run as cleanly paired sibling channels sharing the same visual universe and episode scripts:

| Channel ID | Name | Language | Voice (Google Chirp 3 HD) | Free Draft Voice (`edge`) |
|---|---|---|---|---|
| `krishna_katha_hi` | Krishna Katha Hindi | `hi` | `hi-IN-Chirp3-HD-Puck` (warm storyteller) | `hi-IN-MadhurNeural` |
| `krishna_tales_en` | Krishna Tales English | `en` | `en-IN-Chirp3-HD-Puck` (warm Indian-English storyteller) | `en-IN-PrabhatNeural` |

Both channels default to `enabled: false` in `factory/channels.json` and upload **private** until reviewed and approved by the owner.

## 2. Dual-Layer Audience Promise (Kids + Adults)
- **For Kids (6–12):** Colorful 3D Vrindavan worlds, playful Bal Krishna moments, dramatic storms & miracles, simple visual storytelling, memorable hero moments.
- **For Adults (18–60):** Beneath every childhood *leela* sits a timeless Bhagavata Purana / Bhagavad Gita insight — humility over ego, courage against fear, protecting nature, inner stillness, true friendship.
- **Made-for-Kids flag:** Keep `made_for_kids: false` (general family audience, not exclusively under-13) so adult learners can comment, save, share, and receive end-screen recommendations, while keeping all visuals and language 100% family-safe.

## 3. Why Every Episode Is Tempting to Watch (Retention Architecture)
1. **0–3s Visual & Curiosity Hook:** Open mid-action with a surprising question or impossible visual (*"A 7-year-old boy lifted an entire mountain on ONE little finger… WHY?"* / *"सात साल के बच्चे ने एक उंगली पर पूरा पहाड़ क्यों उठाया?"*). Zero slow intros.
2. **Fast, Cinematic 3D Cuts (3.5–5.5s/scene):** Use `html:three_krishna` with dynamic orbiting/dollying cameras, pose changes (`makhan` → `flute` → `govardhan` → `dance` → `teach` → `bless`), and atmospheric shifts (golden sunrise → monsoon storm → glowing night sky).
3. **Mid-Story Twist / Micro-Hook:** Every 2nd scene bridges forward (*"लेकिन तभी आसमान काला हो गया…"*, *"Wait — what Yashoda saw next left her speechless!"*).
4. **The Takeaway Moment (`teach` / `quote_card`):** Distill the story into **one punchy life lesson** kids remember and adults want to share with family.
5. **Seamless Loop Outro:** Final line ties straight back into Scene 1's opening question.

## 4. Visual Identity (`html:three_krishna`)
- **Character:** Original procedural toon-shaded 3D Krishna (no external 3D assets, 100% code-generated in Three.js): sky-blue/royal-blue skin, iconic *morpankh* (peacock feather) crown, golden *tilak*, saffron-gold *pitambara* dhoti, *vaijayanti* garland, bamboo *bansuri* (flute).
- **Color Palette:** Deep Vrindavan indigo (`#0B102B`), Peacock teal (`#00C2D1`), Saffron gold (`#FFB703`), Warm lotus pink (`#FF6B9D`), Moonlight cream (`#FFF8E7`).
- **Music:** Procedural `epic` / `calm` / `playful` beds at 88–104 BPM in `G major` or `D minor` with ducking under narration.

## 5. Accuracy & Respect
- Every episode cites traditional textual sources (`https://` links to Bhagavata Purana / Mahabharata / Britannica / Wikipedia) in `sources`.
- Clearly attribute events to traditional scriptures (*"श्रीमद्भागवत पुराण की कथा के अनुसार"* / *"According to the Bhagavata Purana"*).
- Disclose AI voice & procedural 3D visuals transparently in descriptions.

## 6. First 10-Episode Roadmap
| Ep | Slug | Story | Life Lesson (Kids + Adults) | Status |
|---|---|---|---|---|
| 01 | `krishna-govardhan` | Lifting Govardhan Hill | True strength is humility & protecting nature, not ego | Ready (HI + EN) |
| 02 | `krishna-universe-mouth` | The Universe in Baby Krishna's Mouth | Don't judge by small appearances — a whole universe lives inside you | Ready (HI + EN) |
| 03 | `krishna-kaliya-daman` | Dancing on Kaliya's Hoods | Face fear calmly; transform harm without destroying life | Planned |
| 04 | `krishna-sudama-rice` | Sudama's Handful of Puffed Rice | True friendship measures love, never wealth | Planned |
| 05 | `krishna-makhan-chor` | Why Krishna Stole Butter | Share abundance joyfully; leadership starts with love | Planned |
| 06 | `krishna-damodara-rope` | The Rope Always Two Fingers Short | Effort + grace: control fails where love succeeds | Planned |
| 07 | `krishna-draupadi-aksha` | One Grain of Rice in the Akshaya Patra | Gratitude turns even the smallest gift into abundance | Planned |
| 08 | `krishna-arjuna-focus` | Arjuna's Calm in Chaos (Gita) | Focus on right action, not anxiety about results | Planned |
| 09 | `krishna-kalia-yamuna` | Cleaning the Poisoned Yamuna | Caring for rivers and community is everyone's dharma | Planned |
| 10 | `krishna-bansuri-lesson` | Why Krishna Chose a Hollow Bamboo Flute | Empty your ego and life plays music through you | Planned |
