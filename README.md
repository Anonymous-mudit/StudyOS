from pathlib import Path

GITHUB_USER = "Anonymous-mudit"
REPO_NAME = "StudyOS"
MAINTAINER_NAME = "Mudit Bhardwaj"
VERSION = "4.2.1"

ASSETS = Path("assets")


def _studyos_logo_svg(cx: float, cy: float, size: float) -> str:
    amber_poly = [
        (0.20, 0.35), (0.50, 0.175), (0.80, 0.35), (0.80, 0.415),
        (0.73, 0.455), (0.64, 0.405), (0.69, 0.375), (0.50, 0.265),
        (0.28, 0.395), (0.59, 0.575), (0.50, 0.625), (0.20, 0.455),
    ]
    white_poly = [(1.0 - x, 1.0 - y) for (x, y) in amber_poly]
    ox = cx - size / 2
    oy = cy - size / 2

    def fmt(pts: list[tuple[float, float]]) -> str:
        return " ".join(f"{ox + x * size:.1f},{oy + y * size:.1f}" for x, y in pts)

    return (
        f'<polygon points="{fmt(amber_poly)}" fill="url(#amberGrad)" filter="url(#glowAmber)" />\n'
        f'      <polygon points="{fmt(white_poly)}" fill="#F4F5F7" />'
    )


