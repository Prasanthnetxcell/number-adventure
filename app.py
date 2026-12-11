from __future__ import annotations

from html import escape
import random
from urllib.parse import quote

import streamlit as st


TRAP_COUNT = 16
HIGH_TRAP_COUNT = 8
LOW_NUMBER_RANGE = range(1, 81)
HIGH_NUMBER_RANGE = range(81, 101)
NUMBER_RANGE = range(1, 101)

FRIEND_MODE = "Play with a friend"
COMPUTER_MODE = "Play with the computer"

# Colours
YELLOW = "#FFD23F"
CORAL = "#FF5C7A"
MINT = "#3BE8B0"
MUTED = "#B9B0E8"


# ---------------------------------------------------------------------------
# Game logic (unchanged rules)
# ---------------------------------------------------------------------------

def new_game(
    mode: str,
    player_one: str,
    player_two: str,
    force_100_trap: bool = False,
) -> dict:
    high_traps = random.sample(list(HIGH_NUMBER_RANGE), HIGH_TRAP_COUNT)
    if force_100_trap and 100 not in high_traps:
        high_traps[random.randrange(len(high_traps))] = 100

    traps = set(high_traps)
    traps.update(
        random.sample(
            list(LOW_NUMBER_RANGE),
            TRAP_COUNT - HIGH_TRAP_COUNT,
        )
    )
    return {
        "mode": mode,
        "players": [player_one, player_two],
        "traps": traps,
        "phase": "player_one",
        "choices": {},
    }


def get_winner(game: dict) -> str | None:
    player_one, player_two = game["players"]
    score_one = game["choices"][player_one]
    score_two = game["choices"][player_two]
    trap_one = score_one in game["traps"]
    trap_two = score_two in game["traps"]

    if trap_one or trap_two:
        if trap_one and not trap_two:
            return player_two
        if trap_two and not trap_one:
            return player_one
        return None
    if score_one > score_two:
        return player_one
    if score_two > score_one:
        return player_two
    return None


def record_completed_game(game: dict) -> None:
    player_one, player_two = game["players"]
    history = st.session_state.history
    if 100 in game["traps"]:
        st.session_state.games_without_100_trap = 0
    else:
        st.session_state.games_without_100_trap += 1

    history.insert(
        0,
        {
            "players": [player_one, player_two],
            "choices": [
                game["choices"][player_one],
                game["choices"][player_two],
            ],
            "traps": [
                game["choices"][player_one] in game["traps"],
                game["choices"][player_two] in game["traps"],
            ],
            "winner": get_winner(game),
        },
    )
    del history[5:]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def html(markup: str) -> None:
    """Render HTML. Lines are stripped so Markdown never turns them into code blocks."""
    st.markdown(
        "".join(line.strip() for line in markup.splitlines()),
        unsafe_allow_html=True,
    )


def initial(name: str) -> str:
    return escape(name.strip()[:1].upper() or "?")


def label(text: str) -> str:
    return f'<div class="na-label">{text}</div>'


def start_game(mode: str, player_one: str, player_two: str) -> None:
    st.session_state.game = new_game(
        mode,
        player_one,
        player_two,
        force_100_trap=st.session_state.games_without_100_trap >= 2,
    )
    st.session_state.pick_n = 50


# ---------------------------------------------------------------------------
# Callbacks
# ---------------------------------------------------------------------------

def set_mode(mode: str) -> None:
    st.session_state.game_mode = mode
    st.session_state.start_error = ""


def on_start() -> None:
    mode = st.session_state.game_mode
    player_one = st.session_state.player_one_name.strip()
    if mode == FRIEND_MODE:
        player_two = st.session_state.player_two_name.strip()
    else:
        player_two = "Computer"

    if not player_one:
        st.session_state.start_error = "Enter your name to start."
    elif mode == FRIEND_MODE and not player_two:
        st.session_state.start_error = "Enter your friend's name to start."
    elif player_one.casefold() == player_two.casefold():
        # Picks are stored by name, so the names must differ (also from "Computer")
        st.session_state.start_error = "Use two different names."
    else:
        st.session_state.start_error = ""
        start_game(mode, player_one, player_two)


def nudge(step: int) -> None:
    st.session_state.pick_n = max(1, min(100, st.session_state.pick_n + step))


def lock_in() -> None:
    game = st.session_state.game
    player_one, player_two = game["players"]
    choice = st.session_state.pick_n

    if game["phase"] == "player_one":
        game["choices"][player_one] = choice
        if game["mode"] == FRIEND_MODE:
            game["phase"] = "player_two"
            st.session_state.pick_n = 50
        else:
            game["choices"][player_two] = random.choice(list(NUMBER_RANGE))
            game["phase"] = "result"
            record_completed_game(game)
            st.session_state.celebrate = True
    else:
        game["choices"][player_two] = choice
        game["phase"] = "result"
        record_completed_game(game)
        st.session_state.celebrate = True


