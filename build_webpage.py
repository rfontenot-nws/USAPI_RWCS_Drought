from datetime import datetime, timezone
import html
import os
import sys
import urllib.parse

OUTPUT_DIR = "catchment_outputs"
WORKFLOW_RUN_URL = "https://github.com/rfontenot-nws/USAPI_RWCS_Drought/actions/workflows/catchment_cron.yml"

SHARED_SUFFIXES = [
    "_6mo_Weekly_WERI_TR155_AllTanks_Table.png",
    "_WERI_TR155_SPI_Cont30d.png",
    "_WERI_TR155_1900L_SPI_Cont30d.png",
    "_WERI_TR155_3800L_SPI_Cont30d.png",
    "_TR155_All_Tanks_Dx_Cont30d.png",
    "_TR155_All_Tanks_Dx_Cont14d.png",
    "_TR155_All_Tanks_Dx_Cont7d.png",
    "_WERI_Cont_7d_14d_30d.png",
    "_TR155_All_Tanks_Cont_7d_14d_30d.png",
    "_TR155_1000L_Cont_7d_14d_30d.png",
    "_TR155_1900L_Cont_7d_14d_30d.png",
    "_TR155_3800L_Cont_7d_14d_30d.png",
    "_SPI_Cont_7d_14d_30d.png",
]

SHARED_STATIONS = []


def build_site():
    if not os.path.isdir(OUTPUT_DIR):
        sys.exit(f"Error: Output directory '{OUTPUT_DIR}' was not created.")

    stations = {}
    for stn_folder in sorted(os.listdir(OUTPUT_DIR)):
        stn_path = os.path.join(OUTPUT_DIR, stn_folder)
        if not os.path.isdir(stn_path):
            continue
        if SHARED_STATIONS and not any(c.lower() in stn_folder.lower() for c in SHARED_STATIONS):
            continue

        matched_imgs = []
        seen = set()
        for suffix in SHARED_SUFFIXES:
            for fname in sorted(os.listdir(stn_path)):
                if fname.endswith(suffix) and fname not in seen:
                    seen.add(fname)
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
            esc_name = html.escape(fname)
            cards.append(
                f'<div class="card">'
                f'  <div class="card-header">'
                f'    <span>{esc_name}</span>'
                f'    <a href="{url}" target="_blank" rel="noopener">Open full size &nearr;</a>'
                f'  </div>'
                f'  <a href="{url}" target="_blank" rel="noopener">'
                f'    <img src="{url}" alt="{esc_name}" loading="lazy">'
                f'  </a>'
                f'</div>'
            )
        panels_html.append(
            f'<section id="stn-{idx}" class="stn-panel{active_cls}">\n'
            + "\n".join(cards)
            + "\n</section>"
        )

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>USAPI Rainwater Catchment &amp; SPI Summary</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; margin: 0; background: #f8fafc; color: #0f172a; }}
    header {{ background: #1e293b; color: #ffffff; padding: 1.25rem 1.5rem; display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem; flex-wrap: wrap; }}
    .header-left {{ max-width: 820px; }}
    header h1 {{ margin: 0 0 0.35rem 0; font-size: 1.35rem; }}
    .header-contact {{ margin: 0.25rem 0 0.35rem 0; font-size: 0.92rem; color: #e2e8f0; }}
    .header-contact a {{ color: #7dd3fc; text-decoration: none; }}
    .header-contact a:hover {{ text-decoration: underline; }}
    .header-meta {{ margin: 0; font-size: 0.9rem; color: #cbd5e1; }}
    .rerun-btn {{ display: inline-flex; align-items: center; gap: 0.4rem; background: #0284c7; color: #ffffff; font-weight: 600; font-size: 0.9rem; padding: 0.55rem 1rem; border-radius: 6px; text-decoration: none; border: 1px solid #0369a1; white-space: nowrap; }}
    .rerun-btn:hover {{ background: #0369a1; }}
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
    <div class="header-left">
      <h1>USAPI Rainwater Catchment &amp; SPI Summary</h1>
      <p class="header-contact">Questions: Royce Fontenot <a href="mailto:royce.fontenot@noaa.gov">royce.fontenot@noaa.gov</a></p>
      <p class="header-meta">Automatically updated via GitHub Actions &bull; Last run: {updated_utc}</p>
    </div>
    <a class="rerun-btn" href="{WORKFLOW_RUN_URL}" target="_blank" rel="noopener" title="Open GitHub Actions to run the workflow on demand">&#8635; Update Data</a>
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

    with open(".nojekyll", "w", encoding="utf-8") as f:
        f.write("")

    print(f"Built index.html with {len(stations)} station tab(s).")


if __name__ == "__main__":
    build_site()