HERO_BANNER_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 360" width="100%" role="img" aria-label="StudyOS v4.2.1 Tactical Student Workspace">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#07080B" />
      <stop offset="52%" stop-color="#10131A" />
      <stop offset="100%" stop-color="#08090C" />
    </linearGradient>
    <linearGradient id="amberGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFE08A" />
      <stop offset="50%" stop-color="#F5A623" />
      <stop offset="100%" stop-color="#D97706" />
    </linearGradient>
    <linearGradient id="titleSheen" x1="-100%" y1="0%" x2="200%" y2="0%">
      <stop offset="0%" stop-color="#E2E8F0" />
      <stop offset="42%" stop-color="#FFFFFF" />
      <stop offset="50%" stop-color="#F5A623" />
      <stop offset="58%" stop-color="#FFFFFF" />
      <stop offset="100%" stop-color="#CBD5E1" />
      <animate attributeName="x1" values="-120%;120%" dur="5.5s" repeatCount="indefinite" />
      <animate attributeName="x2" values="20%;260%" dur="5.5s" repeatCount="indefinite" />
    </linearGradient>
    <linearGradient id="scanBeam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#F5A623" stop-opacity="0" />
      <stop offset="50%" stop-color="#F5A623" stop-opacity="0.12" />
      <stop offset="100%" stop-color="#F5A623" stop-opacity="0" />
    </linearGradient>
    <linearGradient id="radarWedge" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F5A623" stop-opacity="0.30" />
      <stop offset="100%" stop-color="#F5A623" stop-opacity="0" />
    </linearGradient>
    <pattern id="microGrid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="#181D26" stroke-width="1" />
      <circle cx="0" cy="0" r="1" fill="#273040" />
    </pattern>
    <filter id="glowAmber" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="3.5" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <filter id="glowEmerald" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="3" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <clipPath id="outerClip">
      <rect x="2" y="2" width="1196" height="356" rx="16" />
    </clipPath>
    <style>
      .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
      .sans { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, sans-serif; }
      .beam { animation: beamMove 7s ease-in-out infinite; }
      .float-y { animation: floatY 4.2s ease-in-out infinite; }
      .pulse { animation: pulseOp 2s ease-in-out infinite; }
      .b1 { transform-box: fill-box; transform-origin: bottom; animation: eq 1.05s ease-in-out infinite; }
      .b2 { transform-box: fill-box; transform-origin: bottom; animation: eq 0.78s ease-in-out 0.15s infinite; }
      .b3 { transform-box: fill-box; transform-origin: bottom; animation: eq 1.25s ease-in-out 0.08s infinite; }
      .b4 { transform-box: fill-box; transform-origin: bottom; animation: eq 0.88s ease-in-out 0.30s infinite; }
      .b5 { transform-box: fill-box; transform-origin: bottom; animation: eq 1.12s ease-in-out 0.22s infinite; }
      .b6 { transform-box: fill-box; transform-origin: bottom; animation: eq 0.94s ease-in-out 0.05s infinite; }
      .b7 { transform-box: fill-box; transform-origin: bottom; animation: eq 1.18s ease-in-out 0.28s infinite; }
      @keyframes beamMove { 0% { transform: translateX(-280px); } 100% { transform: translateX(1340px); } }
      @keyframes floatY { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-4px); } }
      @keyframes pulseOp { 0%, 100% { opacity: 1; } 50% { opacity: 0.22; } }
      @keyframes eq { 0%, 100% { transform: scaleY(0.22); } 50% { transform: scaleY(1); } }
    </style>
  </defs>

  <g clip-path="url(#outerClip)">
    <rect x="2" y="2" width="1196" height="356" rx="16" fill="url(#bgGrad)" />
    <rect x="2" y="2" width="1196" height="356" fill="url(#microGrid)" opacity="0.6" />

    <!-- Ambient Radial Glows -->
    <circle cx="176" cy="172" r="185" fill="#F5A623" opacity="0.065" />
    <circle cx="1090" cy="64" r="150" fill="#34D399" opacity="0.045" />
    <circle cx="650" cy="350" r="220" fill="#60A5FA" opacity="0.03" />

    <!-- Sweeping Tactical Scan Beam -->
    <rect class="beam" x="0" y="0" width="240" height="360" fill="url(#scanBeam)" />

    <!-- Precision Corner Brackets -->
    <path d="M 22 44 L 22 22 L 44 22" fill="none" stroke="#F5A623" stroke-width="2" opacity="0.85" />
    <path d="M 1156 22 L 1178 22 L 1178 44" fill="none" stroke="#F5A623" stroke-width="2" opacity="0.85" />
    <path d="M 22 316 L 22 338 L 44 338" fill="none" stroke="#2C3340" stroke-width="2" />
    <path d="M 1156 338 L 1178 338 L 1178 316" fill="none" stroke="#2C3340" stroke-width="2" />

    <!-- Left 3-Ring Counter-Rotating Gyroscope + Radar Sweep -->
    <g transform="translate(176, 172)">
      <circle cx="0" cy="0" r="112" fill="none" stroke="#232936" stroke-width="1" stroke-dasharray="4 6">
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="36s" repeatCount="indefinite" />
      </circle>
      <circle cx="0" cy="0" r="98" fill="none" stroke="#2F3747" stroke-width="1.5" stroke-dasharray="16 10 4 10">
        <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="22s" repeatCount="indefinite" />
      </circle>
      <circle cx="0" cy="0" r="82" fill="none" stroke="#F5A623" stroke-width="1.6" stroke-dasharray="52 34 12 34" opacity="0.85">
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="14s" repeatCount="indefinite" />
      </circle>
      <!-- Rotating Radar Sector -->
      <g opacity="0.65">
        <path d="M 0 0 L 0 -76 A 76 76 0 0 1 66 -38 Z" fill="url(#radarWedge)" />
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="5.5s" repeatCount="indefinite" />
      </g>
      <circle cx="0" cy="0" r="68" fill="#0D0F14" stroke="#262C38" stroke-width="1.5" />
    </g>

    <!-- Official StudyOS Vector Logo -->
    <g class="float-y">
      __LOGO_SVG__
    </g>

    <!-- Top Live Telemetry Pill -->
    <rect x="330" y="46" width="520" height="28" rx="14" fill="#11151C" stroke="#262D3B" stroke-width="1" />
    <circle class="pulse" cx="348" cy="60" r="4.5" fill="#34D399" filter="url(#glowEmerald)" />
    <text x="362" y="64" class="mono" font-size="11" font-weight="700" fill="#34D399" letter-spacing="1.1">LIVE REAL-TIME</text>
    <text x="488" y="64" class="mono" font-size="11" fill="#8A9099" letter-spacing="0.7">|  ANONYMOUS-MUDIT / STUDYOS  ·  v4.2.1</text>

    <!-- Main Wordmark with Animated Light Sweep -->
    <text x="328" y="154" class="sans" font-size="78" font-weight="800" fill="url(#titleSheen)" letter-spacing="-2.5">STUDYOS</text>
    <text x="690" y="154" class="mono" font-size="19" font-weight="700" fill="#F5A623" letter-spacing="1.6">// TACTICAL WORKSPACE</text>

    <!-- Crisp Positioning Copy -->
    <text x="330" y="192" class="sans" font-size="18.5" fill="#B5BDC9" font-weight="500">
      Persistent Chrome Side-Panel &amp; Edge Sidebar Command Center for Students.
    </text>
    <text x="330" y="218" class="sans" font-size="13.5" fill="#727B8A">
      Compile 2-column exam PDFs, auto-generate citations on copy, snapshot lecture doubts, and compete live.
    </text>

    <!-- Core Module Telemetry Pills -->
    <g transform="translate(330, 246)">
      <rect x="0" y="0" width="154" height="30" rx="6" fill="#131720" stroke="#28303F" />
      <rect x="0" y="6" width="3" height="18" rx="1.5" fill="#F5A623" />
      <text x="15" y="19" class="mono" font-size="10.5" font-weight="700" fill="#E2E8F0">2-COL PDF SHEET</text>

      <rect x="166" y="0" width="156" height="30" rx="6" fill="#131720" stroke="#28303F" />
      <rect x="166" y="6" width="3" height="18" rx="1.5" fill="#F43F5E" />
      <text x="181" y="19" class="mono" font-size="10.5" font-weight="700" fill="#E2E8F0">FOCUS BOSS HUD</text>

      <rect x="334" y="0" width="152" height="30" rx="6" fill="#131720" stroke="#28303F" />
      <rect x="334" y="6" width="3" height="18" rx="1.5" fill="#60A5FA" />
      <text x="349" y="19" class="mono" font-size="10.5" font-weight="700" fill="#E2E8F0">ALT+D CAPTURE</text>

      <rect x="498" y="0" width="176" height="30" rx="6" fill="#131720" stroke="#28303F" />
      <rect x="498" y="6" width="3" height="18" rx="1.5" fill="#34D399" />
      <text x="513" y="19" class="mono" font-size="10.5" font-weight="700" fill="#E2E8F0">SUPABASE WSS SYNC</text>
    </g>

    <!-- Right-Side 7-Bar Audio Engine Spectrum -->
    <g transform="translate(1062, 222)">
      <text x="0" y="-12" class="mono" font-size="9.5" font-weight="700" fill="#64748B" letter-spacing="1.2">AUDIO ENGINE</text>
      <rect class="b1" x="0"  y="0" width="9" height="48" rx="2" fill="#F5A623" />
      <rect class="b2" x="14" y="0" width="9" height="48" rx="2" fill="#F5A623" opacity="0.82" />
      <rect class="b3" x="28" y="0" width="9" height="48" rx="2" fill="#34D399" />
      <rect class="b4" x="42" y="0" width="9" height="48" rx="2" fill="#60A5FA" />
      <rect class="b5" x="56" y="0" width="9" height="48" rx="2" fill="#F5A623" opacity="0.9" />
      <rect class="b6" x="70" y="0" width="9" height="48" rx="2" fill="#34D399" opacity="0.8" />
      <rect class="b7" x="84" y="0" width="9" height="48" rx="2" fill="#F43F5E" />
    </g>

    <!-- Bottom Telemetry Strip -->
    <line x1="24" y1="316" x2="1176" y2="316" stroke="#1E242E" stroke-width="1" />
    <text x="36" y="338" class="mono" font-size="10.5" fill="#64748B">RUNTIME: CHROME MANIFEST V3 + OFFSCREEN API</text>
    <text x="458" y="338" class="mono" font-size="10.5" fill="#64748B">SYNC: WEBSOCKETS + 35S AUTO-REFRESH</text>
    <text x="904" y="338" class="mono" font-size="10.5" fill="#F5A623">BRANCH: MAIN · ZERO-LEAK .ENV BUILD</text>
  </g>
  <rect x="2" y="2" width="1196" height="356" rx="16" fill="none" stroke="#252C38" stroke-width="1.5" />