def rematch() -> None:
    game = st.session_state.game
    st.session_state.view = "game"
    start_game(game["mode"], *game["players"])


def back_to_home() -> None:
    """Leave an unfinished game, keeping the names already typed."""
    game = st.session_state.game
    player_one, player_two = game["players"]
    st.session_state.player_one_name = player_one
    if game["mode"] == FRIEND_MODE:
        st.session_state.player_two_name = player_two
    st.session_state.game = None


def start_with_new_players() -> None:
    st.session_state.game = None
    st.session_state.player_one_name = ""
    st.session_state.player_two_name = ""
    st.session_state.game_mode = FRIEND_MODE


def set_view(view: str) -> None:
    st.session_state.view = view


# ---------------------------------------------------------------------------
# Icons (inline stroke SVGs from the design)
# ---------------------------------------------------------------------------

def svg(body: str, size: int, stroke: str = "currentColor", width: float = 2.4) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{stroke}" stroke-width="{width}" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>'
    )


def button_icon(key: str, body: str, size: int, width: float) -> str:
    """CSS that draws an icon before a button's label, in the label's colour."""
    url = "data:image/svg+xml," + quote(svg(body, 24, "#000", width))
    return (
        f'.st-key-{key} button p::before {{ content: ""; flex: none; '
        f"width: {size}px; height: {size}px; background: currentColor; "
        f'-webkit-mask: url("{url}") center / contain no-repeat; '
        f'mask: url("{url}") center / contain no-repeat; }}\n'
    )


PLAY_PATH = '<path d="M7 4.5v15l12-7.5z" fill="#000" stroke="none"/>'
BACK_PATH = '<path d="M15 18l-6-6 6-6"/>'
BUTTON_ICONS = "".join(
    button_icon(*icon)
    for icon in (
        (
            "help",
            '<circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3"/>'
            '<path d="M12 17h.01"/>',
            22, 2.4,
        ),
        (
            "mode_friend",
            '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6"/>'
            '<circle cx="17" cy="9" r="2.8"/><path d="M17 14c2.7 0 4.5 2 4.5 5"/>',
            28, 2.2,
        ),
        (
            "mode_cpu",
            '<rect x="4" y="7" width="16" height="12" rx="3"/><path d="M12 3v4"/>'
            '<circle cx="9" cy="13" r="1.3"/><circle cx="15" cy="13" r="1.3"/>'
            '<path d="M1.5 12v3M22.5 12v3"/>',
            28, 2.2,
        ),
        ("play", PLAY_PATH, 24, 2),
        ("next_game", PLAY_PATH, 24, 2),
        ("pick_back", BACK_PATH, 22, 2.6),
        ("board_back", BACK_PATH, 22, 2.6),
        (
            "lock",
            '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
            22, 2.8,
        ),
        (
            "rematch",
            '<path d="M3 12a9 9 0 0 1 15.5-6.2L21 8"/><path d="M21 3v5h-5"/>'
            '<path d="M21 12a9 9 0 0 1-15.5 6.2L3 16"/><path d="M3 21v-5h5"/>',
            22, 2.8,
        ),
    )
)

TARGET_ICON = svg(
    '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/>'
    f'<circle cx="12" cy="12" r="2" fill="{YELLOW}"/>',
    30, YELLOW,
)
TROPHY_BODY = (
    '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0z"/>'
    '<path d="M7 6H4v1a3 3 0 0 0 3 3M17 6h3v1a3 3 0 0 1-3 3"/>'
)
WARN_ICON = svg('<path d="M12 3l9 16H3z"/><path d="M12 10v4M12 17h.01"/>', 26)
CHECK_ICON = svg('<path d="M5 12l5 5L20 7"/>', 14, width=3)
CROSS_ICON = svg('<path d="M6 6l12 12M18 6L6 18"/>', 14, width=3)
CROWN_ICON = (
    f'<svg width="30" height="22" viewBox="0 0 30 22" fill="{YELLOW}" aria-hidden="true">'
    '<path d="M2 6l7 6 6-10 6 10 7-6-3 16H5z"/></svg>'
)


# ---------------------------------------------------------------------------
# Styles (sizes come straight from the 390x844 design)
# ---------------------------------------------------------------------------

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Lilita+One&family=Nunito:wght@600;700;800;900&display=swap');

#MainMenu, footer, header[data-testid="stHeader"], [data-testid="InputInstructions"] {{ display: none !important; }}
.stElementContainer:has(style) {{ display: none !important; }}

