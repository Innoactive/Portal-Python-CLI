# The page the local OAuth callback server shows in the browser after sign-in.
#
# The callback server answers exactly one request and then shuts down, so this page must be
# self-contained: logo and favicon are inlined, nothing else is fetched from localhost.
# Colors, radii and typefaces follow innoactive.io (Portal accent: #2563eb).

from html import escape
from string import Template
from urllib.parse import quote

# Innoactive wordmark, from the innoactive.io site footer. Filled with currentColor.
_LOGO_PATHS = (
    "M17.73,0v114.51H0V0h17.73Z",
    (
        "M51.88,114.5h-16.47V26.14h14.33l.72,7.34c4.84-5.91,11.46-8.95,19.52-8.95,14.68,0,22.92,"
        "10.74,22.92,30.98v59h-16.47v-58.64c0-11.82-3.94-16.65-11.46-16.65-6.09,0-10.39,3.04-13.07,"
        "6.98v68.3h-.02Z"
    ),
    (
        "M124.94,114.5h-16.47V26.14h14.33l.72,7.34c4.84-5.91,11.46-8.95,19.52-8.95,14.68,0,22.92,"
        "10.74,22.92,30.98v59h-16.47v-58.64c0-11.82-3.94-16.65-11.46-16.65-6.09,0-10.39,3.04-13.07,"
        "6.98v68.3h-.02Z"
    ),
    (
        "M236.85,86.39c0,17.01-9.85,29.72-28.83,29.72s-28.83-12.53-28.83-29.72v-31.78c0-17.19,"
        "9.67-30.08,28.83-30.08s28.83,12.71,28.83,30.08v31.78ZM195.49,85.67c0,11.28,4.12,16.83,"
        "12.53,16.83s12.36-5.55,12.36-16.83v-30.53c0-11.28-3.94-16.83-12.36-16.83s-12.53,5.55-12.53,"
        "16.83v30.53Z"
    ),
    (
        "M250.1,46.02c4.48-12.71,12.89-21.67,26.5-21.67,17.01,0,24.17,11.64,24.17,28.47v44.67c0,"
        "3.94,1.79,6.27,5.37,6.27h0l4.06,10.01c-3.09,1.3-7.1,1.81-9.79,1.81-6.8,0-10.92-3.04-13.43-"
        "7.16-4.83,5.19-10.92,7.52-18.08,7.52-12.89,0-21.13-9.85-21.13-24.89,0-16.47,8.59-29.19,"
        "32.05-29.19h4.48v-9.22c0-10.56-3.22-14.5-9.85-14.5-5.73,0-10.21,4.12-13.25,12.89l-11.1-"
        "5.01ZM284.3,97.13v-23.1h-4.48c-12,0-16.29,5.73-16.29,15.58,0,10.56,3.76,13.97,9.31,13.97,"
        "5.2,0,8.6-2.15,11.46-6.45Z"
    ),
    (
        "M356.82,50.85c-2.15-8.95-6.44-12.35-12.18-12.35-7.7,0-12.36,4.83-12.36,16.65v30.35c0,"
        "11.82,4.48,16.83,12.36,16.83,6.09,0,10.03-3.58,12.36-12.89l12.36,3.94c-3.58,14.32-12.36,"
        "22.74-26.14,22.74-18.26,0-27.22-13.61-27.22-29.9v-31.6c0-16.83,9.13-30.08,27.22-30.08,"
        "12.89,0,22.2,8.24,25.78,22.2l-12.18,4.11Z"
    ),
    (
        "M416.63,43.15h-17.01v48.61c0,7.34,3.4,10.92,9.13,10.92,2.33,0,3.38-.11,4.47-.54l3.76,"
        "9.85c-3.76,2.33-8.42,3.94-14.15,3.94-13.61,0-19.7-8.41-19.7-24.71v-47.18l-9.31-2.33v-"
        "11.63l10.21-.72.57-14.93,15.01-4.77v20.05h17.01v13.44h0Z"
    ),
    "M446.53,26.14v88.36h-16.47V26.14h16.47ZM445.64,0v17.55h-14.86V0h14.86Z",
    "M500.79,114.5h-18.8l-24.35-88.36h18.08l15.76,72.07,15.94-72.07h18.08l-24.71,88.36Z",
    (
        "M548.06,73.41v12.08c0,11.28,4.66,16.83,13.25,16.83,6.8,0,10.56-3.76,13.43-14.15l12.36,"
        "3.94c-3.76,16.29-12.36,23.99-27.4,23.99-18.26,0-27.93-12.89-27.93-30.08v-31.6c0-16.83,"
        "9.49-29.9,27.93-29.9s27.04,13.25,27.04,30.62v18.26h-38.68ZM548.06,62.49h23.82v-8.77c0-"
        "10.74-4.12-15.76-11.82-15.76-8.24,0-12,5.19-12,15.76v8.77Z"
    ),
    (
        "M614.75,107.12c0,4.4-3.69,8.99-8.77,8.99s-8.77-4.59-8.77-8.99v-1.23c0-4.4,3.62-8.92,"
        "8.77-8.92s8.77,4.52,8.77,8.92v1.23ZM599,107.12c0,3.88,2.87,7.2,6.9,7.2s7.13-3.32,7.13-"
        "7.2v-1.23c0-3.95-2.95-7.28-7.13-7.28s-6.9,3.32-6.9,7.28v1.23ZM605.91,107.94h-1.34v3.77h-"
        "2.31v-10.86h4.03c2.69,0,3.95,1.34,3.95,3.51,0,1.64-.75,2.84-2.16,3.21l2.61,4.14h-2.46l-"
        "2.32-3.77ZM604.56,106.3h1.64c1.27,0,1.64-.67,1.64-1.87s-.37-1.72-1.64-1.72h-1.64v3.59Z"
    ),
)