</svg>
"""


LIVE_COMMAND_HUD_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 385" width="100%" role="img" aria-label="StudyOS Live Modules Showcase">
  <defs>
    <linearGradient id="hpGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#F43F5E" />
      <stop offset="60%" stop-color="#F5A623" />
      <stop offset="100%" stop-color="#FFD166" />
    </linearGradient>
    <linearGradient id="rankShimmer" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#F5A623" stop-opacity="0" />
      <stop offset="50%" stop-color="#F5A623" stop-opacity="0.24" />
      <stop offset="100%" stop-color="#F5A623" stop-opacity="0" />
    </linearGradient>
    <linearGradient id="pdfScan" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#34D399" stop-opacity="0" />
      <stop offset="50%" stop-color="#34D399" stop-opacity="0.22" />
      <stop offset="100%" stop-color="#34D399" stop-opacity="0" />
    </linearGradient>
    <clipPath id="r1Clip">
      <rect x="434" y="96" width="332" height="56" rx="8" />
    </clipPath>
    <clipPath id="pdfClip">
      <rect x="828" y="210" width="332" height="134" rx="8" />
    </clipPath>
    <style>
      .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
      .sans { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, sans-serif; }
      .hp-bar { transform-box: fill-box; transform-origin: left; animation: hpDrain 8s ease-in-out infinite; }
      .dmg { animation: dmgTick 2.2s ease-out infinite; }
      .cursor { animation: blink 1s steps(2, start) infinite; }
      .dot-pulse { animation: blinkSmooth 2s ease-in-out infinite; }
      .shimmer { animation: slideX 3.4s linear infinite; }
      .scrub { animation: scrubX 6.5s linear infinite; }
      .rip1 { transform-box: fill-box; transform-origin: center; animation: ripple 2.6s ease-out infinite; }
      .rip2 { transform-box: fill-box; transform-origin: center; animation: ripple 2.6s ease-out 1.3s infinite; }
      .pdf-beam { animation: scanY 4.2s ease-in-out infinite; }
      .wire { stroke-dasharray: 8 10; animation: dash 1.2s linear infinite; }
      .ring-cd { stroke-dasharray: 56.5; animation: countdown 35s linear infinite; }
      @keyframes hpDrain {
        0% { transform: scaleX(1); }
        68% { transform: scaleX(0.16); }
        84% { transform: scaleX(0.05); }
        100% { transform: scaleX(1); }
      }
      @keyframes dmgTick {
        0% { opacity: 0; transform: translateY(8px); }
        25% { opacity: 1; transform: translateY(0px); }
        78% { opacity: 1; transform: translateY(-6px); }
        100% { opacity: 0; transform: translateY(-11px); }
      }
      @keyframes blink { 0% { opacity: 1; } 100% { opacity: 0; } }
      @keyframes blinkSmooth { 0%, 100% { opacity: 1; } 50% { opacity: 0.25; } }
      @keyframes slideX { 0% { transform: translateX(-160px); } 100% { transform: translateX(390px); } }
      @keyframes scrubX { 0% { transform: translateX(0px); } 100% { transform: translateX(298px); } }
      @keyframes ripple {
        0% { transform: scale(0.5); opacity: 0.95; }
        100% { transform: scale(2.8); opacity: 0; }
      }
      @keyframes scanY { 0% { transform: translateY(-30px); } 100% { transform: translateY(150px); } }
      @keyframes dash { to { stroke-dashoffset: -36; } }
      @keyframes countdown { from { stroke-dashoffset: 0; } to { stroke-dashoffset: 56.5; } }
    </style>
  </defs>

  <rect x="0" y="0" width="1200" height="385" rx="14" fill="#08090C" stroke="#222834" stroke-width="1.5" />

  <!-- PANEL 01: FOCUS BOSS ENGINE -->
  <g>
    <rect x="20" y="20" width="372" height="345" rx="12" fill="#101319" stroke="#252C38" />
    <circle class="dot-pulse" cx="42" cy="46" r="5" fill="#F43F5E" />
    <text x="56" y="50" class="mono" font-size="11.5" font-weight="700" fill="#F2F4F7" letter-spacing="0.9">01 // FOCUS BOSS ENGINE</text>
    <rect x="292" y="34" width="80" height="22" rx="5" fill="#0C241E" stroke="#34D399" stroke-opacity="0.5" />
    <text x="332" y="49" text-anchor="middle" class="mono" font-size="9.5" font-weight="700" fill="#34D399">FLAWLESS</text>
    <line x1="36" y1="68" x2="376" y2="68" stroke="#1E242E" />

    <text x="38" y="96" class="sans" font-size="15" font-weight="700" fill="#FFFFFF">OS Unit 4 — Deadlocks</text>
    <text x="38" y="114" class="mono" font-size="10.5" fill="#8A9099">45 MIN ENCOUNTER · 450 MAX HP</text>
    <text class="mono dmg" x="314" y="102" font-size="12" font-weight="700" fill="#F5A623">-5 DMG</text>

    <!-- Segmented HP Bar -->
    <rect x="38" y="128" width="336" height="16" rx="8" fill="#090B0E" stroke="#262D3B" />
    <rect class="hp-bar" x="40" y="130" width="332" height="12" rx="6" fill="url(#hpGrad)" />
    <line x1="106" y1="129" x2="106" y2="143" stroke="#090B0E" stroke-width="1.5" opacity="0.6" />
    <line x1="173" y1="129" x2="173" y2="143" stroke="#090B0E" stroke-width="1.5" opacity="0.6" />
    <line x1="240" y1="129" x2="240" y2="143" stroke="#090B0E" stroke-width="1.5" opacity="0.6" />
    <line x1="307" y1="129" x2="307" y2="143" stroke="#090B0E" stroke-width="1.5" opacity="0.6" />

    <!-- Stat Cards -->
    <rect x="38" y="158" width="160" height="54" rx="8" fill="#0B0D12" stroke="#1F2530" />
    <text x="50" y="177" class="mono" font-size="9.5" fill="#64748B">ACTIVE STREAK</text>
    <text x="50" y="200" class="mono" font-size="17" font-weight="700" fill="#34D399">34m 00s</text>

    <rect x="214" y="158" width="160" height="54" rx="8" fill="#0B0D12" stroke="#1F2530" />
    <text x="226" y="177" class="mono" font-size="9.5" fill="#64748B">CLEAR REWARD</text>
    <text x="226" y="200" class="mono" font-size="17" font-weight="700" fill="#F5A623">+113 XP</text>

    <!-- Live Combat Terminal -->
    <rect x="38" y="226" width="336" height="120" rx="8" fill="#090B0F" stroke="#1F2530" />
    <text x="50" y="249" class="mono" font-size="10.5" fill="#34D399">&gt; Focused — Dealt 5 DMG (34m streak)</text>
    <text x="50" y="271" class="mono" font-size="10.5" fill="#94A3B8">&gt; Shield active: 0 distraction hits</text>
    <text x="50" y="293" class="mono" font-size="10.5" fill="#F43F5E">&gt; Guard: reddit.com · x.com · ig</text>
    <text x="50" y="315" class="mono" font-size="10.5" fill="#F5A623">&gt; Offscreen Audio: Victory Cue Armed</text>
    <text x="50" y="335" class="mono" font-size="10.5" fill="#64748B">&gt; Awaiting next 30s alarm tick<tspan class="cursor" fill="#F5A623"> _</tspan></text>
  </g>

  <!-- PANEL 02: LIVE LEADERBOARD -->
  <g>
    <rect x="414" y="20" width="372" height="345" rx="12" fill="#101319" stroke="#252C38" />
    <circle class="dot-pulse" cx="436" cy="46" r="5" fill="#34D399" />
    <text x="450" y="50" class="mono" font-size="11.5" font-weight="700" fill="#F2F4F7" letter-spacing="0.9">02 // LIVE LEADERBOARD</text>

    <!-- 35s Circular Refresh Ring -->
    <g transform="translate(756, 46)">
      <circle cx="0" cy="0" r="9" fill="none" stroke="#1F2633" stroke-width="2.2" />
      <circle class="ring-cd" cx="0" cy="0" r="9" fill="none" stroke="#34D399" stroke-width="2.2" transform="rotate(-90)" />
    </g>
    <text x="740" y="50" text-anchor="end" class="mono" font-size="9.5" fill="#8A9099">35s SYNC</text>
    <line x1="430" y1="68" x2="770" y2="68" stroke="#1E242E" />

    <!-- Rank #1 -->
    <rect x="434" y="96" width="332" height="56" rx="8" fill="#19150C" stroke="#F5A623" stroke-opacity="0.65" />
    <rect x="434" y="96" width="4" height="56" rx="2" fill="#F5A623" />
    <g clip-path="url(#r1Clip)">
      <rect class="shimmer" x="434" y="96" width="130" height="56" fill="url(#rankShimmer)" />
    </g>
    <text x="452" y="129" class="mono" font-size="13" font-weight="700" fill="#F5A623">#1</text>
    <rect x="482" y="109" width="30" height="30" rx="6" fill="#2B1F0B" stroke="#F5A623" stroke-opacity="0.45" />
    <text x="497" y="128" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="#F5A623">MB</text>
    <text x="522" y="120" class="sans" font-size="13" font-weight="700" fill="#FFFFFF">Mudit Bhardwaj</text>
    <rect x="628" y="109" width="32" height="14" rx="3" fill="#F5A623" />
    <text x="644" y="119" text-anchor="middle" class="mono" font-size="8.5" font-weight="700" fill="#08090C">YOU</text>
    <text x="522" y="139" class="mono" font-size="9.5" fill="#94A3B8">BCA · GRANDMASTER · 26.4h</text>
    <text x="754" y="129" text-anchor="end" class="mono" font-size="13" font-weight="700" fill="#F5A623">3,820 XP</text>

    <!-- Rank #2 -->
    <rect x="434" y="162" width="332" height="48" rx="8" fill="#0D1016" stroke="#222834" />
    <rect x="434" y="162" width="4" height="48" rx="2" fill="#CBD5E1" />
    <text x="452" y="191" class="mono" font-size="12" font-weight="700" fill="#CBD5E1">#2</text>
    <rect x="482" y="173" width="26" height="26" rx="5" fill="#0E1E36" />
    <text x="495" y="190" text-anchor="middle" class="mono" font-size="10" font-weight="700" fill="#60A5FA">YM</text>
    <text x="518" y="184" class="sans" font-size="12" font-weight="600" fill="#E2E8F0">Rohan_CS</text>
    <text x="518" y="199" class="mono" font-size="9" fill="#64748B">ARCHIVIST · 19.0h · 11 bosses</text>
    <text x="754" y="191" text-anchor="end" class="mono" font-size="12" font-weight="700" fill="#E2E8F0">2,640 XP</text>

    <!-- Rank #3 -->
    <rect x="434" y="220" width="332" height="48" rx="8" fill="#0D1016" stroke="#222834" />
    <rect x="434" y="220" width="4" height="48" rx="2" fill="#CD7F32" />
    <text x="452" y="249" class="mono" font-size="12" font-weight="700" fill="#CD7F32">#3</text>
    <rect x="482" y="231" width="26" height="26" rx="5" fill="#1E1636" />
    <text x="495" y="248" text-anchor="middle" class="mono" font-size="10" font-weight="700" fill="#A78BFA">AS</text>
    <text x="518" y="242" class="sans" font-size="12" font-weight="600" fill="#E2E8F0">Ananya_AI</text>
    <text x="518" y="257" class="mono" font-size="9" fill="#64748B">VANGUARD · 14.2h · 8 bosses</text>
    <text x="754" y="249" text-anchor="end" class="mono" font-size="12" font-weight="700" fill="#E2E8F0">1,980 XP</text>

    <!-- Live WebSocket Telemetry Strip -->
    <rect x="434" y="284" width="332" height="62" rx="8" fill="#090B0F" stroke="#1F2530" />
    <path class="wire" d="M 450 306 L 750 306" fill="none" stroke="#34D399" stroke-width="2" />
    <text x="450" y="330" class="mono" font-size="9.5" fill="#34D399">WSS://SUPABASE · POSTGRES_CHANGES</text>
    <text x="750" y="330" text-anchor="end" class="mono" font-size="9.5" fill="#64748B">REAL USERS ONLY</text>
  </g>

  <!-- PANEL 03: DOUBT CAPTURE TO 2-COLUMN PDF -->
  <g>
    <rect x="808" y="20" width="372" height="345" rx="12" fill="#101319" stroke="#252C38" />
    <circle class="dot-pulse" cx="830" cy="46" r="5" fill="#60A5FA" />
    <text x="844" y="50" class="mono" font-size="11.5" font-weight="700" fill="#F2F4F7" letter-spacing="0.9">03 // DOUBT &amp; PDF ENGINE</text>
    <rect x="1102" y="34" width="60" height="22" rx="5" fill="#132136" stroke="#60A5FA" stroke-opacity="0.5" />
    <text x="1132" y="49" text-anchor="middle" class="mono" font-size="10" font-weight="700" fill="#60A5FA">ALT+D</text>
    <line x1="824" y1="68" x2="1164" y2="68" stroke="#1E242E" />

    <!-- Lecture Timeline Scrubber -->
    <rect x="828" y="88" width="332" height="78" rx="8" fill="#0B0D12" stroke="#1F2530" />
    <text x="842" y="109" class="sans" font-size="12" font-weight="600" fill="#E2E8F0">Lecture · Alpha-Beta Pruning</text>
    <text x="1146" y="109" text-anchor="end" class="mono" font-size="10.5" font-weight="700" fill="#F5A623">@ 14:22</text>
    <rect x="842" y="127" width="304" height="6" rx="3" fill="#1E242E" />
    <rect x="842" y="127" width="188" height="6" rx="3" fill="#F5A623" opacity="0.55" />
    <circle class="rip1" cx="1030" cy="130" r="6" fill="none" stroke="#F5A623" stroke-width="1.5" />
    <circle class="rip2" cx="1030" cy="130" r="6" fill="none" stroke="#60A5FA" stroke-width="1.2" />
    <circle cx="1030" cy="130" r="4" fill="#F5A623" />
    <rect class="scrub" x="842" y="123" width="4" height="14" rx="2" fill="#FFFFFF" />
    <text x="842" y="154" class="mono" font-size="9.5" fill="#94A3B8">30s Captions: "...prune remaining nodes..."</text>

    <!-- Downward Animated Conduit -->
    <path class="wire" d="M 994 168 L 994 202" fill="none" stroke="#F5A623" stroke-width="2" />
    <polygon points="989,198 999,198 994,207" fill="#F5A623" />

    <!-- 2-Column PDF Blueprint -->
    <rect x="828" y="210" width="332" height="136" rx="8" fill="#0C0F15" stroke="#2C3442" />
    <g clip-path="url(#pdfClip)">
      <rect class="pdf-beam" x="828" y="210" width="332" height="28" fill="url(#pdfScan)" />
    </g>
    <rect x="842" y="222" width="144" height="10" rx="3" fill="#F5A623" opacity="0.88" />
    <text x="1146" y="231" text-anchor="end" class="mono" font-size="9.5" font-weight="700" fill="#34D399">2-COL PDF COMPILED</text>

    <!-- Col 1 -->
    <rect x="842" y="242" width="146" height="44" rx="5" fill="#131720" stroke="#252D3B" />
    <rect x="850" y="251" width="92" height="5" rx="2" fill="#E2E8F0" opacity="0.75" />
    <rect x="850" y="262" width="124" height="4" rx="2" fill="#64748B" />
    <rect x="850" y="272" width="106" height="4" rx="2" fill="#64748B" />

    <rect x="842" y="294" width="146" height="40" rx="5" fill="#131720" stroke="#252D3B" />
    <rect x="850" y="304" width="114" height="5" rx="2" fill="#60A5FA" opacity="0.85" />
    <rect x="850" y="316" width="88" height="4" rx="2" fill="#64748B" />

    <!-- Col 2 -->
    <rect x="1000" y="242" width="146" height="56" rx="5" fill="#131720" stroke="#252D3B" />
    <rect x="1008" y="251" width="80" height="5" rx="2" fill="#34D399" opacity="0.85" />
    <rect x="1008" y="262" width="128" height="4" rx="2" fill="#64748B" />
    <rect x="1008" y="272" width="116" height="4" rx="2" fill="#64748B" />
    <rect x="1008" y="282" width="94" height="4" rx="2" fill="#64748B" />

    <rect x="1000" y="306" width="146" height="28" rx="5" fill="#171B24" stroke="#F5A623" stroke-opacity="0.4" />
    <text x="1073" y="324" text-anchor="middle" class="mono" font-size="9.5" font-weight="700" fill="#F5A623">APA · IEEE · MLA</text>
  </g>
</svg>
"""