.stApp {{ background: #150F33; color: #fff; }}
.stApp, .stApp p, .stApp label, .stApp input, .stApp button,
[data-testid="stMarkdownContainer"] {{ font-family: 'Nunito', system-ui, sans-serif; }}
.stMarkdown [data-testid="stMarkdownContainer"] {{ line-height: normal; margin: 0 !important; font-size: 16px; }}

/* Phone frame */
.stMainBlockContainer {{ max-width: 390px !important; padding: 0 !important; margin: 0 auto; }}
[class*="st-key-screen_"] {{
    position: relative; min-height: 844px; padding: 26px 22px 24px; gap: 16px;
    box-sizing: border-box; overflow: hidden;
}}
@media (max-width: 480px) {{
    .stMainBlockContainer {{ max-width: 100% !important; }}
    [class*="st-key-screen_"] {{ min-height: 100dvh; }}
}}
.st-key-screen_home {{ gap: 12px; }}
.st-key-screen_pick {{ gap: 14px; }}
.st-key-modes, .st-key-names, .st-key-zone {{ gap: 8px; }}
.st-key-cta {{ gap: 10px; }}
.st-key-screen_result .st-key-cta {{ gap: 12px; }}
[data-testid="stLayoutWrapper"]:has(> .st-key-cta) {{ margin-top: auto; }}
[data-testid="stHorizontalBlock"] {{ flex-wrap: nowrap !important; gap: 10px !important; }}
[data-testid="stColumn"] {{ min-width: 0 !important; flex: 1 1 0 !important; }}

/* Buttons */
.stButton > button {{
    width: 100%; height: 52px; min-height: 0; padding: 0; border-radius: 16px;
    border: 2px solid #3A2D78 !important; background: #231A4F !important;
    color: #fff !important; box-shadow: 0 4px 0 #0C0820;
    transition: transform .08s, box-shadow .08s;
}}
.stButton > button p {{
    display: flex; align-items: center; justify-content: center; gap: 10px; margin: 0;
    font-family: 'Lilita One', sans-serif; font-size: 20px; line-height: 1.2; color: inherit;
}}
.stButton > button:active {{ transform: translateY(4px); box-shadow: 0 0 0 #0C0820; }}
.stButton > button:focus-visible {{ outline: 3px solid #fff; outline-offset: 2px; }}
.st-key-play button, .st-key-lock button, .st-key-rematch button, .st-key-next_game button {{
    height: 62px !important; border-radius: 20px !important; border: none !important;
    background: {YELLOW} !important; color: #2A1A00 !important; box-shadow: 0 7px 0 #C99A00 !important;
}}
.st-key-play button:active, .st-key-lock button:active,
.st-key-rematch button:active, .st-key-next_game button:active {{
    transform: translateY(7px) !important; box-shadow: 0 0 0 #C99A00 !important;
}}
.st-key-play button p, .st-key-lock button p,
.st-key-rematch button p, .st-key-next_game button p {{ font-size: 24px !important; letter-spacing: 1px; }}
.st-key-play button p {{ font-size: 26px !important; }}
.st-key-leaderboard button, .st-key-new_players button {{ height: 56px !important; }}
.st-key-leaderboard button p, .st-key-new_players button p {{
    font-family: 'Nunito', sans-serif !important; font-weight: 900; font-size: 15px !important;
}}

/* Square icon buttons, pinned to the top corners */
.stElementContainer.st-key-help, .stElementContainer.st-key-pick_back, .stElementContainer.st-key-board_back {{
    position: absolute !important; top: 26px; z-index: 2;
}}
.stElementContainer.st-key-help {{ right: 22px; width: 44px !important; }}
.stElementContainer.st-key-pick_back, .stElementContainer.st-key-board_back {{ left: 22px; width: 48px !important; }}
.st-key-help button, .st-key-pick_back button, .st-key-board_back button {{
    border-radius: 14px !important; box-shadow: none !important;
}}
.st-key-help button {{ height: 44px !important; }}
.st-key-pick_back button, .st-key-board_back button {{ height: 48px !important; }}
.st-key-help button p, .st-key-pick_back button p, .st-key-board_back button p {{ font-size: 0 !important; gap: 0 !important; }}

/* Mode cards */
.st-key-modes .stButton > button {{
    height: 84px; border: 3px solid #3A2D78 !important; border-radius: 18px; box-shadow: none;
}}
.st-key-modes .stButton > button p {{
    flex-direction: column; gap: 4px; font-family: 'Nunito', sans-serif; font-weight: 900; font-size: 15px;
    line-height: normal;
}}
.st-key-modes .stButton > button[data-testid="stBaseButton-primary"] {{
    background: #3A2D78 !important; border-color: {YELLOW} !important; color: {YELLOW} !important;
}}
{BUTTON_ICONS}

/* Text inputs */
[data-testid="stTextInputRootElement"] {{
    height: 52px; box-sizing: border-box; border: 2px solid #3A2D78 !important;
    border-radius: 14px !important; background: #0F0A26 !important;
}}
[data-testid="stTextInputRootElement"]:focus-within {{ border-color: {YELLOW} !important; }}
.stTextInput input {{
    height: 100%; background: transparent !important; color: #fff !important;
    font-weight: 700; font-size: 16px; padding: 0 16px;
}}
.stTextInput input::placeholder {{ color: #8F86C4; opacity: 1; }}

/* Slider: green safe zone 1-80, red danger zone 81-100 */
.stSlider label, .stSlider [data-testid="stSliderThumbValue"],
.stSlider [data-testid="stSliderTickBar"], .stSlider [data-testid="stSliderTickBarMin"],
.stSlider [data-testid="stSliderTickBarMax"] {{ display: none !important; }}
.stSlider, .stSlider [role="group"], .stSlider [role="group"] > div {{
    height: 16px !important; min-height: 0 !important; padding: 0 !important; margin: 0 !important; width: 100% !important;
}}
.stSlider [role="group"] > div > div:first-child {{
    position: absolute !important; inset: 0 !important; width: 100% !important; margin: 0 !important; transform: none !important;
    height: 16px !important; border-radius: 10px !important;
    background: linear-gradient(to right, {MINT} 0 80%, {CORAL} 80% 100%) !important;
}}
.stSlider [role="group"] > div > div:first-child * {{ background: transparent !important; }}
.stSlider [role="group"] div:has(> div > input[type="range"]) {{
    width: 34px !important; height: 34px !important; border-radius: 50% !important;
    background: {YELLOW} !important; border: 4px solid #150F33 !important;
    box-shadow: 0 0 0 3px {YELLOW} !important;
}}

/* Custom blocks */
.na-label {{ font-weight: 900; font-size: 13px; letter-spacing: 1.5px; color: {MUTED}; }}
.na-bar {{ display: flex; align-items: center; justify-content: space-between; }}
.na-title {{ font-family: 'Lilita One', sans-serif; font-size: 46px; line-height: .95; letter-spacing: .5px; color: #fff; }}
.na-title span {{ color: {YELLOW}; }}
.stMarkdown p.na-sub {{ color: {MUTED}; font-weight: 700; font-size: 16px; margin: 8px 0 0; line-height: normal; }}
.na-tiles {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 2px 0; }}
.na-tile {{
    box-sizing: content-box; position: relative; width: 58px; height: 66px; border-radius: 16px;
    display: flex; align-items: center; justify-content: center;
    font-family: 'Lilita One'; font-size: 26px; color: #fff;
}}
.na-tile.dark {{ background: #231A4F; border: 2px solid #3A2D78; box-shadow: 0 5px 0 #0C0820; }}
.na-tag {{
    position: absolute; top: -10px; right: -8px; background: #fff; color: #B8274A;
    font: 900 10px Nunito; padding: 2px 6px; border-radius: 8px;
}}
.na-chips {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }}
.na-chip {{ background: #231A4F; border-radius: 16px; padding: 10px 8px; text-align: center; }}
.na-chip b {{ display: block; font-family: 'Lilita One'; font-weight: 400; font-size: 22px; }}
.na-chip span {{ display: block; font-size: 12px; font-weight: 700; color: {MUTED}; }}
.na-error {{
    background: #4A1530; border: 2px solid {CORAL}; color: #FFB3C1; border-radius: 14px;
    padding: 10px 14px; font-weight: 800; font-size: 15px;
}}
.na-center {{ text-align: center; }}
.na-vs {{
    display: flex; align-items: center; gap: 8px; background: #231A4F;
    border-radius: 22px; padding: 6px 8px 6px 6px; font-family: 'Lilita One'; color: {MUTED};
}}
.na-avatar {{
    box-sizing: content-box; width: 32px; height: 32px; border-radius: 50%; display: flex;
    align-items: center; justify-content: center; font: 900 14px Nunito;
}}
.na-count {{ background: #231A4F; border-radius: 14px; padding: 8px 12px; font-weight: 900; font-size: 13px; color: {YELLOW}; }}
.na-turn {{ font-family: 'Lilita One'; font-size: 34px; line-height: 1.1; margin-top: 2px; color: #fff; overflow-wrap: anywhere; }}
.na-ring {{
    width: 200px; height: 200px; margin: 4px auto; border-radius: 50%; background: #231A4F;
    box-sizing: border-box; display: flex; flex-direction: column; align-items: center;
    justify-content: center; box-shadow: 0 0 0 8px #1D1545, 0 8px 0 8px #0C0820;
}}
.na-ring small {{ font-weight: 900; font-size: 12px; letter-spacing: 2px; color: {MUTED}; }}
.na-ring b {{ font-family: 'Lilita One'; font-weight: 400; font-size: 96px; line-height: 1; color: #fff; }}
.na-badge {{ display: flex; align-items: center; gap: 12px; padding: 12px 14px; border-radius: 16px; }}
.na-badge b {{ font-family: 'Lilita One'; font-weight: 400; font-size: 18px; display: block; }}
.na-badge span {{ font-size: 13px; font-weight: 700; color: #fff; display: block; }}
.na-scale {{ position: relative; height: 17px; font-size: 12px; font-weight: 800; color: {MUTED}; }}
.na-pass {{
    background: #231A4F; border: 2px dashed {YELLOW}; border-radius: 16px; padding: 10px 12px;
    color: #fff; font-weight: 800; font-size: 14px; text-align: center; overflow-wrap: anywhere;
}}
.na-hint {{ text-align: center; color: {MUTED}; font-weight: 700; font-size: 13px; overflow-wrap: anywhere; }}
.na-confetti {{ position: absolute; pointer-events: none; }}
.stElementContainer:has(.na-confetti) {{ position: absolute !important; inset: 0; width: 100% !important; pointer-events: none; }}
.stElementContainer:has(.na-confetti) div:not(.na-confetti) {{ position: static !important; }}
.na-reveal {{ display: flex; flex-direction: column; align-items: center; gap: 6px; padding-top: 8px; text-align: center; }}
.na-trophy {{
    width: 84px; height: 84px; border-radius: 26px; display: flex;
    align-items: center; justify-content: center; transform: rotate(-6deg);
}}
.na-big {{ font-family: 'Lilita One'; font-size: 44px; line-height: 1; margin-top: 10px; color: #fff; overflow-wrap: anywhere; }}
.na-cards {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }}
.na-card {{ border-radius: 22px; padding: 14px 10px; text-align: center; }}
.na-card .name {{ font-weight: 900; font-size: 15px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.na-card .num {{ font-family: 'Lilita One'; font-size: 56px; line-height: 1.1; }}
.na-pill {{ display: inline-flex; align-items: center; gap: 5px; border-radius: 10px; padding: 4px 10px; font-weight: 900; font-size: 12px; white-space: nowrap; }}
.na-box {{ background: #231A4F; border-radius: 20px; padding: 14px; }}
.na-traps {{ display: grid; grid-template-columns: repeat(8, minmax(0, 1fr)); gap: 6px; }}
.na-traps span {{
    height: 32px; border-radius: 9px; display: flex; align-items: center; justify-content: center;
    font: 900 13px Nunito;
}}
.na-boardhead {{ min-height: 48px; padding-left: 60px; display: flex; flex-direction: column; justify-content: center; }}
.na-boardhead b {{ font-family: 'Lilita One'; font-weight: 400; font-size: 30px; line-height: 1; }}
.na-boardhead span {{ font-size: 13px; font-weight: 700; color: {MUTED}; }}
.na-podium {{ display: flex; align-items: flex-end; justify-content: center; gap: 10px; padding-top: 8px; }}
.na-podium > div {{ flex: 1; display: flex; flex-direction: column; align-items: center; gap: 6px; min-width: 0; }}
.na-podium .who {{ font-weight: 900; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.na-step {{
    width: 100%; border-radius: 16px 16px 6px 6px; display: flex; flex-direction: column;
    align-items: center; justify-content: center;
}}
.na-step b {{ font-family: 'Lilita One'; font-weight: 400; }}
.na-rows {{ display: flex; flex-direction: column; gap: 8px; margin-top: 16px; }}
.na-row {{
    display: flex; align-items: center; gap: 10px; background: #231A4F; border-radius: 16px;
    padding: 10px 12px;
}}
.na-row .idx {{ font-family: 'Lilita One'; font-size: 16px; color: #8F86C4; width: 22px; }}
.na-row .match {{ flex: 1; min-width: 0; font-weight: 800; font-size: 14px; overflow-wrap: anywhere; }}
.na-row .na-pill {{ border-radius: 9px; padding: 4px 8px; font-size: 11px; }}
.na-won {{ display: block; max-width: 110px; overflow: hidden; text-overflow: ellipsis; }}
.na-row b, .na-rules b {{ font-weight: 900; }}
.na-rules {{ margin: 0; padding-left: 20px; font-weight: 700; }}
.na-rules li {{ margin: 8px 0; }}
</style>
"""


# ---------------------------------------------------------------------------
# Screens
# ---------------------------------------------------------------------------

@st.dialog("How to play")
def show_rules() -> None:
    html("""
    <ol class="na-rules">
    <li>Pick a number from <b>1 to 100</b>.</li>
    <li>There are <b>16 secret traps</b>: 8 from 1–80 and 8 from 81–100.</li>
    <li>High numbers are riskier, so 100 might be a trap!</li>
    <li>If only one player picks a trap, the other player wins.</li>
    <li>If both pick traps, it's a draw.</li>
    <li>If neither picks a trap, the bigger number wins. Same number is a draw.</li>
    </ol>
    """)


def show_home() -> None:
    html(f"""
    <div style="display:flex;align-items:center;gap:8px;height:44px">
    {TARGET_ICON}
    <span class="na-label" style="letter-spacing:2px">SEASON 1</span>
    </div>
    """)
    wants_help = st.button("How to play", key="help")
    html("""
    <div class="na-title">NUMBER<br><span>ADVENTURE</span></div>
    <p class="na-sub">Pick a number. Dodge the traps. Win big.</p>
    """)
    html(f"""
    <div class="na-tiles">
    <div class="na-tile dark" style="transform:rotate(-6deg)">12</div>
    <div class="na-tile" style="background:{MINT};color:#0B3A2C;box-shadow:0 5px 0 #1C9C74;transform:rotate(4deg)">47</div>
    <div class="na-tile" style="background:{YELLOW};color:#2A1A00;box-shadow:0 5px 0 #C99A00;font-size:34px;transform:rotate(-3deg)">?</div>
    <div class="na-tile dark" style="transform:rotate(5deg)">88</div>
    <div class="na-tile" style="background:{CORAL};color:#3A0010;box-shadow:0 5px 0 #B8274A;font-size:22px;transform:rotate(-5deg)">100<span class="na-tag">TRAP</span></div>
    </div>
    """)
    html(f"""
    <div class="na-chips">
    <div class="na-chip"><b style="color:{YELLOW}">1–100</b><span>any number</span></div>
    <div class="na-chip"><b style="color:{CORAL}">16</b><span>secret traps</span></div>
    <div class="na-chip"><b style="color:{MINT}">Biggest</b><span>safe wins</span></div>
    </div>
    """)

    mode = st.session_state.game_mode
    with st.container(key="modes"):
        html(label("CHOOSE YOUR BATTLE"))
        for column, text, key, value in zip(
            st.columns(2),
            ("vs Friend", "vs Computer"),
            ("mode_friend", "mode_cpu"),
            (FRIEND_MODE, COMPUTER_MODE),
        ):
            column.button(
                text,
                key=key,
                type="primary" if mode == value else "secondary",
                on_click=set_mode,
                args=(value,),
                width="stretch",
            )

    with st.container(key="names"):
        st.text_input(
            "Your name", max_chars=24, key="player_one_name",
            placeholder="Your name", label_visibility="collapsed",
        )
        if mode == FRIEND_MODE:
            st.text_input(
                "Friend's name", max_chars=24, key="player_two_name",
                placeholder="Friend's name", label_visibility="collapsed",
            )

    with st.container(key="cta"):
        if st.session_state.start_error:
            html(f'<div class="na-error">{escape(st.session_state.start_error)}</div>')
        st.button("PLAY NOW", key="play", on_click=on_start, width="stretch")

    if wants_help:
        show_rules()


def show_pick(game: dict) -> None:
    player_one, player_two = game["players"]
    is_first = game["phase"] == "player_one"
    current = player_one if is_first else player_two
    game_number = min(len(st.session_state.history) + 1, 5)

    st.button("Back to home", key="pick_back", on_click=back_to_home)
    html(f"""
    <div class="na-bar" style="min-height:48px">
    <span style="width:48px"></span>
    <div class="na-vs">
    <span class="na-avatar" style="background:{YELLOW};color:#2A1A00">{initial(player_one)}</span>
    <span>VS</span>
    <span class="na-avatar" style="background:#3A2D78;color:#fff">{initial(player_two)}</span>
    </div>
    <div class="na-count">GAME {game_number}/5</div>
    </div>
    """)
    html(f"""
    <div class="na-center">
    <div class="na-label" style="letter-spacing:2px">PLAYER {1 if is_first else 2}</div>
    <div class="na-turn">{escape(current)}, your turn!</div>
    </div>
    """)

    if not is_first:
        html(f'<div class="na-pass">Pass the phone to {escape(current)}. No peeking at the first number!</div>')

    n = st.session_state.pick_n
    hot = n > 80
    colour = CORAL if hot else MINT
    zone_title = "DANGER ZONE" if hot else "SAFE-ISH ZONE"
    zone_text = (
        "8 traps hide in 81–100 · 40% risk" if hot else "8 traps hide in 1–80 · 10% risk"
    )

    html(f"""
    <div class="na-ring" style="border:10px solid {colour}">
    <small>LUCKY NUMBER</small><b>{n}</b>
    </div>
    """)
    html(f"""
    <div class="na-badge" style="background:{'#4A1530' if hot else '#0E3B33'};border:2px solid {colour};color:{colour}">
    {WARN_ICON}<div><b>{zone_title}</b><span>{zone_text}</span></div>
    </div>
    """)

    with st.container(key="zone"):
        st.slider(
            "Choose your lucky number", 1, 100, key="pick_n", label_visibility="collapsed"
        )
        html("""
        <div class="na-scale">
        <span style="position:absolute;left:0">1</span>
        <span style="position:absolute;left:80%;transform:translateX(-50%)">80</span>
        <span style="position:absolute;right:0">100</span>
        </div>
        """)

    for column, step in zip(st.columns(4), (-10, -1, 1, 10)):
        column.button(
            f"{step:+d}".replace("-", "−"),
            key=f"nudge_{step}",
            on_click=nudge,
            args=(step,),
            width="stretch",
        )

    with st.container(key="cta"):
        st.button("LOCK IT IN", key="lock", on_click=lock_in, width="stretch")
        if not is_first:
            hint = "Lock it in to reveal the traps!"
        elif game["mode"] == FRIEND_MODE:
            hint = f"Then pass the phone to {escape(player_two)}. No peeking!"
        else:
            hint = "The computer picks right after you."
        html(f'<div class="na-hint">{hint}</div>')


def player_card(name: str, score: int, trapped: bool, winner: str | None) -> str:
    if trapped:
        style = f"background:#231A4F;border:3px solid {CORAL};box-shadow:0 6px 0 #B8274A;transform:rotate(2deg)"
        num = f'<div class="num" style="color:{CORAL};text-decoration:line-through;text-decoration-thickness:4px">{score}</div>'
        pill = f'<span class="na-pill" style="background:#4A1530;color:#FF8FA3">{CROSS_ICON}BOOM · TRAP</span>'
    elif name == winner:
        style = f"background:#2C2360;border:3px solid {YELLOW};box-shadow:0 6px 0 #C99A00"
        num = f'<div class="num" style="color:{YELLOW}">{score}</div>'
        pill = f'<span class="na-pill" style="background:#0E3B33;color:{MINT}">{CHECK_ICON}SAFE · WINNER</span>'
    elif winner is None:
        style = "background:#231A4F;border:3px solid #6C5CC4;box-shadow:0 6px 0 #0C0820"
        num = f'<div class="num" style="color:#D9D2FF">{score}</div>'
        pill = '<span class="na-pill" style="background:#3A2D78;color:#D9D2FF">DRAW</span>'
    else:
        style = "background:#231A4F;border:3px solid #3A2D78;box-shadow:0 6px 0 #0C0820"
        num = f'<div class="num" style="color:#fff">{score}</div>'
        pill = f'<span class="na-pill" style="background:#0E3B33;color:{MINT}">{CHECK_ICON}SAFE PICK</span>'
    return f'<div class="na-card" style="{style}"><div class="name">{escape(name)}</div>{num}{pill}</div>'


def show_result(game: dict) -> None:
    player_one, player_two = game["players"]
    score_one = game["choices"][player_one]
    score_two = game["choices"][player_two]
    trap_one = score_one in game["traps"]
    trap_two = score_two in game["traps"]
    winner = get_winner(game)

    if trap_one and trap_two:
        headline, sub = "DOUBLE TROUBLE!", "You both found a trap. It's a draw!"
    elif trap_one:
        headline, sub = f"{player_two} wins!", f"{player_one} stepped on a trap"
    elif trap_two:
        headline, sub = f"{player_one} wins!", f"{player_two} stepped on a trap"
    elif winner is None:
        headline, sub = "IT'S A DRAW!", "Same number, same luck"
    else:
        headline, sub = f"{winner} wins!", "Bigger safe number takes it"

    trophy_bg = YELLOW if winner else "#3A2D78"
    trophy_shadow = "#C99A00" if winner else "#0C0820"
    trophy_colour = "#2A1A00" if winner else "#D9D2FF"

    chosen = {score_one, score_two}
    chips = []
    for number in sorted(game["traps"]):
        if number in chosen:
            chip_style = f"background:{CORAL};color:#3A0010;box-shadow:0 0 0 2px #fff"
        elif number > 80:
            chip_style = "background:#4A1530;color:#FF8FA3"
        else:
            chip_style = "background:#3A2D78;color:#fff"
        chips.append(f'<span style="{chip_style}">{number}</span>')

    html(f"""
    <div class="na-confetti" style="top:70px;left:30px;width:10px;height:18px;background:{YELLOW};border-radius:3px;transform:rotate(25deg)"></div>
    <div class="na-confetti" style="top:120px;right:36px;width:12px;height:12px;background:{MINT};border-radius:50%"></div>
    <div class="na-confetti" style="top:44px;right:90px;width:8px;height:16px;background:{CORAL};border-radius:3px;transform:rotate(-30deg)"></div>
    <div class="na-confetti" style="top:160px;left:62px;width:9px;height:9px;background:{MUTED};border-radius:2px;transform:rotate(45deg)"></div>
    """)
    html(f"""
    <div class="na-reveal">
    <div class="na-label" style="letter-spacing:3px">THE BIG REVEAL</div>
    <div class="na-trophy" style="background:{trophy_bg};box-shadow:0 7px 0 {trophy_shadow}">
    {svg(TROPHY_BODY, 48, trophy_colour, 2.2)}
    </div>
    <div class="na-big">{escape(headline.upper())}</div>
    <p class="na-sub" style="font-size:15px;margin:0">{escape(sub)}</p>
    </div>
    """)
    html(f"""
    <div class="na-cards">
    {player_card(player_one, score_one, trap_one, winner)}
    {player_card(player_two, score_two, trap_two, winner)}
    </div>
    """)
    html(f"""
    <div class="na-box">
    <div class="na-bar" style="margin-bottom:10px">
    <span class="na-label">THE 16 SNEAKY TRAPS</span>
    <span style="font-size:12px;font-weight:800;color:#FF8FA3">8 low · 8 high</span>
    </div>
    <div class="na-traps">{''.join(chips)}</div>
    </div>
    """)

    with st.container(key="cta"):
        st.button("REMATCH", key="rematch", on_click=rematch, width="stretch")
        board_col, new_col = st.columns(2)
        board_col.button(
            "Leaderboard", key="leaderboard", on_click=set_view, args=("board",), width="stretch"
        )
        new_col.button(
            "New players", key="new_players", on_click=start_with_new_players, width="stretch"
        )


def podium_place(place: int, name: str, wins: int) -> str:
    wins_text = f"{wins} win{'' if wins == 1 else 's'}"
    if place == 1:
        avatar = f"width:64px;height:64px;font-size:24px;background:{YELLOW};color:#2A1A00;border:3px solid #fff"
        step = f"height:112px;background:{YELLOW};color:#2A1A00;box-shadow:0 6px 0 #C99A00"
        number, caption, who = "font-size:40px", "font-size:13px;font-weight:900", "15px"
    else:
        metal, height, size = ("#C9D1E8", 80, 30) if place == 2 else ("#E0A16A", 60, 26)
        avatar = f"width:52px;height:52px;font-size:20px;background:#3A2D78;color:#fff;border:3px solid {metal}"
        step = f"height:{height}px;background:#2C2360"
        number = f"font-size:{size}px;color:{metal}"
        caption, who = f"font-size:12px;font-weight:800;color:{MUTED}", "14px"
    return f"""
    <div>{CROWN_ICON if place == 1 else ''}
    <span class="na-avatar" style="{avatar}">{initial(name)}</span>
    <span class="who" style="font-size:{who}">{escape(name)}</span>
    <div class="na-step" style="{step}"><b style="{number}">{place}</b><span style="{caption}">{wins_text}</span></div>
    </div>
    """


def show_tournament() -> None:
    history = st.session_state.history

    standings: dict[str, int] = {}
    for match in history:
        for player in match["players"]:
            standings.setdefault(player, 0)
        if match["winner"] is not None:
            standings[match["winner"]] += 1
    ranked = sorted(standings.items(), key=lambda item: (-item[1], item[0].casefold()))[:3]
    podium = "".join(
        # An empty third column keeps first place centred when only two people have played
        podium_place(place, *ranked[place - 1]) if place <= len(ranked) else "<div></div>"
        for place in (2, 1, 3)
    )

    rows = []
    for index, match in enumerate(history, start=1):
        winner = match["winner"]
        picks = []
        for player, score, trapped in zip(match["players"], match["choices"], match["traps"]):
            colour = CORAL if trapped else YELLOW if player == winner else "#fff"
            picks.append(f'{escape(player)} <b style="color:{colour}">{score}</b>')

        if winner is not None:
            badge = (
                f'<span class="na-pill" style="background:#0E3B33;color:{MINT}">'
                f'<span class="na-won">{escape(winner.upper())} WON</span></span>'
            )
        elif all(match["traps"]):
            badge = '<span class="na-pill" style="background:#4A1530;color:#FF8FA3">DOUBLE TRAP</span>'
        else:
            badge = '<span class="na-pill" style="background:#3A2D78;color:#D9D2FF">DRAW</span>'
        rows.append(
            f'<div class="na-row"><span class="idx">#{index}</span>'
            f'<span class="match">{" · ".join(picks)}</span>{badge}</div>'
        )

    st.button("Back", key="board_back", on_click=set_view, args=("game",))
    html('<div class="na-boardhead"><b>TOURNAMENT</b><span>Last 5 games</span></div>')
    html(f'<div class="na-podium">{podium}</div>')
    html(f"""
    <div class="na-label" style="margin-top:4px">RECENT GAMES</div>
    <div class="na-rows">{''.join(rows)}</div>
    """)
    with st.container(key="cta"):
        st.button("NEXT GAME", key="next_game", on_click=rematch, width="stretch")


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

st.set_page_config(page_title="Number Adventure", page_icon="🎯", layout="centered")
st.markdown(CSS, unsafe_allow_html=True)

defaults = {
    "game": None,
    "view": "game",
    "history": [],
    "games_without_100_trap": 0,
    "game_mode": FRIEND_MODE,
    "player_one_name": "",
    "player_two_name": "",
    "start_error": "",
    "pick_n": 50,
    "celebrate": False,
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

game = st.session_state.game
if game is None:
    with st.container(key="screen_home"):
        show_home()
elif game["phase"] != "result":
    with st.container(key="screen_pick"):
        show_pick(game)
elif st.session_state.view == "board":
    with st.container(key="screen_board"):
        show_tournament()
else:
    with st.container(key="screen_result"):
        show_result(game)
    if st.session_state.celebrate:
        (st.snow if get_winner(game) is None else st.balloons)()
        st.session_state.celebrate = False
