# Free Coin Counting Finder

A small static website that answers: where can I turn loose coins into cash without paying Coinstar's fee? Banks and credit unions are listed only when one of their own official pages says there is a coin machine or coin counting service.

Unofficial and independent. No ads, no affiliate links, no sponsored links.

## Build

    python3 tools/build.py

Output goes to `site/`. No packages to install (standard library only). `vercel.json` sets the output directory to `site`, with no framework and no build step on Vercel, so commit the built `site/` folder.

## Set the real address

Change the one `BASE` line at the top of `tools/build.py` (placeholder: https://free-coin-counting-finder.vercel.app), then rebuild. It feeds the canonical links, Open Graph tags and `sitemap.xml`.

## Files

- `tools/data/institutions.json` : the facts. One record per institution, with the official source links, a short quote, and branches with addresses.
- `tools/geocode.py` and `tools/geocode_cache.json` : map coordinates from OpenStreetMap Nominatim (1 request per second, identifying User-Agent, cached). Run `python3 tools/geocode.py` after adding branches, then rebuild.
- `tools/build.py`, `tools/sitelib.py` : the page builder.
- `tools/style.css`, `tools/map.js` : styling and map script. `tools/vendor/leaflet/` : Leaflet 1.9.4, hosted on the site (no CDN).
- `tools/verify.py` : checks internal links, external source links and HTML basics.
- `tools/rejected.md` : candidates that were left out, and why.
- `MONEY.md` : possible income routes, all unverified and not started.

## Adding or fixing an entry

1. Find an official page that says there is a coin machine or coin counting service. Do not use blog posts as proof.
2. Add a record to `tools/data/institutions.json` with `access` (`anyone`, `members`, `not_stated`) and `cost` (`free`, `free_members`, `nonmember_fee`, `fee`, `not_stated`). Use "Not stated on the official page" instead of guessing. Put a short quote in `evidence`.
3. Add branches only if the official page gives a street address.
4. Run `python3 tools/geocode.py`, `python3 tools/build.py`, `python3 tools/verify.py`.
5. Update the check date in `tools/build.py` (`CHECKED`, `CHECKED_ISO`) when you re-check facts.

## Writing rules

No em-dashes or en-dashes in the copy (the build fails if one appears). One sans-serif system font. Explain abbreviations on first use.

## Report a mistake

Corrections go through the project's issues page. Link to be filled in once the repository exists.