ARCHITECTURE_MATRIX_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 295" width="100%" role="img" aria-label="StudyOS System Architecture and Build Pipeline">
  <defs>
    <filter id="orbGlow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="3" result="b" />
      <feMerge>
        <feMergeNode in="b" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <style>
      .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
      .sans { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, sans-serif; }
      .flow-a { stroke-dasharray: 8 10; animation: move 1.3s linear infinite; }
      .flow-e { stroke-dasharray: 8 10; animation: move 1.1s linear infinite; }
      .pulse-b { animation: bPulse 3.2s ease-in-out infinite; }
      @keyframes move { to { stroke-dashoffset: -36; } }
      @keyframes bPulse { 0%, 100% { stroke-opacity: 0.45; } 50% { stroke-opacity: 1; } }
    </style>
  </defs>

  <rect x="0" y="0" width="1200" height="295" rx="14" fill="#08090C" stroke="#222834" stroke-width="1.5" />
  <text x="26" y="30" class="mono" font-size="11" font-weight="700" fill="#64748B" letter-spacing="1.2">RUNTIME TELEMETRY PIPELINE // MANIFEST V3</text>

  <!-- LANE 1 CONDUITS -->
  <path id="lane1" d="M 210 102 L 1002 102" fill="none" stroke="#1E2531" stroke-width="3" />
  <line class="flow-a" x1="210" y1="102" x2="514" y2="102" stroke="#F5A623" stroke-width="2" />
  <line class="flow-e" x1="698" y1="102" x2="1002" y2="102" stroke="#34D399" stroke-width="2" />

  <!-- Traveling Luminous Data Orbs -->
  <circle r="4.5" fill="#F5A623" filter="url(#orbGlow)">
    <animateMotion dur="3.6s" repeatCount="indefinite" path="M 210 102 L 1002 102" />
  </circle>
  <circle r="4" fill="#34D399" filter="url(#orbGlow)">
    <animateMotion dur="3.6s" begin="1.8s" repeatCount="indefinite" path="M 210 102 L 1002 102" />
  </circle>

  <!-- Node 1 -->
  <rect x="26" y="50" width="184" height="104" rx="10" fill="#11141B" stroke="#2C3442" stroke-width="1.5" />
  <text x="40" y="74" class="mono" font-size="9.5" font-weight="700" fill="#60A5FA">01 // BROWSER TAB</text>
  <text x="40" y="98" class="sans" font-size="14" font-weight="700" fill="#FFFFFF">Web &amp; YouTube</text>
  <text x="40" y="119" class="mono" font-size="10" fill="#8A9099">Context Clip Menus</text>
  <text x="40" y="137" class="mono" font-size="10" fill="#8A9099">Ctrl+C · Alt+D</text>

  <!-- Node 2 -->
  <rect x="270" y="50" width="184" height="104" rx="10" fill="#11141B" stroke="#F5A623" stroke-opacity="0.55" stroke-width="1.5" />
  <text x="284" y="74" class="mono" font-size="9.5" font-weight="700" fill="#F5A623">02 // CONTENT.JS</text>
  <text x="284" y="98" class="sans" font-size="14" font-weight="700" fill="#FFFFFF">Shadow DOM HUD</text>
  <text x="284" y="119" class="mono" font-size="10" fill="#8A9099">30s Caption Buffer</text>
  <text x="284" y="137" class="mono" font-size="10" fill="#8A9099">Reload-Safe Guards</text>

  <!-- Node 3 -->
  <rect class="pulse-b" x="514" y="50" width="184" height="104" rx="10" fill="#16140F" stroke="#F5A623" stroke-width="1.8" />
  <text x="528" y="74" class="mono" font-size="9.5" font-weight="700" fill="#F5A623">03 // BACKGROUND.JS</text>
  <text x="528" y="98" class="sans" font-size="14" font-weight="700" fill="#FFFFFF">MV3 Core Engine</text>
  <text x="528" y="119" class="mono" font-size="10" fill="#8A9099">Boss Alarms · Quests</text>
  <text x="528" y="137" class="mono" font-size="10" fill="#8A9099">Offscreen WebAudio</text>

  <!-- Node 4 -->
  <rect x="758" y="50" width="184" height="104" rx="10" fill="#11141B" stroke="#34D399" stroke-opacity="0.55" stroke-width="1.5" />
  <text x="772" y="74" class="mono" font-size="9.5" font-weight="700" fill="#34D399">04 // SIDE PANEL</text>
  <text x="772" y="98" class="sans" font-size="14" font-weight="700" fill="#FFFFFF">Workspace UI</text>
  <text x="772" y="119" class="mono" font-size="10" fill="#8A9099">Notes · Bib · Profile</text>
  <text x="772" y="137" class="mono" font-size="10" fill="#8A9099">2-Column PDF Print</text>

  <!-- Node 5 -->
  <rect class="pulse-b" x="1002" y="50" width="172" height="104" rx="10" fill="#0D1715" stroke="#34D399" stroke-width="1.8" />
  <text x="1016" y="74" class="mono" font-size="9.5" font-weight="700" fill="#34D399">05 // SUPABASE</text>
  <text x="1016" y="98" class="sans" font-size="14" font-weight="700" fill="#FFFFFF">Realtime Cloud</text>
  <text x="1016" y="119" class="mono" font-size="10" fill="#8A9099">Postgres + WSS</text>
  <text x="1016" y="137" class="mono" font-size="10" fill="#8A9099">RLS Policy Guarded</text>

  <!-- LANE 2: ZERO-LEAK BUILD SECURITY LANE -->
  <line x1="26" y1="180" x2="1174" y2="180" stroke="#1A202A" stroke-width="1" />
  <text x="26" y="203" class="mono" font-size="10.5" font-weight="700" fill="#64748B" letter-spacing="1.2">ZERO-LEAK BUILD PIPELINE // GITHUB SAFETY</text>

  <line class="flow-a" x1="264" y1="244" x2="910" y2="244" stroke="#A78BFA" stroke-width="2" />
  <circle r="3.5" fill="#A78BFA" filter="url(#orbGlow)">
    <animateMotion dur="3.2s" repeatCount="indefinite" path="M 264 244 L 910 244" />
  </circle>

  <rect x="26" y="218" width="238" height="52" rx="8" fill="#18121A" stroke="#F43F5E" stroke-opacity="0.5" />
  <text x="40" y="239" class="mono" font-size="10.5" font-weight="700" fill="#FDA4AF">.env (GIT-IGNORED)</text>
  <text x="40" y="257" class="mono" font-size="9.5" fill="#8A9099">Blocks sb_secret_ keys</text>

  <rect x="330" y="218" width="250" height="52" rx="8" fill="#11141B" stroke="#A78BFA" stroke-opacity="0.6" />
  <text x="344" y="239" class="mono" font-size="10.5" font-weight="700" fill="#C4B5FD">build_studyos.py</text>
  <text x="344" y="257" class="mono" font-size="9.5" fill="#8A9099">Injects local config + icons</text>

  <rect x="646" y="218" width="234" height="52" rx="8" fill="#11141B" stroke="#2E3747" />
  <text x="660" y="239" class="mono" font-size="10.5" font-weight="700" fill="#F5A623">study-os/ + study-os.zip</text>
  <text x="660" y="257" class="mono" font-size="9.5" fill="#8A9099">Ready for Chrome &amp; Edge</text>

  <rect x="910" y="218" width="264" height="52" rx="8" fill="#0D1815" stroke="#34D399" stroke-opacity="0.6" />
  <text x="924" y="239" class="mono" font-size="10.5" font-weight="700" fill="#34D399">Anonymous-mudit/StudyOS</text>
  <text x="924" y="257" class="mono" font-size="9.5" fill="#8A9099">Public Source · Zero Keys</text>