_LOGO_SVG = (
    '<svg class="wordmark" viewBox="0 0 614.75 118.61" role="img" aria-label="Innoactive">'
    + "".join(f'<path d="{d}"/>' for d in _LOGO_PATHS)
    + "</svg>"
)

# The innoactive.io favicon ("Ia" on a black disc), inlined so the tab gets an icon even
# though the callback server is gone by the time the browser asks for /favicon.ico.
_FAVICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 176 176">'
    '<circle cx="88" cy="88" r="88" fill="#0a0a0a"/>'
    '<g fill="#fff" transform="translate(45.04 34.67) scale(0.92)">'
    f'<path d="{_LOGO_PATHS[0]}"/>'
    f'<path transform="translate(-216.81 0)" d="{_LOGO_PATHS[4]}"/>'
    "</g></svg>"
)

_FAVICON_HREF = "data:image/svg+xml," + quote(_FAVICON_SVG)

# Path of the light streak, shared by its glow, body and core layers.
_STREAK_PATH = "M-120 812C260 836 640 776 930 560S1300 150 1580 40"

_PAGE = Template("""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark light">
<meta name="theme-color" content="#0a0a0a" media="(prefers-color-scheme: dark)">
<meta name="theme-color" content="#fafafa" media="(prefers-color-scheme: light)">
<meta name="robots" content="noindex">
<title>$title · Innoactive Portal</title>
<link rel="icon" href="$favicon" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400..600&amp;family=DM+Mono:wght@400&amp;display=swap">
<style>
  :root {
    --bg: linear-gradient(160deg, #2a2a2a 0%, #181818 40%, #0a0a0a 100%);
    --bg-base: #0a0a0a;
    --heading: #fff;
    --text: #e5e5e5;
    --subtext: #a3a3a3;
    --rule: #ffffff2e;
    --portal: #3b82f6;
    --portal-deep: #1d4ed8;
    --portal-hot: #dbeafe;
    --streak-glow: .6;
    --danger: #f87171;
    --danger-bg: #f871711a;
    --danger-border: #f8717166;
    --code-bg: #ffffff0f;
    --muted-streak: #737373;
    --muted-streak-hot: #d4d4d4;
    --sans: "DM Sans", ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    --mono: "DM Mono", ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
  }
  @media (prefers-color-scheme: light) {
    :root {
      --bg: linear-gradient(160deg, #e5e5e5 0%, #ededed 40%, #f5f5f5 100%);
      --bg-base: #fafafa;
      --heading: #171717;
      --text: #404040;
      --subtext: #525252;
      --rule: #17171740;
      --portal: #2563eb;
      --portal-deep: #1d4ed8;
      --portal-hot: #93c5fd;
      --streak-glow: .22;
      --danger: #b91c1c;
      --danger-bg: #b91c1c0f;
      --danger-border: #b91c1c59;
      --code-bg: #0000000d;
      --muted-streak: #a3a3a3;
      --muted-streak-hot: #525252;
    }
  }

  * { box-sizing: border-box; }

  html { background: var(--bg-base); }

  body {
    margin: 0;
    min-height: 100vh;
    min-height: 100dvh;
    display: grid;
    grid-template-rows: auto 1fr auto;
    padding: clamp(24px, 4vw, 48px) clamp(24px, 7vw, 112px);
    background: var(--bg);
    color: var(--text);
    font-family: var(--sans);
    font-size: 1.125rem;
    line-height: 1.55;
    -webkit-font-smoothing: antialiased;
    text-rendering: optimizeLegibility;
    overflow-x: hidden;
  }

  ::selection { background: var(--portal); color: #fff; }

  .streak {
    position: fixed;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
  }
  .streak path { fill: none; stroke-linecap: round; }
  .streak .glow { stroke: url(#streak-glow); stroke-width: 120; opacity: var(--streak-glow); filter: blur(36px); }
  .streak .body { stroke: url(#streak-gradient); stroke-width: 16; filter: blur(5px); }
  .streak .core { stroke: url(#streak-core); stroke-width: 2.5; }
  .stop-deep { stop-color: var(--portal-deep); }
  .stop-portal { stop-color: var(--portal); }
  .stop-hot { stop-color: var(--portal-hot); }

  .is-error .streak .glow { display: none; }
  .is-error .stop-deep, .is-error .stop-portal { stop-color: var(--muted-streak); }
  .is-error .stop-hot { stop-color: var(--muted-streak-hot); }

  /* The one moment of motion: the streak runs in from the left once. On a failed sign-in
     it stops halfway, the connection never arrives. */
  .streak path { stroke-dasharray: 1 1; stroke-dashoffset: 0; }
  .is-error .streak path { stroke-dashoffset: .48; }
  @media (prefers-reduced-motion: no-preference) {
    .streak path { animation: run-in 1.6s cubic-bezier(.22, .8, .16, 1) .12s both; }
    .is-error .streak path { animation-name: run-in-error; }
  }
  @keyframes run-in { from { stroke-dashoffset: 1; } to { stroke-dashoffset: 0; } }
  @keyframes run-in-error { from { stroke-dashoffset: 1; } to { stroke-dashoffset: .48; } }

  header, main, footer { position: relative; }

  .lockup {
    display: flex;
    align-items: center;
    gap: 14px;
    color: var(--heading);
  }
  .wordmark { display: block; height: 19px; width: auto; fill: currentColor; }
  .lockup .rule { width: 1px; height: 20px; background: var(--rule); }
  .lockup .product { font-size: 1.0625rem; font-weight: 500; letter-spacing: -.01em; line-height: 1; }

  main {
    align-self: center;
    max-width: 34rem;
    padding: 12vh 0 16vh;
  }

  h1 {
    margin: 0 0 .4em;
    color: var(--heading);
    font-size: clamp(2.5rem, 7vw, 4.75rem);
    font-weight: 600;
    font-variation-settings: "opsz" 40;
    letter-spacing: -.04em;
    line-height: 1;
    text-wrap: balance;
  }

  p { margin: 0; max-width: 30rem; text-wrap: pretty; }
  p + p { margin-top: .75em; }

  code {
    font-family: var(--mono);
    font-size: .875em;
    padding: .12em .4em;
    border-radius: 6px;
    background: var(--code-bg);
    color: var(--heading);
    white-space: nowrap;
  }

  .reason {
    margin: 1.5rem 0;
    padding: 14px 18px;
    border: 1px solid var(--danger-border);
    border-radius: 10px;
    background: var(--danger-bg);
    font-size: 1rem;
    line-height: 1.5;
  }
  .reason code { display: block; width: fit-content; margin: 0 0 .35rem; padding: 0; background: none; color: var(--danger); }
  .reason p { color: var(--heading); }

  footer {
    color: var(--subtext);
    font-size: .875rem;
    line-height: 1.5;
  }
  footer code { font-size: .9em; color: inherit; background: none; padding: 0; }

  @media (max-width: 520px) {
    body { font-size: 1.0625rem; }
    main { padding: 8vh 0 18vh; }
  }
</style>
</head>
<body class="$state_class">
<svg class="streak" viewBox="0 0 1440 900" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
  <defs>
    <linearGradient id="streak-glow" gradientUnits="userSpaceOnUse" x1="0" y1="820" x2="1440" y2="80">
      <stop offset=".12" class="stop-deep" stop-opacity="0"/>
      <stop offset=".55" class="stop-deep" stop-opacity=".8"/>
      <stop offset="1" class="stop-portal"/>
    </linearGradient>
    <linearGradient id="streak-gradient" gradientUnits="userSpaceOnUse" x1="0" y1="820" x2="1440" y2="80">
      <stop offset="0" class="stop-deep" stop-opacity="0"/>
      <stop offset=".35" class="stop-deep"/>
      <stop offset=".72" class="stop-portal"/>
      <stop offset="1" class="stop-hot"/>
    </linearGradient>
    <linearGradient id="streak-core" gradientUnits="userSpaceOnUse" x1="0" y1="820" x2="1440" y2="80">
      <stop offset="0" class="stop-hot" stop-opacity="0"/>
      <stop offset=".45" class="stop-hot" stop-opacity=".55"/>
      <stop offset="1" class="stop-hot"/>
    </linearGradient>
  </defs>
  <path class="glow" pathLength="1" d="$streak"/>
  <path class="body" pathLength="1" d="$streak"/>
  <path class="core" pathLength="1" d="$streak"/>
</svg>
<header>
  <div class="lockup">$logo<span class="rule" aria-hidden="true"></span><span class="product">Portal</span></div>
</header>
<main>
  <h1>$headline</h1>
$body
</main>
<footer>
  <p>This page comes from the <code>innoactive-portal</code> CLI running on your computer.</p>
</footer>
</body>
</html>
""")


