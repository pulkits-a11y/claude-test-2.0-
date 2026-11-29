# Stage 5: Fact check, image prompts and B-roll

## Fact check (every source opened, not taken from search snippets)

| Claim | What's confirmed | Source |
|---|---|---|
| L01 Bloomberg described Palantir as "Palantir Knows Everything About You" | Headline of the Bloomberg feature by Peter Waldman, Lizette Chapman and Jordan Robertson, 19 Apr 2018 | [Benton](https://benton.org/node/207808) (Bloomberg itself returns 403 to automated readers) |
| L02 Karp runs Palantir; the CIA's venture fund was an early investor | In-Q-Tel, the CIA-affiliated venture firm, invested about $2 million at launch (citing the WSJ); Thiel's fund put in about $30M | [Wikipedia](https://en.wikipedia.org/wiki/Palantir_Technologies) |
| L03 The IRS has paid it over $130 million to analyze tax returns | "Palantir has been paid more than $130 million by the IRS to analyze sensitive federal databases"; data includes individual tax returns, ACA data, bank statements | [The Intercept, 24 Apr 2026](https://theintercept.com/2026/04/24/palantir-irs-contract-data/) |
| L04 ICE uses a Palantir app that finds people to deport, partly through Medicaid data | ELITE maps potential deportation targets, builds a dossier on each person, scores their current address; addresses come from HHS among other sources. Fortune: it "ingests data from Medicaid's and other government databases". NPR: court filings say Medicaid data was shared with ICE and then with Palantir; Palantir says that dataset was purged | [404 Media, 15 Jan 2026](https://www.404media.co/elite-the-palantir-app-ice-uses-to-find-neighborhoods-to-raid/) · [Fortune, 26 Jan 2026](https://fortune.com/2026/01/26/ice-allegedly-uses-palantir-tool-tracking-medicaid-data/) · [NPR via WUSF, 17 Jul 2026](https://www.wusf.org/2026-07-17/ice-shared-medicaid-data-it-wasnt-supposed-to-have-with-palantir) |
| L05 It works for the US Army | 10-year Enterprise Agreement, "not to exceed the $10 billion cap", 31 Jul 2025 | [army.mil](https://www.army.mil/article/287506/) |
| L05 It works for Britain's NHS | NHS Federated Data Platform contract, seven years, £330 million, Nov 2023 | [The Register](https://www.theregister.com/2023/11/22/palantir_wins_nhs_contract/) |
| L06 Karp has said Palantir is responsible for most of the targeting in Ukraine | Reuters: Palantir is "responsible for most of the targeting in Ukraine," Karp said | [Reuters via Euronews, 2 Feb 2023](https://www.euronews.com/next/2023/02/02/ukraine-crisis-palantir) |
| L07 Named after Tolkien's seeing stones, which the dark lord used to spy | "Thiel named the startup after the 'seeing stone' in J. R. R. Tolkien's legendarium"; a palantír lets its user see places far off; Sauron held one and dominated Saruman and Pippin through it | [Wikipedia: Palantir](https://en.wikipedia.org/wiki/Palantir_Technologies) · [Wikipedia: Palantír](https://en.wikipedia.org/wiki/Palant%C3%ADr) |
| L08 Nobody forced that name on them; they chose it | Follows from L07: Thiel picked the name | as L07 |
| L09 Opinion | Not a factual claim | — |

## How the files are named

- **AI images you generate:** A01 to A27 (save each as `A07.png`, etc.). Every prompt is complete on its own; paste it as is. Generate at the largest vertical size your tool allows (1440 × 2560 or bigger is ideal) because every still gets a slow push-in.
- **Real items:** #1 to #13 become files B01 to B13 (video `B04.mp4`, image `B06.png`). Videos are for the download script later; images are grabbed by hand.
- **Cutouts** (Karp, the person, soldiers, hands, the stone) are made by the builder in Tesseract from these stills; they're not separate assets.
- **Interfaces on screens** (A08 TV, A11 phone, A18 laptop) are built in Tesseract as unbranded UI, or filled with real demo footage #7 / #12. AI images never contain text or logos.
- **AI Karp** (A04, A05, A16) shows only kinds of scenes that really happened, with B02/B03 as the face reference. Nothing invented about him.
- **Restraint (L04 deportations, L06 war):** no people in those AI images, no strikes, no detainees, and no red flashes, halos or stylised treatments on those shots.
- **YouTube:** I couldn't open any video from here (YouTube blocks this server), so video timestamps say 'find on watch' with what to look for. I only listed links I found.

## Options per line

### L01 · 0.00–4.96 s (149 frames)

> There's a company Bloomberg described in five words. Palantir knows everything about you.

- **A01 · Aerial: tower block of lit windows**  
  `Aerial drone shot looking straight down at night onto a dense modern apartment block, hundreds of identical lit windows in a tight grid, most cold blue, one single window warm orange near the centre, light haze between the buildings, wet rooftops. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **A02 · The 'you': alone at night with a phone**  
  `Inside a small apartment at night, a young adult seen from behind and slightly to the side, sitting on the edge of an unmade bed, face lit only by the cold glow of a phone held in both hands, city lights through a large window beyond, camera placed high in the corner of the room like a security camera looking down. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, warm tungsten practical lights against teal shadows, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **A03 · Extreme close-up: eye lit by a phone**  
  `Extreme macro close-up of a single human eye in a dark room, the cold white-blue glow of a phone screen reflected as a small rectangle in the iris, eyelashes sharp, skin texture visible, everything else falling to black. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **#1 (B01) · image · [Bloomberg feature headline: "Palantir Knows Everything About You" (19 Apr 2018)](https://www.bloomberg.com/news/features/2018-04-19/palantir-knows-everything-about-you)** · by hand: Screenshot the headline and byline at full width (paywalled: the headline shows before the wall). If it won't load, the headline text is on https://benton.org/node/207808. Used as a real page, red circle on 'Knows Everything About You'.

### L02 · 4.96–9.50 s (136 frames)

> It's run by Alex Karp, and one of its first investors was the CIA's venture fund.

- **A04 · Karp on a dark conference stage**  
  `Use a real photo of Alex Karp (B02 or B03) as the face and character reference so the likeness is accurate. Alex Karp speaking on a dark conference stage under one hard white spotlight, mid-gesture, wild curly grey hair catching the light, dark casual jacket, the backs of audience heads as soft black silhouettes in the foreground, large dark screen behind him. A scene of the kind he has done many times; nothing invented. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **A05 · Karp walking through snow in Davos**  
  `Use a real photo of Alex Karp (B02 or B03) as the face and character reference so the likeness is accurate. Alex Karp walking alone along a snowy street in Davos, Switzerland at night during the World Economic Forum in January, dark winter coat, light snow falling, warm hotel windows and street lamps blurred behind him, shot from a low angle at medium distance. He attended Davos in January 2026; nothing invented. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **A06 · Aerial: a government HQ in the forest**  
  `Aerial shot at dusk of a large, plain modernist government headquarters building surrounded by dense dark forest, wet access roads, cold mist hanging in the trees, a few lit office windows, no identifiable signs or seals. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **#2 (B02) · image · [Photo: Alex Karp at the AI Summit, Bletchley Park, 1 Nov 2023 (UK Government, Open Government Licence)](https://commons.wikimedia.org/wiki/File:Alex_Karp_attends_AI_Summit_(53302457013)_4-5_ratio.jpg)** · by hand: Download the original file. For the ID-card photo (B&W, halftone) and as the face reference for every AI Karp prompt.
- **#3 (B03) · image · [Photo: Alex Karp at Davos, 21 Jan 2026 (Public Domain Mark)](https://commons.wikimedia.org/wiki/File:REUNI%C3%93N_CON_ALEX_KARP,_CEO_DE_PALANTIR_TECHNOLOGIES._DAVOS,_21_DE_ENERO_2026._(55053421059).jpg)** · by hand: Download the original file. Second face reference; crop to Karp only.
- **#4 (B04) · video · [CIA headquarters: rare aerial views at different times of day](https://www.youtube.com/watch?v=s7DEQ5rVvDI)** · find on watch: A wide aerial of the main building in the trees, ideally dusk. (I couldn't open the video from here, so no timestamp.)
- **#5 (B05) · video · [CNBC: full interview with Palantir CEO Alex Karp at Davos](https://www.youtube.com/watch?v=MeL4BWVk5-k)** · find on watch: Any 2-3 s medium close-up of Karp talking, as a real fallback for the AI Karp shots. (Older interview; couldn't open it from here.)

### L03 · 9.50–14.18 s (140 frames)

> The IRS has paid it over a hundred and thirty million dollars to analyze tax returns.

- **A07 · Endless archive of paper files**  
  `A vast dim archive hall with endless rows of tall metal shelves packed with paper files, folders and boxes up to the ceiling, receding into fog, a single cold overhead light in the middle aisle, dust in the air, no readable labels. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **A08 · Wall TV in a dark office (screen for comp)**  
  `A large flat TV mounted on a plain wall in a dark government office at night, the screen evenly glowing a flat dark blue with nothing on it, a long desk with a closed laptop below, a desk lamp off to one side, the screen kept flat and front-on so footage can be placed onto it. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **A09 · Tax form under a desk lamp**  
  `Top-down close-up of a wooden desk at night, a single printed government form lying under a warm desk lamp, its lines and boxes made of tiny illegible grey marks with no readable words or numbers, a pen and a calculator beside it, the edges of the frame falling into darkness. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, warm tungsten practical lights against teal shadows, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **#6 (B06) · image · [The Intercept: Palantir paid more than $130 million by the IRS (24 Apr 2026)](https://theintercept.com/2026/04/24/palantir-irs-contract-data/)** · by hand: Screenshot the headline and the subhead with '$130 million'. Real page, red circle on the figure.
- **#7 (B07) · video · [Palantir Gotham for Defense Decision Making (official, notional demo)](https://www.youtube.com/watch?v=rxKghrZU5w8)** · find on watch: Screen-recording moments of the interface (maps, linked records, graphs) to play inside A08's TV or A18's laptop. (Couldn't open it from here.)

### L04 · 14.18–19.23 s (152 frames)

> The ICE uses a Palantir app that finds people to deport, partly through Medicaid data.

- **A10 · Aerial: quiet street of small houses**  
  `Aerial drone shot looking straight down at night onto a quiet suburban street of small single-storey houses, porch lights on, parked cars, wet asphalt reflecting streetlights, no people anywhere, calm and ordinary. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **A11 · Phone in a hand inside a dark car**  
  `Close-up of a hand holding a smartphone inside a dark parked car at night, the phone screen glowing an even flat blue with nothing on it, held front-on so a map can be placed onto it, raindrops on the windscreen, streetlights as soft bokeh, no face visible. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **A12 · Empty clinic waiting room at night**  
  `An empty public health clinic waiting room at night, rows of plastic chairs, one clipboard with a blank form resting on a chair, harsh flickering fluorescent light, a dark window, no people, no signage. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **#8 (B08) · image · [404 Media: 'ELITE': The Palantir App ICE Uses to Find Neighborhoods to Raid (15 Jan 2026)](https://www.404media.co/elite-the-palantir-app-ice-uses-to-find-neighborhoods-to-raid/)** · by hand: Screenshot the headline and first paragraph. Real page.
- **#9 (B09) · image · [Fortune: ICE allegedly uses Palantir tool tracking Medicaid data (26 Jan 2026)](https://fortune.com/2026/01/26/ice-allegedly-uses-palantir-tool-tracking-medicaid-data/)** · by hand: Screenshot the headline. Real page, underline 'Medicaid data'.

### L05 · 19.23–22.14 s (87 frames)

> It also works for the US Army and Britain's NHS.

- **A13 · Soldiers at a wall of screens**  
  `Inside a dark military command tent, three soldiers in plain camouflage seen from behind, faces not visible, standing in front of a wall of large screens that glow an even flat blue with nothing on them, cables on the floor, no insignia, no flags, no readable patches. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **A14 · Hospital corridor at night**  
  `A long empty hospital corridor at night, pale blue and white walls, an empty trolley bed against the wall, overhead fluorescent lights receding into the distance, polished floor reflections, no signs, no logos, no people. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **A15 · Hospital building at night**  
  `Exterior of a large modern public hospital at night seen from across a wet car park, many lit windows, two ambulances parked at the entrance with no markings, light rain, no signs or logos. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **#10 (B10) · image · [U.S. Army: Enterprise Agreement with Palantir, up to $10 billion (31 Jul 2025)](https://www.army.mil/article/287506/)** · by hand: Screenshot the headline and the '$10 billion cap' sentence.

### L06 · 22.14–26.15 s (120 frames)

> And Karp has said Palantir is responsible for most of the targeting in Ukraine.

- **A16 · Karp in a TV interview chair**  
  `Use a real photo of Alex Karp (B02 or B03) as the face and character reference so the likeness is accurate. Alex Karp seated in a TV interview chair in a dark studio, mid-sentence, leaning slightly forward, wild curly grey hair, dark sweater, soft key light from one side, studio lights and a camera out of focus in the background. He has given many such interviews; nothing invented. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, warm tungsten practical lights against teal shadows, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **A17 · Drone view of an empty snowy field**  
  `Drone camera view looking straight down onto an empty snowy field in winter, dark lines of bare trees along the edges, faint vehicle tracks crossing the snow, flat overcast light, muted and quiet, no people, no vehicles, no smoke, no damage. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **A18 · Laptop in a dark bunker (screen for comp)**  
  `A rugged laptop open on a metal table in a dark underground concrete bunker, the screen glowing an even flat blue with nothing on it, held front-on so a map can be placed onto it, a single bare bulb overhead, cables, no people, no hands. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **#11 (B11) · image · [Reuters via Euronews: Ukraine is using Palantir's software for 'targeting,' CEO says (2 Feb 2023)](https://www.euronews.com/next/2023/02/02/ukraine-crisis-palantir)** · by hand: Screenshot the headline and the first sentence with Karp's quote. Real page; keep plain (restraint).
- **#12 (B12) · video · [Pentagon CTO demonstrates Palantir's Maven system](https://www.youtube.com/watch?v=Q5uVckUvGcQ)** · find on watch: Only the on-screen map/interface moments, no strike footage (restraint). To play inside A18's laptop. (Couldn't open it from here.)

### L07 · 26.15–30.75 s (139 frames)

> It's named after the seeing stones in Lord of the Rings that the dark lord used to spy on people.

- **A19 · The seeing stone on its pedestal**  
  `A smooth black glass orb the size of a football resting on a carved dark stone pedestal in a round stone tower chamber, a faint swirl of red-orange fire deep inside the glass, thin cold moonlight falling through a narrow window behind, ancient and ominous. Original design; do not copy any film's prop. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film, shallow depth of field, almost black frame, a single source of red-orange inner light, deep but slightly lifted blacks, soft bloom, subtle natural film grain, realistic textures, no text, no letters, no logos, no watermarks.`
- **A20 · The stone, extreme close-up**  
  `Extreme close-up filling the frame with the curved surface of a black glass orb, molten red-orange fire swirling deep inside it and gathering into a vague vertical slit like a watching eye, tiny embers, reflections on the glass, everything else black. Original design; do not copy any film's prop. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film, shallow depth of field, almost black frame, a single source of red-orange inner light, deep but slightly lifted blacks, soft bloom, subtle natural film grain, realistic textures, no text, no letters, no logos, no watermarks.`
- **A21 · Hands over the glowing stone**  
  `Use your A20 result as the reference for the stone so it is the same object. A hooded figure leaning over the black glass orb, only long pale hands visible hovering just above it, the face lost in shadow under the hood, the orb's red-orange light glowing up onto the fingers, dark stone chamber behind. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film, shallow depth of field, almost black frame, a single source of red-orange inner light, deep but slightly lifted blacks, soft bloom, subtle natural film grain, realistic textures, no text, no letters, no logos, no watermarks.`
- **#13 (B13) · video · [The Return of the King: 'The Palantir' (film scene)](https://www.youtube.com/watch?v=fjCWq5zLAJo)** · find on watch: About 1 s of the stone glowing or Pippin's face in its light, like the reference's 1 s game-trailer moment. Copyrighted film footage: keep it to a second. (Couldn't open it from here.)

### L08 · 30.75–32.96 s (66 frames)

> Nobody forced that name on them. They chose it.

- **A22 · Dark grunge plate for the type card**  
  `A flat, almost black textured surface filling the whole frame: scratched dark concrete with fine dust, specks and faint scuffs, evenly lit, no objects, made to sit behind large white type. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film, shallow depth of field, almost black frame, a single source of red-orange inner light, deep but slightly lifted blacks, soft bloom, subtle natural film grain, realistic textures, no text, no letters, no logos, no watermarks.`
- **A23 · The stone inside a glass HQ lobby**  
  `Use your A20 result as the reference for the stone so it is the same object. A modern glass corporate headquarters lobby at night, empty, polished black stone floor, tall glass walls with city lights outside, and on a plain pedestal in the centre of the lobby the black glass orb glowing faintly red from within, symmetrical and still. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`

### L09 · 32.96–37.16 s (126 frames)

> And honestly, when a company that knows everything about you picks that name, I'd take the hint.

- **A24 · The 'you' looks up from the phone**  
  `Use your A02 result as the character and room reference so it is the same person and the same apartment. The same person in the same small apartment at night now looking up from the phone toward the window, face mostly in shadow, the phone's cold light under the chin, a faint unexplained orange glow in the night sky beyond the window. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, warm tungsten practical lights against teal shadows, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **A25 · Phone face-down, glowing at the edges**  
  `Use your A02 result as the character and room reference so it is the same person and the same apartment. The phone lying face-down on the same unmade bed in the dark apartment, a thin line of cold light leaking out around its edges onto the sheets, the window and city lights soft in the background. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, warm tungsten practical lights against teal shadows, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **A26 · Pull back: the whole city at night**  
  `Very high aerial shot of an entire city at night, an endless grid of lights fading into haze to the horizon, cold blue, one tiny warm window just visible in the centre of the frame. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.`
- **A27 · The stone reflected in a phone screen**  
  `Use your A20 result as the reference for the stone so it is the same object. Close-up of a dark phone screen lying on a bed in a black room, and reflected faintly in its glass the black orb with its red-orange inner fire, as if the phone were looking back. Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film, shallow depth of field, almost black frame, a single source of red-orange inner light, deep but slightly lifted blacks, soft bloom, subtle natural film grain, realistic textures, no text, no letters, no logos, no watermarks.`