</svg>
"""


PROGRESSION_HUD_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 225" width="100%" role="img" aria-label="StudyOS XP Rank Ladder and Active Contracts">
  <defs>
    <linearGradient id="xpRailGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#F5A623" />
      <stop offset="65%" stop-color="#FFD166" />
      <stop offset="100%" stop-color="#34D399" />
    </linearGradient>
    <style>
      .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
      .sans { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, sans-serif; }
      .rail-fill { transform-box: fill-box; transform-origin: left; animation: growRail 7s ease-in-out infinite; }
      .q1 { transform-box: fill-box; transform-origin: left; animation: qFill1 6s ease-in-out infinite; }
      .q2 { transform-box: fill-box; transform-origin: left; animation: qFill2 6s ease-in-out infinite; }
      .q3 { transform-box: fill-box; transform-origin: left; animation: qFill3 6s ease-in-out infinite; }
      .q4 { transform-box: fill-box; transform-origin: left; animation: qFill4 6s ease-in-out infinite; }
      @keyframes growRail { 0% { transform: scaleX(0.08); } 75% { transform: scaleX(1); } 90% { transform: scaleX(1); } 100% { transform: scaleX(0.08); } }
      @keyframes qFill1 { 0%, 100% { transform: scaleX(0.35); } 50% { transform: scaleX(1); } }
      @keyframes qFill2 { 0%, 100% { transform: scaleX(0.55); } 50% { transform: scaleX(0.92); } }
      @keyframes qFill3 { 0%, 100% { transform: scaleX(0.25); } 50% { transform: scaleX(0.84); } }
      @keyframes qFill4 { 0%, 100% { transform: scaleX(0.42); } 50% { transform: scaleX(1); } }
    </style>
  </defs>

  <rect x="0" y="0" width="1200" height="225" rx="14" fill="#08090C" stroke="#222834" stroke-width="1.5" />
  <text x="26" y="30" class="mono" font-size="11" font-weight="700" fill="#64748B" letter-spacing="1.2">XP RANK PROGRESSION &amp; TIME-GATED CONTRACTS</text>

  <!-- XP Rail -->
  <rect x="44" y="64" width="1112" height="8" rx="4" fill="#171C25" />
  <rect class="rail-fill" x="44" y="64" width="1112" height="8" rx="4" fill="url(#xpRailGrad)" />

  <!-- 6 Rank Nodes -->
  <g>
    <circle cx="44" cy="68" r="8" fill="#0D0F14" stroke="#F5A623" stroke-width="2.5" />
    <text x="44" y="96" text-anchor="start" class="mono" font-size="10.5" font-weight="700" fill="#E2E8F0">INITIATE</text>
    <text x="44" y="111" text-anchor="start" class="mono" font-size="9.5" fill="#64748B">0 XP</text>

    <circle cx="266" cy="68" r="8" fill="#0D0F14" stroke="#F5A623" stroke-width="2.5" />
    <text x="266" y="96" text-anchor="middle" class="mono" font-size="10.5" font-weight="700" fill="#E2E8F0">APPRENTICE</text>
    <text x="266" y="111" text-anchor="middle" class="mono" font-size="9.5" fill="#64748B">300 XP</text>

    <circle cx="488" cy="68" r="8" fill="#0D0F14" stroke="#F5A623" stroke-width="2.5" />
    <text x="488" y="96" text-anchor="middle" class="mono" font-size="10.5" font-weight="700" fill="#E2E8F0">SCHOLAR</text>
    <text x="488" y="111" text-anchor="middle" class="mono" font-size="9.5" fill="#64748B">750 XP</text>

    <circle cx="711" cy="68" r="8" fill="#0D0F14" stroke="#FFD166" stroke-width="2.5" />
    <text x="711" y="96" text-anchor="middle" class="mono" font-size="10.5" font-weight="700" fill="#E2E8F0">VANGUARD</text>
    <text x="711" y="111" text-anchor="middle" class="mono" font-size="9.5" fill="#64748B">1,400 XP</text>

    <circle cx="933" cy="68" r="8" fill="#0D0F14" stroke="#34D399" stroke-width="2.5" />
    <text x="933" y="96" text-anchor="middle" class="mono" font-size="10.5" font-weight="700" fill="#E2E8F0">ARCHIVIST</text>
    <text x="933" y="111" text-anchor="middle" class="mono" font-size="9.5" fill="#64748B">2,300 XP</text>

    <circle cx="1156" cy="68" r="9" fill="#0C241E" stroke="#34D399" stroke-width="2.5" />
    <text x="1156" y="96" text-anchor="end" class="mono" font-size="10.5" font-weight="700" fill="#34D399">GRANDMASTER</text>
    <text x="1156" y="111" text-anchor="end" class="mono" font-size="9.5" fill="#F5A623">3,500+ XP</text>
  </g>

  <!-- 4 Live Contract Cards -->
  <g transform="translate(26, 134)">
    <rect x="0" y="0" width="274" height="68" rx="8" fill="#101319" stroke="#222834" />
    <text x="14" y="22" class="sans" font-size="12" font-weight="700" fill="#FFFFFF">Iron Focus</text>
    <text x="260" y="22" text-anchor="end" class="mono" font-size="10.5" font-weight="700" fill="#F5A623">+180 XP</text>
    <text x="14" y="38" class="mono" font-size="9.5" fill="#8A9099">30m unbroken focus streak</text>
    <rect x="14" y="49" width="246" height="6" rx="3" fill="#181D26" />
    <rect class="q1" x="14" y="49" width="246" height="6" rx="3" fill="#34D399" />

    <rect x="291" y="0" width="274" height="68" rx="8" fill="#101319" stroke="#222834" />
    <text x="305" y="22" class="sans" font-size="12" font-weight="700" fill="#FFFFFF">Flawless Execution</text>
    <text x="551" y="22" text-anchor="end" class="mono" font-size="10.5" font-weight="700" fill="#F5A623">+220 XP</text>
    <text x="305" y="38" class="mono" font-size="9.5" fill="#8A9099">25m+ boss with 0 heals</text>
    <rect x="305" y="49" width="246" height="6" rx="3" fill="#181D26" />
    <rect class="q2" x="305" y="49" width="246" height="6" rx="3" fill="#F5A623" />

    <rect x="582" y="0" width="274" height="68" rx="8" fill="#101319" stroke="#222834" />
    <text x="596" y="22" class="sans" font-size="12" font-weight="700" fill="#FFFFFF">Midnight Oil</text>
    <text x="842" y="22" text-anchor="end" class="mono" font-size="10.5" font-weight="700" fill="#F5A623">+260 XP</text>
    <text x="596" y="38" class="mono" font-size="9.5" fill="#8A9099">45m focus between 11PM-4AM</text>
    <rect x="596" y="49" width="246" height="6" rx="3" fill="#181D26" />
    <rect class="q3" x="596" y="49" width="246" height="6" rx="3" fill="#60A5FA" />

    <rect x="873" y="0" width="275" height="68" rx="8" fill="#101319" stroke="#222834" />
    <text x="887" y="22" class="sans" font-size="12" font-weight="700" fill="#FFFFFF">Boss Hunter</text>
    <text x="1134" y="22" text-anchor="end" class="mono" font-size="10.5" font-weight="700" fill="#F5A623">+450 XP</text>
    <text x="887" y="38" class="mono" font-size="9.5" fill="#8A9099">Defeat 5 bosses (25m+ each)</text>
    <rect x="887" y="49" width="247" height="6" rx="3" fill="#181D26" />
    <rect class="q4" x="887" y="49" width="247" height="6" rx="3" fill="#F43F5E" />
  </g>
</svg>
"""


