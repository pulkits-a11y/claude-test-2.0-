# Layered shots: a background plate plus a subject layer that moves on its own

## How to make each pair (so the layers line up)

1. Generate (or take) the **full scene** first, at 9:16 and at least 1440 × 2560.
2. From that image, make the **subject layer** with an image edit:

   > Keep the [SUBJECT] exactly as it is: same pose, size, position, lighting and colour. Remove everything else and make the background transparent. If transparency isn't available, use a flat pure green #00FF00 background with no shadow on it. Keep fine edges clean ([EDGES]).

3. From the same image, make the **background plate** with a second edit:

   > Remove the [SUBJECT] completely and fill the space with what would be behind it, matching the textures, light and perspective around it. Keep the camera, framing, lighting and everything else exactly the same. No new objects.

4. Keep both files at the same size as the full image. Name them like `A11-bg.png` and `A11-subject.png`.

A transparent PNG is best. If your tool only does the green background, I'll cut it out.

Each new full-scene prompt below is followed by the edit plan's style line (COLD, WARM or DARK, as in `IMAGE-PROMPTS.md`).

---

## 1. 0:16, phone in the car (your example)

**Motion:** the car interior holds with rain on the windscreen. The hand and phone rise in from the bottom of the frame on an ease-out, settle, then drift slightly while the article and map play on the screen.

**Subject:** the hand holding the phone (edges: fingers, phone outline). The screen must stay a flat, even blue so the interface can go on it.

**Background:** the existing A11 is fine as the source.

## 2. 0:05, Karp on stage (A04)

**Motion:** Karp pushes toward the camera faster than the stage behind him (parallax), with the brackets and ID card riding on him. The cutout also gives the 0:05 white silhouette flicker his exact outline.

**Subject:** Alex Karp, head to waist, including the microphone (edges: curly hair, fingers).

**Background:** the stage, dark screen and audience heads.

## 3. 0:07, "first investors" (new image)

**Motion:** a hand slides the signed agreement and envelope across the table toward the camera and stops, right as the voice says "investors".

**Full scene (COLD):**

> High-angle view of a long polished conference table in an early-2000s office at night. One anonymous man in a dark suit, seen from the chest down, face out of frame, pushes a signed investment agreement with tiny illegible grey lines, and a plain white envelope resting on it, across the table toward the camera with one hand. A fountain pen and a closed leather folder sit nearby. A bulky CRT monitor and a speakerphone are at the far end, and city light comes through half-closed blinds. Keep the top third of the frame dark and empty for a title.

**Subject:** the hand, sleeve cuff, agreement and envelope as one piece (edges: fingers, paper corners).

**Background:** the table and room with no hand or papers.

## 4. 0:13, the tax form (A09)

**Motion:** the form drops onto the desk under the lamp. It scales down slightly and settles with a small shadow, then the red tracking box draws on around it.

**Subject:** the form only (edges: paper corners).

**Background:** the desk, lamp, pen and calculator with no form.

## 5. 0:19, the wall of screens (A13)

**Motion:** the three soldiers drift sideways in front of the wall as the camera moves (parallax), so the screens slide behind them. The six screen interfaces stay on the background plate.

**Subject:** the three soldiers as one layer (edges: shoulders, helmets).

**Background:** the tent and wall of screens with no soldiers. The screens must stay flat, even blue.

## 6. 0:22, Karp interview (new image from `IMAGE-PROMPTS.md`)

**Motion:** Karp drifts forward against the soft studio behind him.

**Subject:** Alex Karp in the chair, head to knees (edges: curly hair, raised hand).

**Background:** the dark studio with an empty chair space, monitors glowing out of focus.

## 7. 0:25, laptop in the bunker (A18)

**Motion:** the laptop slides in across the metal table from the right and stops under the bulb, then the Maven clip plays on its screen.

**Subject:** the open laptop (edges: hinge, keyboard). Keep the screen flat, even blue.

**Background:** the bunker, table and hanging bulb with no laptop.

## 8. 0:28, hooded figure (built on A19)

This uses three layers: the chamber, the figure, and the orb with its pedestal in front.

**Motion:** the figure rises up from the darkness behind the pedestal. Its hands come to rest hovering over the orb while the orb's glow strengthens.

**Layer 1, the chamber:** A19 with the orb and pedestal removed (use the background edit on A19, subject "the orb and the pedestal").

**Layer 2, the orb and pedestal:** from A19 (edges: the orb's rim and the glow on the stone).

**Layer 3, the figure:** from your 0:28 edit image, subject "the hooded figure and both hands, without the orb or pedestal" (edges: hood, robe, fingers).

## 9. 0:34, watched through the window (new image from `IMAGE-PROMPTS.md`)

**Motion:** the wet window glass and window frame slide sideways past the camera, while the person in the room inside stays nearly still. This gives a "being watched" focus-pull feel.

**Subject (front layer):** the rain-streaked glass and the window frame in the foreground. Ask for it on transparent with the raindrops kept.

**Background:** the room and the person behind the glass, without the foreground frame and raindrops.

## 10. 0:35, the orb is chosen (new image from `IMAGE-PROMPTS.md`)

**Motion:** the orb comes down onto the boardroom table from above and settles, and its red light washes over the table, on "picks that name".

**Subject:** the orb only (edges: the glass rim and its glow).

**Background:** the empty boardroom table, with no orb and no red glow on the table.

---

## Priority

If you only make a few, these add the most motion: **1, 3, 8 and 10.** They all have clear entrances timed to the voice. The others (2, 4, 5, 6, 7, 9) add depth through parallax.
