#!/usr/bin/env python3
"""Generates a static index.html dashboard for selected catchment & SPI PNGs."""

from datetime import datetime, timezone
import html
import os
import urllib.parse

OUTPUT_DIR = "catchment_outputs"

# 1. Choose which plot types to publish (comment/uncomment as needed):
SHARED_SUFFIXES = [
    "_6mo_Weekly_WERI_TR155_AllTanks_Table.png",
    "_WERI_TR155_SPI_Cont30d.png",
    "_TR155_All_Tanks_Dx_Cont30d.png",
    # "_WERI_Cont_7d_14d_30d.png",
    # "_SPI_Cont_7d_14d_30d.png",
    # "_TR155_1000L_Cont_7d_14d_30d.png",
    # "_WERI_TR155_SPI_Cont14d.png",
    # "_WERI_TR155_SPI_Cont7d.png",
]

# 2. Optional: limit to specific station codes (e.g. ["PTKK", "PTYA"]).
# Leave empty [] to include all generated stations.
SHARED_STATIONS = []


def build_site():
    if not os.path.isdir(OUTPUT_DIR):
        raise FileNotFoundError(f"Directory '{OUTPUT_DIR}' not found.")

    stations = {}
    for stn_folder in sorted(os.listdir(OUTPUT_DIR)):
        stn_path = os.path.join(OUTPUT_DIR, stn_folder)
        if not os.path.isdir(stn_path):
            continue
        if SHARED_STATIONS and not any(code.lower() in stn_folder.lower() for code in SHARED_STATIONS):
            continue

        matched_imgs = []
        for suffix in SHARED_SUFFIXES:
            for fname in sorted(os.listdir(stn_path)):
                if fname.endswith(suffix):
                    rel_url = f"{OUTPUT_DIR}/{urllib.parse.quote(stn_folder)}/{urllib.parse.quote(fname)}"
                    matched_imgs.append((fname, rel_url))
        if matched_imgs:
            stations[stn_folder] = matched_imgs

    updated_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    tabs_html = []
    panels_html = []
    for idx, (stn_folder, imgs) in enumerate(stations.items()):
        active_cls = " active" if idx == 0 else ""
        label = html.escape(stn_folder.replace("_", " "))
        tabs_html.append(
            f'<button class="tab-btn{active_cls}" onclick="showStation(\'stn-{idx}\', this)">{label}</button>'
        )

        cards = []
        for fname, url in imgs:
            cards.append(
                f'<div class="card">'
                f'  <div class="card-header">'
                f'    <span>{html.escape(fname)}</span>'
                f'    <a href="{url}" target="_blank" rel="noopener">Open full size</a>'
                f'  </div>'
                f'  <a href="{url}" target="_blank" rel="noopener"><img src="{url}" alt="{html.escape(fname)}" loading="lazy"></a>'
                f'</div>'
            )
        panels_html.append(
            f'<section id="stn-{idx}" class="stn-panel{active_cls}">\n' + "\n".join(cards) + "\n</section>"
        )

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>USAPI Rainwater Catchment &amp; Drought Dashboard</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; margin: 0; background: #f8fafc; color: #0f172a; }}
    header {{ background: #1e293b; color: #ffffff; padding: 1.25rem 1.5rem; }}
    header h1 {{ margin: 0 0 0.25rem 0; font-size: 1.35rem; }}
    header p {{ margin: 0; font-size: 0.9rem; color: #cbd5e1; }}
    .tabs {{ display: flex; flex-wrap: wrap; gap: 0.5rem; padding: 1rem 1.5rem; background: #e2e8f0; border-bottom: 1px solid #cbd5e1; }}
    .tab-btn {{ border: 1px solid #94a3b8; background: #ffffff; color: #1e293b; padding: 0.45rem 0.9rem; border-radius: 6px; cursor: pointer; font-weight: 600; }}
    .tab-btn.active {{ background: #0284c7; color: #ffffff; border-color: #0284c7; }}
    main {{ max-width: 1150px; margin: 1.5rem auto; padding: 0 1rem; }}
    .stn-panel {{ display: none; }}
    .stn-panel.active {{ display: block; }}
    .card {{ background: #ffffff; border: 1px solid #cbd5e1; border-radius: 8px; margin-bottom: 1.5rem; padding: 1rem; box-shadow: 0 1px 2px rgba(0,0,0,0.04); }}
    .card-header {{ display: flex; justify-content: space-between; font-size: 0.85rem; color: #475569; margin-bottom: 0.75rem; font-weight: 600; }}
    .card-header a {{ color: #0284c7; text-decoration: none; }}
    .card img {{ width: 100%; height: auto; display: block; border-radius: 4px; }}
  </style>
</head>
<body>
  <header>
    <h1>USAPI Rainwater Catchment &amp; SPI Summary</h1>
    <p>Automatically updated via GitHub Actions &bull; Last run: {updated_utc}</p>
  </header>
  <nav class="tabs">
    {"".join(tabs_html) if tabs_html else "<span>No matching graphics found.</span>"}
  </nav>
  <main>
    {"".join(panels_html)}
  </main>
  <script>
    function showStation(id, btn) {{
      document.querySelectorAll('.stn-panel').forEach(el => el.classList.remove('active'));
      document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
      document.getElementById(id).classList.add('active');
      btn.classList.add('active');
    }}
  </script>
</body>
</html>
"""
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(page)

    # Disable Jekyll so GitHub Pages serves folders/files with underscores cleanly
    with open(".nojekyll", "w", encoding="utf-8") as f:
        f.write("")

    print(f"Built index.html with {len(stations)} station tab(s).")


if __name__ == "__main__":
    build_site()