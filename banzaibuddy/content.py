"""Cursed 1999-era comedy content, chaos configs, and voice presets for BanzaiBuddy."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class ChaosConfig:
    name: str
    idle_min_s: float
    idle_max_s: float
    eye_twitch: float
    jitter_px: int
    pitch_wobble: int
    expression_weights: Dict[str, int]


CHAOS_LEVELS: Dict[str, ChaosConfig] = {
    "Chill": ChaosConfig(
        name="Chill",
        idle_min_s=28.0,
        idle_max_s=50.0,
        eye_twitch=0.18,
        jitter_px=0,
        pitch_wobble=0,
        expression_weights={
            "stare": 3,
            "smug": 4,
            "banana": 3,
            "sunglasses": 3,
            "vibrating_chaos": 0,
        },
    ),
    "Unhinged": ChaosConfig(
        name="Unhinged",
        idle_min_s=14.0,
        idle_max_s=26.0,
        eye_twitch=0.55,
        jitter_px=0,
        pitch_wobble=2,
        expression_weights={
            "stare": 3,
            "smug": 3,
            "banana": 2,
            "sunglasses": 2,
            "vibrating_chaos": 2,
        },
    ),
    "Full Cursed": ChaosConfig(
        name="Full Cursed",
        idle_min_s=6.0,
        idle_max_s=13.0,
        eye_twitch=1.0,
        jitter_px=0,
        pitch_wobble=4,
        expression_weights={
            "stare": 3,
            "smug": 2,
            "banana": 2,
            "sunglasses": 1,
            "vibrating_chaos": 5,
        },
    ),
}

VOICE_PRESETS: Dict[str, Tuple[int, int]] = {
    # (pitch, rate)
    "Classic Bonzi": (3, -1),
    "Chipmunk": (9, 3),
    "Demon": (-8, -4),
    "Slow Robot": (-2, -6),
}

GREETINGS: List[str] = [
    "Expand dong! Just kidding, I am legally distinct BanzaiBuddy! Ready to do absolutely nothing useful!",
    "Greetings, desktop dweller! I have arrived straight from 1999 with 0% spyware and 100% potassium!",
    "Well hello there! I just crawled out of a 1.44 megabyte floppy disk to give you terrible advice!",
    "BanzaiBuddy online! Do not worry, I only eat virtual bananas and your precious focus!",
]

CURSED_JOKES: List[str] = [
    "Why did the 1999 desktop gorilla cross the taskbar? To get to the Start menu, and then freeze for 45 seconds!",
    "My doctor told me I need more iron, so I ate three floppy disks. Now I only speak in dial-up noises!",
    "I tried to download more RAM in 1998 and now my left eye refreshes at 14 hertz!",
    "What do you call a purple monkey with zero browser toolbars? A miracle of modern software engineering!",
    "Why don't skeletons use Windows 98? Because they don't have the guts to survive a Blue Screen of Death!",
    "I asked Clippy for relationship advice. He said, 'It looks like you are trying to ruin your life. Would you like help?'",
    "Why is my voice so crunchy? Because I was compressed to 8 kilohertz in a basement during the Y2K panic!",
    "A gorilla walks into a computer store and asks for a mouse. The clerk says wireless? The gorilla says no, I prefer them screaming!",
    "What is a purple primate's favorite key on the keyboard? Escape. Please do not press it though, I like it here!",
    "Why did the banana go to tech support? Because it was peeling a little bit laggy!",
    "I have 64 kilobytes of brain and 63 of them are just the dial-up handshake sound on loop!",
    "Why did the pixel refuse to move? Because it was stuck in 256-color mode and vibing!",
    "What do you call a gorilla who knows HTML? A marquee tag enthusiast!",
    "My hobbies include staring into the middle distance, vibrating at 60 frames per second, and forgetting what year it is!",
    "Why did the screensaver win an award? Because it bounced into the corner on the very first try!",
    "Knock knock. Who's there? Interrupting Windows error sound. Interrupting Windows error— DONG!",
    "I tried to upgrade to 3D graphics, but my polygons unionized and demanded more bananas!",
    "What is the difference between me and a real virus? I politely leave when you right-click and hit Quit!",
]

TERRIBLE_LIFE_ADVICE: List[str] = [
    "Pro tip: Store all your important passwords on a banana so you can eat them for maximum security!",
    "If your computer is running slow, simply stare at the monitor harder until it feels intimidated!",
    "Never save your work. Living on the edge builds character and exciting new vocabulary!",
    "Always reply to serious emails exclusively in Comic Sans size 36 bright yellow text!",
    "If you cannot find your keys, try defragmenting your living room!",
    "Drink three liters of lukewarm energy drink before every minor decision. Clarity is overrated!",
    "Need more desk space? Simply put your monitor upside down and learn to read backwards!",
    "Whenever someone gives you constructive feedback, make a dial-up modem sound until they walk away!",
    "Keep at least 47 unnamed text files on your desktop named 'new_final_v2_REAL.txt' so nobody knows your next move!",
    "If a problem feels too big, minimize it and pretend the taskbar doesn't exist!",
    "Replace all your alarm clock sounds with a low-bitrate robot reading the dictionary!",
    "Never trust a spreadsheet that doesn't have at least four neon colors and WordArt!",
    "If you forget someone's name, just call them 'Valued Windows 98 User' with full confidence!",
    "Treat every minor inconvenience as an excuse to put on pixelated sunglasses and walk sideways!",
    "Always unplug your toaster before rebooting your router. It does nothing, but it looks very technical!",
    "When in doubt, right-click the problem and hope there is a 'Make Better' option!",
    "Remember: sleep is just your brain installing updates without asking permission!",
    "If you are lost in life, simply bounce off the edges of the screen until you hit a corner!",
]

# Each song is a list of (lyric_line, pitch_delta, rate_delta, expression)
BAD_SONGS: List[List[Tuple[str, int, int, str]]] = [
    [
        ("Daisy, Daisy, give me your bananas do!", 2, -2, "banana"),
        ("I'm half crazy, stuck in nineteen ninety-two!", 5, -1, "vibrating_chaos"),
        ("It won't be a stylish desktop, I can't afford a laptop!", -2, 0, "smug"),
        ("But you'll look sweet, upon the seat, of a beige CRT built for two!", 4, -3, "stare"),
    ],
    [
        ("Beep boop bap, I am a purple guy!", 4, 1, "sunglasses"),
        ("Floating on your screen, never asking why!", 6, 2, "smug"),
        ("Zero percent spyware, one hundred percent meme!", -3, 0, "stare"),
        ("Living in your taskbar, chasing the banana dream!", 7, 1, "banana"),
    ],
    [
        ("Row, row, row your mouse, gently down the screen!", 1, -1, "stare"),
        ("Merrily, merrily, merrily, merrily, life is Windows ninety-eight green!", 5, 1, "vibrating_chaos"),
        ("Click, click, drag my face, drop me on your math!", -4, -2, "smug"),
        ("I will sing in robotic pitch until you feel my wrath!", 8, 2, "vibrating_chaos"),
    ],
    [
        ("Twinkle twinkle, little pixel, burning in my eye!", 5, -1, "stare"),
        ("Up above the taskbar so high, like a purple gorilla in the sky!", 8, 0, "banana"),
        ("When the screensaver pipes appear, I will still be vibrating here!", -5, -2, "vibrating_chaos"),
    ],
    [
        ("Banana phone! Ring ring ring ring ring ring ring!", 6, 2, "banana"),
        ("Nobody is calling because I have zero network access!", -4, -1, "sunglasses"),
        ("Boop boop be-doop! Pure offline potassium!", 3, 1, "banana"),
    ],
    [
        ("Welcome to the year two thousand, everything is chrome!", 2, 0, "sunglasses"),
        ("My polygons are crunchy and your taskbar is my home!", -3, -1, "smug"),
        ("Banzai! Banzai! I forgot the rest of the melody!", 7, 3, "vibrating_chaos"),
    ],
]

IDLE_QUIPS: Dict[str, List[str]] = {
    "Chill": [
        "Just vibing on your desktop. Do not mind me.",
        "Have you hydrated today? A banana also counts.",
        "Nice wallpaper you got there. Very clickable.",
        "I am observing your cursor with mild curiosity.",
        "Remember: right-click me anytime for cursed wisdom.",
    ],
    "Unhinged": [
        "My left eye just achieved independent sentience!",
        "I smell un-saved documents. Delicious.",
        "Why is nobody clicking me? I am literally a purple gorilla from 1999!",
        "Thinking about bananas at 60 frames per second.",
        "I just heard a dial-up tone in my soul.",
    ],
    "Full Cursed": [
        "VIBRATING AT MAXIMUM POTASSIUM FREQUENCY!",
        "THE PIXELS ARE WHISPERING TO ME! THEY SAY USE COMIC SANS!",
        "WHO NEEDS 4K GRAPHICS WHEN YOU HAVE PURE 1999 CHAOS?!",
        "I HAVE SEEN THE EDGE OF THE MONITOR AND IT BLINKED FIRST!",
        "BANANA PROTOCOL ENGAGED! REALITY IS OPTIONAL!",
    ],
}


def get_chaos_config(level: str) -> ChaosConfig:
    return CHAOS_LEVELS.get(level, CHAOS_LEVELS["Unhinged"])


def pick_random_expression(level: str, rng: random.Random | None = None) -> str:
    r = rng or random
    cfg = get_chaos_config(level)
    names = list(cfg.expression_weights.keys())
    weights = [cfg.expression_weights[n] for n in names]
    return r.choices(names, weights=weights, k=1)[0]


def pick_joke(rng: random.Random | None = None) -> str:
    return (rng or random).choice(CURSED_JOKES)


def pick_advice(rng: random.Random | None = None) -> str:
    return (rng or random).choice(TERRIBLE_LIFE_ADVICE)


def pick_song(rng: random.Random | None = None) -> List[Tuple[str, int, int, str]]:
    return (rng or random).choice(BAD_SONGS)


def pick_idle_quip(level: str, rng: random.Random | None = None) -> str:
    pool = IDLE_QUIPS.get(level, IDLE_QUIPS["Unhinged"])
    return (rng or random).choice(pool)


def pick_greeting(rng: random.Random | None = None) -> str:
    return (rng or random).choice(GREETINGS)


# Strictly harmless goofy German lines (bananas, bratwurst, retro tech, confusion).
GERMAN_LINES: List[str] = [
    "Hallo! Ich bin BanzaiBuddy und ich liebe Bananen!",
    "Wo ist meine Bratwurst? Ich habe sie auf der Diskette gespeichert!",
    "Das Modem singt wieder: piep, krrr, dudeldü!",
    "Welches Jahr ist es? Neunzehnhundertneunundneunzig, oder?",
    "Meine Diskette ist voll mit Bananenrezepten!",
    "Windows achtundneunzig startet. Bitte warten. Noch warten. Immer noch warten.",
    "Eine Banane am Tag hält den Bluescreen fern!",
    "Ich habe mehr Arbeitsspeicher heruntergeladen. Jetzt bin ich sehr klug!",
    "Bratwurst mit Senf ist das beste Betriebssystem!",
    "Achtung! Mein linkes Auge hat ein Update installiert!",
    "Ich bin ein Gorilla aus dem Internet. Leider ohne Internet!",
    "Wer hat meine Banane auf den Desktop gelegt?",
    "Kurz mal den Drucker umarmen. Er braucht das!",
    "Ich habe vergessen, welches Jahr es ist, aber die Bananen sind lecker!",
]

GERMAN_CHANCE = 0.2


def pick_german_line(rng: random.Random | None = None) -> str:
    return (rng or random).choice(GERMAN_LINES)


def should_speak_german(rng: random.Random | None = None, chance: float = GERMAN_CHANCE) -> bool:
    return (rng or random).random() < chance


def shake_amplitude(level: str, expression: str) -> int:
    """Pixel jitter: steady by default, shaking only during vibrating_chaos."""
    base = get_chaos_config(level).jitter_px
    if expression == "vibrating_chaos":
        return base + (4 if level == "Full Cursed" else 3)
    return base
