# Spotify Wrapped @ UNL: ~90s social edit plan

Source: `~/Documents/PracticeClips` (13 clips, about 6.5 min total). Transcripts (Whisper "small", word timestamps) are in `transcripts/wrapped/NN.json`. `clip-index.txt` maps numbers to filenames.

## Technical notes
- **Format:** 9:16, 1080x1920, 30 fps. Every clip is vertical, but several are stored sideways with a rotation flag, so use ffmpeg autorotate.
- **HDR clips (01, 05, 08, 10):** HLG/BT.2020 10-bit. Tone-map to SDR/BT.709 or they will look washed out.
- **Heavy clips:** 06 (4K/60, 61s, 372 MB) and 10 (4K/60) need 1080p proxies for editing.
- **Audio:** the iPhone `.MOV` files have an extra spatial-audio track (apac). Use only the first audio stream.
- **Clip 04** is quiet and outdoors, so it needs a gain bump. Clip 09 has the interviewer talking over the subject.
- **Whisper mistakes:** it misheard artist names and "Wrapped" (it wrote "rap"). Check the captions by hand. Likely corrections are in the table below.

## Clip review (speaker names are from what people say on tape, not the filenames)

| # | File sender | Who / where | Best bites (time in clip) | Notes |
|---|---|---|---|---|
| 01 | Brandon Jurgens | Woman, student union, glasses | "Top 10% listener… top song was in my dream, from a stage musical" (0.7-7.8) | Only 9s. Good closer or button. |
| 02 | Fisher Madsen | Staff member, red Husker shirt, office | "My Spotify Wrapped was messy." (4-6) "Midnight Blue by Lou Gramm, 1980s" (9-15) "Top 3% of Dua Lipa" (16-20) | The "messy" line is a good cold open and callback. |
| 03 | Fisher Madsen | Staff member, office | "I listen to Noah Kahan all the time, according to my Wrapped" (5-14) "Top 7% of fans of the podcast My Brother, My Brother and Me, which I listen to going to sleep" (24-35) | Very funny and quotable, and the podcast line is the punchline. |
| 04 | Hannah Nazarenus | Student, pink jacket, outdoors | Drake, "9%", "Over My Dead Body" (2.7-12) | Fast and clean, with a visible Wrapped card. Good for the rapid-fire section. |
| 05 | Izabell Escobar | "Effie", senior, biology and psychology, Love Library | "Top 10% in mystical ambiance, that's what I listen to when I study" (7-16) | Good genre-chaos bite. |
| 06 | Jagger Hopkins | "Ethan Rask", junior, Journalism | "Roommate is Apple Music, jealous of the stories" (18-24) "Listening age 23 to 25, old 2000s music" (27-40) "Remi Wolf, 0.7%" (55-59) | 61s, so use about 15s. The Apple-Music-roommate line is the best. |
| 07 | Kal O'Bryant | Man in beanie, outdoors in fall color | "Dutch DJ group… 0.1%… listening age 73" (6-28) "35,000 minutes" (35-41) | The age-73 line is a hit. The interviewer's voice is a bit loud. |
| 08 | Kalen Krohn | "Jalen Kroger", stairwell | Top five: Malcolm Todd, Geese, Fake Mink?, Cameron Winter, Dijon (7-13) "Top 0.1% of Dijon, but he was my fifth, that doesn't make sense" (18-22) "Listening age 72. I was old." (23-28) | Good logic joke and a good "I was old". |
| 09 | Mackenzie Evans | Long-haired student, Lab Help sign | "Top artist Pink Floyd" (5-7) "I only listen to music in the car" (38-45) | The rest is slow. Use 2 short bites. |
| 10 | Natalie Hill | "Alex Fernando", man in grey fleece, N wall | "Four artists in the top 1%: George Ezra 0.05%, Billy Joel 0.5%" (5-22) | Good flex stat. Check the artist names. |
| 11 | Noora Mohamed Jr | "Max Simonson", red Huskers hoodie, plaza | "I don't know how Spotify works. Is this anything?" (6-13) "Top artist Zach Bryan, 44,182 minutes" (21-27) | Shows his phone card. Very funny delivery. |
| 12 | Noora Mohamed Jr | "Richard Wilson", older man with glasses | "My listening age is 43. I'm not 43." (24-33) "200 genres… red dirt country, pop punk, alt rock, classic rock, metal" (35-55) "28,253 minutes" (15-21) | The strongest comedy clip. Use about 20s. |
| 13 | Sophie Farrell | Man in trucker hat, museum hallway | "Top artist Chris Brown, y'all" (7-10) "Top 0.5% fan" (24-29) | Short and punchy, but the transcript is messy. Someone walks through the shot at around 20s. |

