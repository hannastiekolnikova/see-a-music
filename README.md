# See a music

A music player prototype for Deaf and hard-of-hearing listeners. One song, three ways in:

- **See:** each instrument is a bold shape. Bass is an orange circle, drums are pink and green flashes, the melody is a green line, the voice is a pink wave.
- **Read:** "Sound in words" describes what you would hear, like film captions: *[drums come in: steady kick, light claps]*. Screen readers announce it.
- **Feel:** the phone buzzes on every kick drum (Off / Soft / Strong).

**[Try it live](https://hannastiekolnikova.github.io/see-a-music/)**: open it on an Android phone and press Play to feel the beat.

![The player at 0:12, when the melody joins](preview.png)

## How it works

1. `music.py` builds a 20-second song in Python, instrument by instrument, so it knows exactly what plays when.
2. It saves `timeline.json`: 30 times a second, how loud each instrument is, the melody's pitch, every kick, and the sound words.
3. `index.html` reads the timeline while `track.wav` plays and draws the shapes on a canvas, updates the words and vibrates the phone.

To rebuild the song: `python music.py` (needs `numpy`).

## Accessibility

- Sound words live in an `aria-live` region, so screen readers read each change.
- Shapes move less when the phone asks for reduced motion.
- Shapes differ in form, not only colour. All colours pass WCAG 2.2 AA (text 4.5:1, shapes 3:1), checked with [contrast-check](https://github.com/hannastiekolnikova/contrast-check).
- Buttons are at least 44 px. iPhone browsers cannot vibrate from the web: the page says so, and shapes and words still work.

## Next

Test with Deaf and hard-of-hearing listeners, and try real songs: an AI source-separation model can split any track into bass, drums, melody and voice.

Concept, design and code: [Hanna Stiekolnikova](https://hannastiekolnikova.github.io)
