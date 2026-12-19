"""Colour palettes for the blueprint look. Every widget is drawn from these tokens."""

LIGHT = dict(
    name="light",
    bg="#F4F7FB", panel="#EDF3FA", grid="#C6D8ED", border="#0E2A4D",
    ink="#0E2A4D", ink2="#2C4C74", muted="#567499", soft="#C6D8ED",
    accent="#1D5BB8", cyan="#0284C7", teal="#0F766E", amber="#B45309",
    paper="#FFFFFF", tag_text="#FFFFFF", deep="#0C2340",
    levels=["#E4ECF6", "#B7D0EE", "#6FA3DF", "#1D5BB8", "#0C2340"],
)

DARK = dict(
    name="dark",
    bg="#07162B", panel="#0D2442", grid="#1B4272", border="#5EA8F0",
    ink="#ECF5FF", ink2="#B3D4F7", muted="#72A2D4", soft="#1B4272",
    accent="#5EA8F0", cyan="#38BDF8", teal="#2DD4BF", amber="#F59E0B",
    paper="#0A1E38", tag_text="#07162B", deep="#ECF5FF",
    levels=["#0F2A4C", "#1F4F86", "#2F78C4", "#5EA8F0", "#CFE6FF"],
)

THEMES = {"light": LIGHT, "dark": DARK}

MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
SANS = "Inter,'Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif"