DIVIDER_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 26" width="100%">
  <defs>
    <linearGradient id="beamL" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#F5A623" stop-opacity="0" />
      <stop offset="50%" stop-color="#F5A623" stop-opacity="1" />
      <stop offset="100%" stop-color="#F5A623" stop-opacity="0" />
    </linearGradient>
    <linearGradient id="beamR" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#34D399" stop-opacity="0" />
      <stop offset="50%" stop-color="#34D399" stop-opacity="0.95" />
      <stop offset="100%" stop-color="#34D399" stop-opacity="0" />
    </linearGradient>
    <style>
      .s1 { animation: slideR 4.2s ease-in-out infinite; }
      .s2 { animation: slideL 4.2s ease-in-out infinite; }
      @keyframes slideR { 0% { transform: translateX(-280px); } 100% { transform: translateX(1260px); } }
      @keyframes slideL { 0% { transform: translateX(1260px); } 100% { transform: translateX(-280px); } }
    </style>
  </defs>
  <line x1="0" y1="13" x2="1200" y2="13" stroke="#1E242E" stroke-width="1.5" />
  <rect class="s1" x="0" y="12" width="260" height="2" fill="url(#beamL)" />
  <rect class="s2" x="0" y="12" width="220" height="2" fill="url(#beamR)" />
  <g transform="translate(600, 13)">
    <polygon points="0,-7 6,-3.5 6,3.5 0,7 -6,3.5 -6,-3.5" fill="#0B0D12" stroke="#F5A623" stroke-width="1.6">
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="10s" repeatCount="indefinite" />
    </polygon>
    <circle cx="0" cy="0" r="2" fill="#34D399" />
  </g>
