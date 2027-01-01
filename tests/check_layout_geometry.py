"""Exercise the actual Liquid/CSS in Chromium with representative panel bounds.
The TRMNL outer framework is simulated: actual dashboard/device rendering still needs verification.
"""
from playwright.sync_api import sync_playwright
from test_meal_planner_layout import markup, DAYS, MEALS

DIMENSIONS = ((800,480),(1872,1404))
LAYOUTS = {"full": (1,1), "half_horizontal": (1,0.5), "half_vertical": (0.5,1), "quadrant": (0.5,0.5)}
FIELDS = {f"{d}_{m}": "Creamy tomato pasta and fresh vegetables" for d in DAYS for m in MEALS}
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width,height in DIMENSIONS:
        page = browser.new_page(viewport={"width":width,"height":height})
        for layout,(w_ratio,h_ratio) in LAYOUTS.items():
            for show_all in (True,False):
                fields = {**FIELDS, "show_breakfast":str(show_all).lower(), "show_lunch":str(show_all).lower()}
                panel_w, panel_h = int(width*w_ratio)-16, int(height*h_ratio)-40
                html = f'<style>body{{font-family:Arial;margin:0}}.panel{{width:{panel_w}px;height:{panel_h}px}}.title_bar{{display:none}}</style><div class="panel">{markup(layout,fields)}</div>'
                page.set_content(html)
                stats = page.evaluate("""() => {
                    const grid=document.querySelector('.meal-card-grid').getBoundingClientRect();
                    const panel=document.querySelector('.panel').getBoundingClientRect();
                    const cards=[...document.querySelectorAll('.meal-card')];
                    return {height:grid.height,panel:panel.height,
                      cards:cards.map(card=>{
                        const r=card.getBoundingClientRect();
                        const lines=[...card.querySelectorAll('.meal-line')];
                        return {height:r.height,bottom:r.bottom,top:r.top,gridBottom:grid.bottom,
                          minLine:Math.min(...lines.map(line=>line.getBoundingClientRect().height)),
                          dayHeight:card.querySelector('.meal-day').getBoundingClientRect().height};
                      })};
                }""")
                assert stats["height"] >= stats["panel"] * .95,(width,height,layout,stats)
                assert len(stats["cards"]) == 7
                for c in stats["cards"]:
                    assert c["height"] > 0 and c["dayHeight"] > 0 and c["bottom"] <= c["gridBottom"] + .5, (width,height,layout,c)
                    assert c["minLine"] >= 6, (width,height,layout,show_all,c)
        page.close()
    browser.close()
print("16 OG/X panel geometry cases passed (all meal types and dinner only).")
