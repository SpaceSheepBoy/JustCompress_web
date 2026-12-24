"""Build English product and help pages from verified US App Store listings."""
from html import escape as esc
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://justcompress.online"
STUDIO = "Space Sheep Studio"
BADGE = "/assets/brand/app-store-badges/en.svg"

# These are original US App Store screenshots. The number in each filename is
# its position on the store. A page may show a different screen first.
PRODUCTS = {
    "dpi": {
        "id": "6822865782", "name": "DPI: Photo Print Prep", "version": "1.0.1",
        "category": "MultimediaApplication", "os": "iOS 17.0", "policy": "/apps/dpi/",
        "store": "https://apps.apple.com/us/app/dpi-photo-print-prep/id6822865782",
        "dimensions": (1290, 2796),
        "question": "How many pixels do I need for a 4 × 6 print at 300 DPI?",
        "answer": "For a borderless 4 × 6 print, keep 1200 × 1800 pixels after cropping. Multiply each side in inches by 300. Changing the DPI tag alone leaves the pixel count unchanged.",
        "description": "Check the crop and pixel count for a 4 × 6 print at 300 DPI. Prepare a proof, export a copy and verify the saved file on your iPhone.",
        "access": "Single-photo DPI changes are free. The first three successful advanced exports are free.",
        "task": "Check the crop before you print",
        "steps": [
            ("Set the paper size", "Open a photo and choose Fit to print size. Select 300 DPI, switch to inches and enter 4 × 6. Choose Crop to fill for a borderless print."),
            ("Check what will be cut off", "Review the crop before you confirm it. If the photo loses an important edge, add borders or choose a different paper size. A larger pixel count from resampling cannot recover fine detail."),
            ("Verify the saved copy", "Export the file and open its verification report. For this borderless example, look for 1200 × 1800 pixels and 300 DPI on both axes. The two pixel dimensions swap for a landscape photo."),
        ],
        "shots": [
            (1, "Print requirements with 300 DPI selected and controls for paper size and borders"),
            (2, "Test print preview with the detail area selected", "Make a test print", "Print the 4 × 6 PDF at 100% scale. Measure the 100 mm ruler to check whether the printer scaled the page."),
            (3, "Export verification screen showing a size warning for a JPEG", "Read the export report", "A warning identifies a file whose actual size or DPI differs from your request. Check that file before you send the set."),
        ],
        "faq": [
            ("Can I change 72 DPI to 300 without resizing?", "Yes. Choose Change DPI only. Keep the original format, color and location settings to preserve the image data. If the photo has too few pixels, changing the tag will not make the print sharper."),
            ("Which files can I use?", "DPI processes JPEG, PNG and HEIC on your device. Resizing, format or color conversion and location removal save a new image. A re-saved file loses the original HDR gain map."),
            ("What counts as an advanced export?", "Fitting a print size, exporting a batch, converting color or JPEG format and removing location data use advanced features. After three successful advanced exports, Pro is available by monthly or yearly subscription or a lifetime purchase. Single-photo DPI changes stay free."),
        ],
    },
    "hop-town": {
        "id": "6820699302", "name": "Hop Town: Beer & Tile Match", "version": "0.1.3",
        "category": "GameApplication", "os": "iOS 17.0", "policy": "/beer-fridge/",
        "store": "https://apps.apple.com/us/app/hop-town-beer-tile-match/id6820699302",
        "dimensions": (1290, 2796),
        "question": "How do I collect my first beer in Hop Town?",
        "answer": "Match three identical food tiles to earn coins. Spend the coins on a virtual beer in a town shop, then place it in your fridge. You can earn enough coins through play.",
        "description": "Learn how to match food tiles, earn coins and put your first virtual beer in the fridge. Check what resets between runs and how Hop Town saves progress.",
        "access": "Free to play. Coin packs and rewarded ads are optional. All beers in the game are virtual.",
        "task": "From the first match to the fridge",
        "steps": [
            ("Match the food tiles", "Choose three matching tiles to clear a set. Finish stages to earn coins. Each run has 18 stages and starts at stage one."),
            ("Pick a collectible", "Open a town shop and check the coin price below each beer. Choose one within your balance. If the item you want is unavailable, you can wait for the shop to restock."),
            ("Arrange your fridge", "Open the fridge and place your new collectible in an empty slot. Different cabinets hold 3, 6 or 9 items. The rest stay in your collection."),
        ],
        "shots": [
            (3, "Stage one with a grid of identical food tiles to match for coins"),
            (1, "A town shop displaying bottles and their in-game coin prices", "Check the coin price", "The shop shows your balance and the cost of each item. There are 313 virtual beers across five towns."),
            (2, "A red fridge with three collectibles and a shelf of extra beers below", "Save a fridge snapshot", "Open Snapshot to choose a format. Save the image to Photos or choose a destination with Share."),
        ],
        "faq": [
            ("Why am I back at stage one?", "The stage number belongs to the current run. When a new run starts, you begin at stage one. Your collection and coin balance are saved on this device."),
            ("How do I open another town?", "Collect map pieces or reach a collection milestone. Map pieces can appear from stage three. Opening a town does not include the beers in its shops."),
            ("What happens if I change phones?", "Hop Town keeps progress locally without a game account. Keep the original device and app until you have checked your progress on the new phone. Previously delivered coin packs cannot be restored a second time."),
        ],
    },
    "rowlilt": {
        "id": "6848288571", "name": "Knitting Calculator: RowLilt", "version": "1.1.1",
        "category": "LifestyleApplication", "os": "iOS 18.0", "policy": "/apps/rowlilt/",
        "store": "https://apps.apple.com/us/app/knitting-calculator-rowlilt/id6848288571",
        "dimensions": (1320, 2868),
        "question": "How do I increase 8 stitches evenly across 72?",
        "answer": "Enter 72 as the starting count and 80 as the target. For the example shown, choose In the round and M1L. The first instruction is K5, M1L. Knit five stitches, then make one left.",
        "description": "Work a row from 72 to 80 stitches with RowLilt. Check the first increase, follow the stitch count and see how a sleeve plan handles paired decreases.",
        "access": "Single rows and sleeve previews are free. Pro unlocks additional project and tracking features through a monthly subscription or a lifetime purchase.",
        "task": "Read the row one step at a time",
        "steps": [
            ("Set the two stitch counts", "Choose One row and open Change counts. Enter 72 in Start and 80 in Target. Choose the technique your pattern calls for. For flat knitting, use Each edge to leave border stitches unchanged."),
            ("Check the first increase", "With In the round and M1L selected, tap Use these counts. M1L makes a new stitch from the strand between stitches. It uses none of the original 72 stitches."),
            ("Follow the row", "Tap Start knitting. Work the instruction on screen, then tap Next. If you advance too far, tap Undo. Check that you have 80 stitches when the row ends."),
        ],
        "shots": [
            (1, "RowLilt showing 72 starting stitches, 80 target stitches and eight M1L increases in the round"),
            (2, "Step three with K9, M1L and stitch totals changing from 74 to 75", "Check the running count", "Before and After show the total on your needles. Stitches left counts only the original stitches you still need to work."),
            (3, "Sleeve example with a pair of decreases on round three of 64", "Check a sleeve plan", "Going from 80 to 48 stitches takes 16 pairs of decreases. On rounds marked Work even, follow the pattern without changing the count."),
        ],
        "faq": [
            ("Will my first increase always come after five stitches?", "No. That placement belongs to the example shown. Your counts, technique and edge settings determine the instructions for your row."),
            ("Which features require a purchase?", "Pro unlocks tracking for your own sleeves, multiple saved projects and printable PDF instructions. Choose a monthly subscription that renews until canceled or a lifetime purchase. Single rows and sleeve previews remain free."),
            ("Where is my progress saved?", "RowLilt saves the plan and your place on this device. No account is required. Keep your pattern handy for the rows between shaping points."),
        ],
    },
    # US App Store listings checked on 2026-12-21.
    "pacetwin": {
        "id": "6848159506",
        "name": "Compare Two Videos: PaceTwin",
        "version": "1.1.1",
        "category": "SportsApplication",
        "os": "iOS 18.0",
        "policy": "/apps/pacetwin/",
        "store": "https://apps.apple.com/us/app/compare-two-videos-pacetwin/id6848159506",
        "dimensions": (1320, 2868),
        "question": "How do I compare two swings without changing their speed?",
        "answer": "In PaceTwin, trim each clip to the first frame of the same movement, choose Same start and leave both speeds at 1×. Step forward until one swing reaches the ball. Check where the other swing is at that instant.",
        "description": "Compare two practice videos on iPhone. Line up the first movement, step through each frame and see which swing reaches contact first.",
        "access": "Use Same start at 1× for free exports up to 5 seconds without a watermark. Pro unlocks longer exports through a monthly subscription or a lifetime purchase.",
        "task": "Compare the time to contact",
        "steps": [
            ("Choose a common starting point", "Open the two clips from Photos or Files. For a tennis serve, find the frame where the ball leaves the serving hand in each clip. Start both selections there."),
            ("Keep the original timing", "Choose Same start. Set each clip and the comparison to 1×. For a free export, keep both selections within five seconds."),
            ("Check the contact frame", "Step through the comparison to the first racket contact. If the second racket is still moving toward the ball, that serve took longer from toss to contact."),
        ],
        "shots": [
            (1, "Two tennis serves side by side with clips of 2.40 and 3.00 seconds"),
            (2, "Frame 39 of 60 in a tennis serve", "Review one frame at a time", "Look for the first frame where the racket meets the ball. If contact falls between frames, use the same rule for both clips."),
            (3, "An angle marked on a golf swing in Draw and narrate", "Explain one swing", "Record a comment while you pause and draw on a single clip. Your voice replaces its sound in a new MP4. Record up to five seconds of commentary for free."),
        ],
        "faq": [
            ("Why do both swings finish together even when one is faster?", "Matching the finish slows the shorter clip so both end together. Use that view to compare body position. Switch back to Same start at 1× to compare elapsed time."),
            ("Can I export a short comparison without a watermark?", "Yes. Keep the comparison at five seconds or less with Same start and both clips at 1×. You can preview other speeds for free. Longer exports, matched timing and speed changes in exported comparisons require PaceTwin Pro. Choose a monthly subscription that renews until canceled or a lifetime purchase."),
            ("How do I save the comparison?", "Choose Export MP4, then Save or share MP4. Save the file before closing the export screen. Open the saved file and check that both swings start at the point you chose."),
        ],
    },
    "battenmap": {
        "id": "6848198115",
        "name": "Board & Batten: BattenMap",
        "version": "1.1.1",
        "category": "UtilitiesApplication",
        "os": "iOS 18.0",
        "policy": "/apps/battenmap/",
        "store": "https://apps.apple.com/us/app/board-batten-battenmap/id6848198115",
        "dimensions": (1320, 2868),
        "question": "How do I calculate even board and batten spacing?",
        "answer": "For a batten flush at each end, subtract the combined batten widths from the wall width. Divide by one less than the number of battens. On a 144-inch wall with seven 3-inch battens, the clear gap is (144 − 7 × 3) ÷ 6 = 20.5 inches. Centers are 23.5 inches apart.",
        "description": "Calculate clear gaps for a board and batten wall on iPhone. Check the marks against your outlets and compare layouts before buying lumber.",
        "access": "Plan and save layouts for free. Pro unlocks cut plans and PDF sharing through a monthly subscription or a lifetime purchase.",
        "task": "Check a 144-inch wall with an outlet",
        "steps": [
            ("Start with seven battens", "Set the wall width to 144 inches, batten width to 3 inches and count to 7. Choose Flush ends. The six clear gaps should each measure 20.5 inches."),
            ("Mark the outlet", "Add a zone that starts 48 inches from the left edge and measures 4 inches wide. The third batten starts at 47 inches and ends at 50 inches. It overlaps that zone by 2 inches."),
            ("Try eight battens", "Compare the eight-batten layout. The gap drops to 120 ÷ 7, or about 17.14 inches. The third batten now ends near 43.29 inches and the fourth starts near 60.43 inches, leaving the outlet clear."),
        ],
        "shots": [
            (1, "A 144-inch wall with seven 3-inch battens and 20.5-inch clear gaps"),
            (2, "The outlet conflicts with seven battens and clears with eight", "Compare the two layouts", "The red strip marks the conflict. Each marked area spans the full height of the layout. Measure again on the wall before cutting."),
            (3, "Two 46-inch pieces laid out on a 96-inch board", "Allow for the saw cut", "The Pro cut plan shown uses two 46-inch pieces and two cuts of 0.125 inches. That leaves 3.75 inches from a 96-inch board."),
        ],
        "faq": [
            ("What if a batten lands on an outlet?", "Enter the outlet position and width in BattenMap. The marked area spans the full height of the layout. If a batten overlaps it, try a different count and check the new marks on the wall before cutting."),
            ("Can I save the layout before buying lumber?", "Yes. View the marks and save plans on your device for free. BattenMap Pro adds cut plans for each board, an allowance for the width of the saw cut and PDF sharing. Choose a monthly subscription that renews until canceled or a lifetime purchase."),
            ("Should I use nominal or actual batten width?", "Measure the face of the material you plan to use. The example assumes each batten measures exactly 3 inches across. If yours measure differently, enter the measured width and check the new marks."),
        ],
    },
    "cutoutpress": {
        "id": "6848205629",
        "name": "Life Size Cutout: CutoutPress",
        "version": "1.0.2",
        "category": "MultimediaApplication",
        "os": "iOS 18.0",
        "policy": "/apps/cutoutpress/",
        "store": "https://apps.apple.com/us/app/life-size-cutout-cutoutpress/id6848205629",
        "dimensions": (1320, 2868),
        "question": "How do I print a life-size cutout without shrinking it?",
        "answer": "Set the finished height or width in CutoutPress. Match the paper size to the paper in the printer. Print the test page single-sided at 100% and measure the 50 mm line before printing the full grid.",
        "description": "Turn a photo into a life-size cutout on iPhone. Check the printed scale with a ruler before you use a stack of Letter, A4 or A3 paper.",
        "access": "The scale check, test page and single-sheet projects are free. Pro unlocks full multi-sheet output through a monthly subscription or a lifetime purchase.",
        "task": "Check the layout before printing",
        "steps": [
            ("Frame the subject", "Open a photo and set the finished height or width. The picture keeps its proportions. For a full-height cutout, check that the frame includes the top and bottom of the subject."),
            ("Check the paper grid", "Choose US Letter, A4 or A3. Look at the seams across the subject. Tap a face to move seams away from it, then check the result after any change to the overlap."),
            ("Measure the test page", "Use the same paper and printer settings you plan to use for the full grid. Print single-sided. Measure the scale line with a ruler and correct any scaling before printing the remaining sheets."),
        ],
        "shots": [
            (1, "A dog cutout split across six US Letter sheets"),
            (2, "A protected point on the nose of a dog with the nearest seam 67 mm away", "Check the nearest seam", "The example puts the nearest seam 67 mm from the selected point. Protecting a detail can change the number of sheets. Check the paper count again."),
            (3, "Sheet A2 selected in the Reprint view", "Replace one damaged sheet", "Open the saved project and match the sheet label on the map. Use the same height, paper size, margins and overlap so the replacement fits its neighbors."),
        ],
        "faq": [
            ("What if the 50 mm line measures only 47.5 mm?", "The printer produced 95% of the intended size. At that scale a 100 cm cutout would measure 95 cm. Check for a fit-to-page setting, select actual size and repeat the test until the line measures 50 mm."),
            ("Do I need Pro to check the scale?", "No. The scale check and a test page are free. Pro unlocks multi-sheet printing, full PDF export with an optional assembly map and individual reprints. Choose a monthly subscription that renews until canceled or a lifetime purchase."),
            ("How large can the grid be?", "CutoutPress supports up to 144 grid cells. Check the sheet count after setting the finished dimensions, paper size and overlap. Image detail still depends on the source photo and printer."),
        ],
    },
    "veilroll": {
        "id": "6849344333",
        "name": "Photo Vault: Veilroll",
        "version": "1.1",
        "category": "MultimediaApplication",
        "os": "iOS 17.0",
        "policy": "/apps/veilroll/",
        "store": "https://apps.apple.com/us/app/photo-vault-veilroll/id6849344333",
        "terms": "/apps/veilroll/terms/",
        "dimensions": (1320, 2868),
        "question": "Why is my photo still in Photos after I put it in Veilroll?",
        "answer": "Veilroll imports a copy. The original stays in Photos unless you confirm its removal after Veilroll checks the copy. Deleted originals may remain in Recently Deleted. Copies you export back to Photos are visible there too.",
        "description": "Keep photos and videos in an encrypted vault on iPhone. Check what stays in Photos after import and how to verify a Live Photo copy.",
        "access": "No account required. Optional Pro features are available through a monthly subscription or lifetime purchase.",
        "task": "Check an import with a sample photo",
        "steps": [
            ("Choose an easy test", "Import a non-sensitive Live Photo with a clear movement and sound. Keep the original in Photos while you check the vault copy."),
            ("Reopen the vault", "Leave Veilroll to lock the vault. Open it again and unlock it with your separate vault password. Find the imported item."),
            ("Compare both copies", "Check the still image, motion and recorded sound against the original. If anything is missing, keep the original. Keep a separate copy of anything you cannot afford to lose."),
        ],
        "shots": [
            (1, "Encrypted items in Veilroll with the Import photos and videos button"),
            (2, "Veilroll Pro option to require both Face ID and a vault password", "Check the unlock setting", "The Pro setting shown requires both Face ID and the vault password. Make sure you know the password before you change how you unlock the vault."),
            (3, "Documents and Personal listed as separate vaults", "Check which vault is open", "With Pro, separate vaults can have different passwords. Check the selected vault when looking for an imported item."),
        ],
        "faq": [
            ("How large can an imported file be?", "Veilroll accepts photos up to 50 MB each and videos up to 100 MB each. Live Photos keep the still image, motion and any recorded sound together."),
            ("Can I take a photo without saving a copy in Photos?", "Yes. Take a still photo inside Veilroll to save it directly to the encrypted vault. Keep your separate vault password safe. There is no password reset. If you lose your iPhone or delete the app, you may permanently lose access."),
            ("What does Veilroll Pro add?", "Pro adds separate vaults and the option to require both your password and Face ID. Choose a lifetime purchase or a monthly subscription that renews until canceled."),
        ],
    },
}


