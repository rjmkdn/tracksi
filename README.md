# Backcountry ski tracks map

## One-time setup
1. Create a free account at github.com, then **New repository** (name it e.g. `ski-tracks`, set it **Public**, tick "Add a README").
2. Upload everything from this folder, keeping the structure. Easiest: unzip, then on the repo page choose **Add file → Upload files** and drag the *contents* of the folder in (including the hidden `.github` folder). If `.github` won't drag over, use **Add file → Create new file**, type `.github/workflows/deploy.yml` as the name, and paste that file's text in.
3. Go to **Settings → Pages**, and under *Source* choose **GitHub Actions**.
4. Open the **Actions** tab and wait for "Build and deploy" to go green (about 1 minute). Your site is at `https://YOUR-USERNAME.github.io/ski-tracks/`.

## Adding a trip
- Upload `Wapta-Traverse.gpx` (any name you like) into the `tracks` folder: **Add file → Upload files**, commit.
- Optional photos: put them in a folder with the **same name as the GPX**, e.g. `tracks/Wapta-Traverse/photo1.jpg`.
- After about a minute the Action rebuilds the site and the trip appears.

Tips: resize photos to ~1600 px wide first (phone originals are huge and slow the page). The repo must be public for free Pages hosting, so your tracks are public too.
