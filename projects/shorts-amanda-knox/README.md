# Amanda Knox — SHORT (vertical 9:16)

Doc short #19 in the rollout (one per long; format approved by the user
2026-12-06). Forked from projects/shorts-thermopylae (the proven vertical
template). Voice 56.27s (Kokoro am_liam, reused from prep — not
regenerated), film 58.3s = 1,749 frames, 1080x1920, 30fps.

## Story
Amanda Knox was called a murderer and spent four years in prison for a
crime she did not commit: Meredith Kercher was killed in Perugia on
1 Nov 2007; Knox and Raffaele Sollecito were convicted in 2009 (26 years);
the convictions were overturned in 2011 after experts called the key DNA
unreliable; Florence convicted them again in 2014; on 27 March 2015 the
Supreme Court acquitted them definitively — "did not commit the crime" —
and no further trial would ever be held. Rudy Guede was convicted of the
murder (Oct 2008) and remains the only convict.

## Photos (all PD/CC, licence checked per file)
14 unique photos, each once. NO free portrait exists for Meredith Kercher
(published portrait is non-free fair use), Raffaele Sollecito (none on
Commons) or Rudy Guede (mugshot is non-free fair use) — none used, none
generated: Kercher's picture is the cottage place photo, Sollecito's the
prison (arrest beat), Guede's the apartment (the scene). KILLED stamp on
the cottage (place, never a body); ACQUITTED stamp on the Rome court.
Four year cards: 2007, 2009, 2011, 2015. No disclaimer card, no sexual
detail, no motive/room-sequence claims, no Lumumba/slander mention.

## Files
- board_engine.py — vertical board engine (3600x6400 board, tags, ropes,
  ovals, stamps, year cards, CTA end card)
- audit_shorts_amanda_knox.py — gate (a)-(q)+(r)(s)(t); 0 failures before any render
- make_captions.py — Noto Sans Bold 100, MarginV 460 (slot 1), <=3 words,
  split >940px; writes amanda-knox-short-captions.ass + chunks.json
- make_sfx_bed.py — typewriter clicks + stamp thuds + rope scratches (no music)
- voice/ — voice.wav, words.json, line_spans.json, spoken.json (prep),
  sfx_bed.wav, sfx_cues.json (generated)
- project.json — duration 58.3, 30fps, 1080x1920

## Workflows (on main)
- render-kaz-shorts-amanda-knox.yml — proof, full film 0-1749 in one dispatch
- render-kaz-shorts-amanda-knox-full.yml — full render, 3 chunks x 583
- join-kaz-shorts-amanda-knox.yml — concat -an, voice+SFX loudnorm -15,
  burn captions, CRF-30

## CC photo credits (description only, never on screen)
- Amanda Knox.jpg — Geraldbostrum, CC BY-SA 4.0
- Corrado maria daclon - amanda knox.jpg — Italy-USA Foundation, CC BY 3.0
- Meredith Kercher house.jpg — Prugna, CC BY-SA 4.0
- Meredith-Kercher-Apartment.jpg — Maximilian Schönherr, CC BY-SA 3.0
- Perugia panoramic.jpg — CC BY-SA 2.0 (Flickr)
- View from Piazza Scotti, Perugia.jpg — CC BY-SA 3.0
- Università per stranieri Perugia.jpg — CC BY 2.0
- Capanne Prison.jpg — CC BY 2.0
- FIRENZE-NUOVO PALAZZO DI GIUSTIZIA.jpg — Enriscar, CC BY-SA 4.0
- Firenze, palazzo di giustizia, interno.jpg — CC BY-SA 4.0
- Rome (IT), Corte Suprema di Cassazione -- 2013 -- 3787.jpg — CC BY-SA 4.0
- Palace of Justice - Rome.jpg — MrPanyGoff, CC BY-SA 4.0
- Seattle skyline 2021.jpg — CC BY-SA 4.0
- Italy location map.svg — CC BY-SA 3.0
- Armed Forces DNA Identification Laboratory analysts 2018.jpg — Public domain