def page(slug, product):
    route = f"/apps/{slug}/"
    url = SITE + route
    p = product
    app_id = p["id"]
    name = esc(p["name"])
    title = name + " | Space Sheep Studio"
    description = esc(p["description"])
    width, height = p["dimensions"]
    terms = p.get("terms", "https://www.apple.com/legal/internet-services/itunes/dev/stdeula/")
    def image(n):
        return f"/assets/apps/{app_id}-{n}.jpg"
    hero, *screens = p["shots"]
    def screenshot(shot):
        n, alt = shot[:2]
        loading = 'fetchpriority="high"' if shot is hero else 'loading="lazy"'
        return f'<a class="screen" href="{image(n)}"><img src="{image(n)}" alt="{esc(alt)}" width="{width}" height="{height}" {loading}></a>'
    schema = {
        "@context": "https://schema.org", "@type": "SoftwareApplication", "@id": url + "#app",
        "name": p["name"], "description": p["description"], "url": url,
        "operatingSystem": p["os"] + " or later", "applicationCategory": p["category"],
        "softwareVersion": p["version"], "identifier": app_id, "downloadUrl": p["store"],
        "image": SITE + image(0), "screenshot": [SITE + image(shot[0]) for shot in p["shots"]],
        "publisher": {"@type": "Organization", "name": STUDIO},
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD",
                   "url": p["store"], "description": p["access"]},
    }
    ld = json.dumps(schema, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    steps = "".join(f'<li><h3>{esc(title)}</h3><p>{esc(text)}</p></li>' for title, text in p["steps"])
    figures = "".join(f'<figure>{screenshot(s)}<figcaption><h3>{esc(s[2])}</h3><p>{esc(s[3])}</p></figcaption></figure>' for s in screens)
    help_items = "".join(f'<div><h3>{esc(q)}</h3><p>{esc(a)}</p></div>' for q, a in p["faq"])
    links = ""
    if slug == "dpi":
        links = ('<section data-structured-article-backlink-4x6-photo-pixels-300-dpi><h2>Related practical guides</h2><ul>'
                 '<li><a href="/guides/4x6-photo-pixels-300-dpi/">4 × 6 Photo at 300 DPI: Start with 1200 × 1800 Pixels</a></li></ul></section>')
    analytics = '' if slug in {'rowlilt', 'pacetwin', 'battenmap', 'cutoutpress', 'veilroll'} else '<script defer src="/assets/posthog-init.js?v=20261022-3"></script>'
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{description}">
<link rel="canonical" href="{url}"><link rel="icon" href="{image(0)}">
<meta property="og:type" content="website"><meta property="og:url" content="{url}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{description}">
<meta property="og:image" content="{SITE + image(hero[0])}">
<meta name="twitter:card" content="summary"><meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}"><meta name="twitter:image" content="{SITE + image(hero[0])}">
<link rel="stylesheet" href="/assets/product-help.css">
<script type="application/ld+json">{ld}</script>{analytics}
</head><body class="{slug}">
<nav aria-label="Main"><a class="brand" href="/">Just Compress</a><a href="/apps/">All apps</a><a href="{p['policy']}support/">Support</a></nav>
<main>
<header>
<div class="copy">
<div class="identity"><img width="58" height="58" alt="" src="{image(0)}"><div><h1>{name}</h1>
<p>Version {esc(p['version'])} · {esc(p['os'])} or later</p></div></div>
<h2>{esc(p['question'])}</h2><p class="answer">{esc(p['answer'])}</p>
<a class="store" href="{esc(p['store'])}"><img width="150" height="50" alt="Download on the App Store" src="{BADGE}"></a>
<p class="access">{esc(p['access'])}</p>
</div>{screenshot(hero)}
</header>
<section class="method"><h2>{esc(p['task'])}</h2><ol>{steps}</ol></section>
<section class="examples" aria-label="App examples">{figures}</section>
<section class="help"><h2>Common questions</h2>{help_items}</section>
{links}</main>
<footer><span>© 2026 Space Sheep Studio</span><a href="{p['policy']}support/">Support</a><a href="{p['policy']}privacy/">Privacy</a><a href="{esc(terms)}">Terms</a></footer>
</body></html>
"""


def build():
    for slug, product in PRODUCTS.items():
        dest = ROOT / "apps" / slug / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page(slug, product), encoding="utf-8")


if __name__ == "__main__":
    build()

if __name__ == '__main__':
    from google_focus import finalize
    finalize()