## Structure (target about 90s, 10 beats)

1. **Cold open (0-6s):** a three-cut hook with a title card, "We asked UNL how their Spotify Wrapped went." Cuts: 02 "messy" → 12 "I'm not 43" → 08 "I was old."
2. **Top artists rapid-fire (6-24s):** one line per person, each with a name sticker and an artist graphic. Order: 04 Drake → 09 Pink Floyd → 13 Chris Brown, y'all → 11 Zach Bryan (use "Is this anything?") → 06 Remi Wolf.
3. **Top-% flex (24-42s):** a "TOP X%" stamp lands on each. 02 Dua Lipa 3% → 10 George Ezra 0.05% → 08 "Dijon is my fifth but I'm top 0.1%" → 03 the podcast punchline ("My Brother, My Brother and Me, going to sleep").
4. **Listening age, the big joke (42-60s):** an animated age counter on screen. 06 "23→25" → 07 "73" → 08 "72" → 12 "43. I'm not 43."
5. **Minutes listened (60-70s):** a fast number ticker. 07 35,000 → 12 28,253 → 11 44,182. Graphic: "= X days of nonstop music."
6. **Genre chaos (70-82s):** 12's 200 genres and top 5 as an on-screen list, plus 05 "mystical ambiance when I study."
7. **Button (82-90s):** 01 "my top song was in my dream, from a musical" or the 06 Apple-Music-roommate line, then 02 "messy" as the callback. End card with the account handle and "How did YOUR Wrapped go?"

## Text and motion (HyperFrames)
- Word-by-word captions: big, bold, white with a dark outline, in the safe zone (middle-lower third, away from the app UI).
- Name stickers ("Max, Huskers hoodie") as lower-thirds. Only if the people consent and the names are confirmed. Otherwise use first names or none.
- Stat stamps (TOP 0.05%), a rolling age counter, a minutes ticker, and a genre list that pops in.
- Gags: freeze-frame and zoom punch-ins on "I'm not 43", "Is this anything?" and "podcast", a record-scratch SFX, and a caption "(he was fifth)" on the Dijon line.
- Visual style: a Wrapped-style bright gradient look, but our own. Don't use Spotify's logo or fonts.
- Music: low royalty-free bed, ducked under speech. No commercial tracks.

## Before building, decisions I need from you
1. **Platform and length:** TikTok, Reels or Shorts? A 90s target is fine for all three, but Reels is better a bit shorter.
2. **Names on screen:** are the speakers fine with being named? The filenames are the senders, not the speakers.
3. **Whose account:** is this for a UNL account, or a personal one? That decides the end card and the Spotify mention.
4. **Tone check:** are you OK poking fun at people (the "I'm not 43" kind), or should it be gentler?
5. **Artist-name check:** confirm the corrections I guessed in the table (Noah Kahan, Remi Wolf, Zach Bryan, Lou Gramm, Cameron Winter).

## Pipeline
1. Make 1080x1920 SDR proxies of all clips (`video/projects/wrapped/proxies`).
2. Cut the chosen bites and normalize the audio.
3. Fix the captions from the transcripts, with word timing.
4. Build the motion-graphics layers in HyperFrames.
5. Assemble and render the final cut to `video/exports/`.