</svg>
"""


FOOTER_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 126" width="100%" role="img" aria-label="StudyOS Telemetry Footer">
  <defs>
    <linearGradient id="ekgA" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#F5A623" stop-opacity="0.12" />
      <stop offset="50%" stop-color="#F5A623" stop-opacity="1" />
      <stop offset="100%" stop-color="#34D399" stop-opacity="0.25" />
    </linearGradient>
    <linearGradient id="ekgB" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#34D399" stop-opacity="0.1" />
      <stop offset="50%" stop-color="#60A5FA" stop-opacity="0.85" />
      <stop offset="100%" stop-color="#F5A623" stop-opacity="0.1" />
    </linearGradient>
    <style>
      .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
      .trace-a { stroke-dasharray: 1200; stroke-dashoffset: 1200; animation: drawA 4.4s ease-in-out infinite; }
      .trace-b { stroke-dasharray: 1200; stroke-dashoffset: 1200; animation: drawB 4.4s ease-in-out 0.6s infinite; }
      @keyframes drawA {
        0% { stroke-dashoffset: 1200; opacity: 0.25; }
        50% { stroke-dashoffset: 0; opacity: 1; }
        100% { stroke-dashoffset: -1200; opacity: 0.25; }
      }
      @keyframes drawB {
        0% { stroke-dashoffset: 1200; opacity: 0.15; }
        50% { stroke-dashoffset: 0; opacity: 0.7; }
        100% { stroke-dashoffset: -1200; opacity: 0.15; }
      }
    </style>
  </defs>
  <rect x="0" y="0" width="1200" height="126" rx="14" fill="#08090C" stroke="#222834" stroke-width="1.5" />
  <path d="M 30 60 L 420 60 L 442 60 L 456 26 L 474 90 L 490 44 L 504 60 L 696 60 L 712 32 L 728 86 L 744 48 L 758 60 L 1170 60"
        fill="none" stroke="#181E28" stroke-width="2" />
  <path class="trace-b"
        d="M 30 60 L 420 60 L 442 60 L 456 34 L 474 82 L 490 48 L 504 60 L 696 60 L 712 40 L 728 78 L 744 52 L 758 60 L 1170 60"
        fill="none" stroke="url(#ekgB)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
  <path class="trace-a"
        d="M 30 60 L 420 60 L 442 60 L 456 26 L 474 90 L 490 44 L 504 60 L 696 60 L 712 32 L 728 86 L 744 48 L 758 60 L 1170 60"
        fill="none" stroke="url(#ekgA)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" />
  <text x="600" y="106" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="#8A9099" letter-spacing="1.6">
    STUDYOS v4.2.1  //  MAINTAINED BY ANONYMOUS-MUDIT (MUDIT BHARDWAJ)  //  CHROME &amp; EDGE MV3
  </text>
</svg>
"""