def render_callback_page(
    error: str | None = None, error_description: str | None = None
) -> str:
    """Render the HTML shown in the browser once Portal redirects back to the CLI.

    Without an error the page tells the user to return to the terminal, where the CLI
    finishes the token exchange. With an error it shows what Portal sent back and how to
    retry. Both values come from the redirect's query string and are escaped.
    """
    if error:
        reason = escape(error_description or "Portal did not say why.")
        body = (
            "  <p>Portal stopped the sign-in and sent back this reason:</p>\n"
            f'  <div class="reason"><code>{escape(error)}</code><p>{reason}</p></div>\n'
            "  <p>Run <code>innoactive-portal auth login</code> in your terminal to try "
            "again.</p>"
        )
        return _PAGE.substitute(
            title="Sign-in failed",
            headline="Sign-in failed",
            state_class="is-error",
            body=body,
            logo=_LOGO_SVG,
            favicon=_FAVICON_HREF,
            streak=_STREAK_PATH,
        )

    body = "  <p>Return to your terminal to finish. You can close this tab.</p>"
    return _PAGE.substitute(
        title="Signed in",
        headline="You’re signed in",
        state_class="is-success",
        body=body,
        logo=_LOGO_SVG,
        favicon=_FAVICON_HREF,
        streak=_STREAK_PATH,
    )