README_TEMPLATE = """<p align="center">
  <img src="./assets/hero-banner.svg" alt="StudyOS v__VER__ Tactical Student Workspace" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/__USER__/__REPO__/releases/latest">
    <img src="https://img.shields.io/badge/RELEASE-v__VER__-F5A623?style=for-the-badge&labelColor=0D1015" alt="Release v__VER__" />
  </a>
  <img src="https://img.shields.io/badge/MANIFEST-V3_CHROME_%26_EDGE-34D399?style=for-the-badge&labelColor=0D1015" alt="Manifest V3 Chrome and Edge" />
  <img src="https://img.shields.io/badge/LEADERBOARD-SUPABASE_REALTIME-60A5FA?style=for-the-badge&labelColor=0D1015" alt="Supabase Realtime" />
  <img src="https://img.shields.io/badge/SECURITY-ZERO_SECRET_LEAKS-A78BFA?style=for-the-badge&labelColor=0D1015" alt="Zero Secret Leaks" />
</p>

<p align="center">
  <a href="#01--live-command-center">Live HUD</a> &nbsp;|&nbsp;
  <a href="#02--tactical-modules">Modules</a> &nbsp;|&nbsp;
  <a href="#03--system-architecture">Architecture</a> &nbsp;|&nbsp;
  <a href="#04--xp-progression--contracts">Progression</a> &nbsp;|&nbsp;
  <a href="#05--installation">Install</a> &nbsp;|&nbsp;
  <a href="#06--build-from-source">Developer Setup</a>
</p>

<p align="center">
  <img src="./assets/tactical-divider.svg" width="100%" alt="" />
</p>

## 01 // Live Command Center

**StudyOS** runs persistently inside the Chrome Side Panel and Microsoft Edge Sidebar so students can clip revision material, cite sources, snapshot lecture doubts, and track focus encounters without leaving their study tabs.

<p align="center">
  <img src="./assets/live-command-hud.svg" alt="StudyOS Focus Boss Engine, Live Leaderboard, and Doubt Pipeline" width="100%" />
</p>

<p align="center">
  <img src="./assets/tactical-divider.svg" width="100%" alt="" />
</p>

## 02 // Tactical Modules

| Module | Core Capability | Primary Workflow |
| :--- | :--- | :--- |
| **Exam Cheat-Sheet Compiler** | Right-click text, code blocks, or diagrams on any page to clip them into a clean, print-ready **2-column PDF** layout. | Unit revision sheets and formula decks |
| **Auto-Bibliography Engine** | Enable **Assignment Mode** so every `Ctrl+C` automatically extracts author, year, title, and URL formatted in **APA 7th, IEEE, or MLA 9th**. | Research assignments and lab reports |
| **Lecture Doubt Collector** | Press `Alt+D` (or `Alt+Shift+D`) during YouTube or browser lectures to save the exact timestamp alongside a rolling **30-second caption buffer**. Seek directly back to the video or promote resolved doubts to your Cheat Sheet. | Recorded lectures and technical playlists |
| **Hardcore Focus Bosses** | Spawn 15–60 minute study bosses (`150–600 HP`). Focused ticks deal `5 DMG` every 30 seconds; visiting distraction domains heals the boss `+5 HP` and resets your streak. | Distraction-proof deep work blocks |
| **Time-Gated Contracts** | 8 endurance and mastery quests (`Iron Focus`, `Flawless Execution`, `Midnight Oil`, `Boss Hunter`, etc.) backed by Offscreen WebAudio feedback cues. | Sustained exam-week consistency |
| **Live Real-Time Leaderboard** | Real users only, powered by **Supabase Realtime WebSockets** (`postgres_changes`) with an automatic **35-second refresh loop** and customizable student profiles and avatars. | Live study competition across Chrome and Edge |

<p align="center">
  <img src="./assets/tactical-divider.svg" width="100%" alt="" />
</p>

## 03 // System Architecture

Engineered on **Chrome Manifest V3** with zero heavy frontend frameworks: pure HTML/CSS/JavaScript, Shadow DOM overlays isolated from host page styles, WebAudio tone synthesis through the Offscreen API, and a `.env`-protected Python builder.

<p align="center">
  <img src="./assets/architecture-matrix.svg" alt="StudyOS Manifest V3 Architecture and Zero-Leak Build Pipeline" width="100%" />
</p>

### Repository Layout

```text
StudyOS/
|-- assets/                 # Animated SVG telemetry modules for documentation
|-- study-os/               # Compiled Manifest V3 extension source (realtime_config.js git-ignored)
|-- build_studyos.py        # Zero-dependency Python builder, icon generator, and ZIP packager
|-- .env.example            # Public template for local Supabase configuration
|-- .gitignore              # Blocks .env, study-os/realtime_config.js, and study-os.zip
`-- README.md
