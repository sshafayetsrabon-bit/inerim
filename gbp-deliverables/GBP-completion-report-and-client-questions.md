# INERIM Interior — Google Business Profile Optimization: Completion Report

Prepared 8 Dec 2026 (task deadline was 4 Dec 2026). Profile: "Inerim", verified, Dhaka. Nothing on the live GBP was edited: every field that needs a client decision is listed in Part C. Website changes are built locally on the `dev` branch and NOT yet deployed.

## A. Day 01 — Profile findings

| Area | Status | Finding |
|---|---|---|
| Business name | Needs client | Profile shows "Inerim"; website brand is "INERIM Interior". |
| Categories | Needs client | Primary "Architectural Designer", additional "Interior Decorator". An earlier edit adding Painter and Decorator, Kitchen Renovator and Home improvement shop shows as **Not approved** by Google and still appears under Services. |
| Address | Verified | H-71 (2nd floor), Amtoli, Mohakhali, Dhaka 1212. Same address is now on the website. |
| Map pin | Partly checked | Pin sits in Amtoli/Mohakhali and a storefront photo ("See outside") exists. Exact building match needs a person on site. |
| Phone | Mismatch fixed on site | GBP: 01632-420060 (primary), 01776-170582. Live site CMS matches GBP. The deployed pages and llms.txt still showed an old number (01603-000411); fixed in code. |
| Website link | Done | Already carries the UTM link and lands correctly (HTTP 200). |
| Hours | Needs client | GBP Sat–Thu 10:00–20:00, Friday closed. Website says 10am–7pm. |
| Service area | Needs client | Dhaka, Cumilla, Barishal, Noakhali, Chattogram, Jalshiri Abason, Sylhet Division, Jatra Bari. |
| Services section | Needs client | Only 4 entries, under Architectural Designer: Complete Flat Interior Design, Modular Kitchen Design, Custom Wardrobe and Cabinet, Bedroom Design. Brief examples also include Living Room, Kitchen, False Ceiling and Lighting, Commercial. |
| Attributes | Needs client | Only "Identifies as women-owned" is set. Accessibility, amenities, children and parking are empty. |
| Description | Needs client | Bengali only, opened 20 March 2023. |
| Reviews | Done | 4 reviews, 5.0 stars. 0 unreplied (latest reply posted by the owner 2 days ago). |
| Review link | Done | https://g.page/r/CYM_T3rmmXhPEAE/review (verified: redirects to the INERIM Maps listing). |
| QR code | Done | `gbp-deliverables/inerim-google-review-qr.png` (encodes the review link). |

## B. Day 02 — Website findings and changes

| Check | Result |
|---|---|
| NAP consistency | Fixed in code: stale phone removed from page copy, llms.txt and seed data; footer and contact page show the CMS numbers with correct `tel:` links. Hours still differ (see C). |
| Contact page | Now has a Google Maps embed and a "Get directions" link to the verified listing. |
| Mobile friendly | Site was already responsive (mobile revamp in recent commits). Not re-tested on a device. |
| LocalBusiness structured data | Added full PostalAddress (street, Dhaka, 1212, BD), all phones in international format, `hasMap`. Opening hours and geo coordinates left out on purpose until confirmed. |
| UTM link | `https://inerimbd.com/?utm_source=google&utm_medium=organic&utm_campaign=google_business_profile` — set on GBP, returns 200. |
| Canonical | Present on pages. |
| Sitemap / robots | https://inerimbd.com/sitemap.xml returns 200 with 35 page URLs; robots.txt points to it. |
| Search Console | **Not accessible:** the logged-in Google account has no Search Console property. The site carries a verification tag, so another account owns it. Sitemap submission and indexing status could not be checked. |
| Contact paths | Phone, WhatsApp, email and contact page all work. No appointment link exists on the profile. |

## C. Questions for the client (needed to finish)

1. Which phone number(s) should be public? Is 01632-420060 the main line and is 01776-170582 also valid? Is 01603-000411 an old number to retire?
2. Closing time: 8 pm (GBP) or 7 pm (website)? Is Friday closed? Any special hours?
3. Business name: should the GBP name be "INERIM Interior" (does the signboard say that)? Name changes can trigger Google re-verification.
4. Primary category: change from Architectural Designer to Interior Designer? Does INERIM provide architectural design? Keep Interior Decorator? Delete the three unapproved categories (Painter and Decorator, Kitchen Renovator, Home improvement shop)?
5. Does INERIM have a showroom/office that customers can visit, and is H-71 (2nd floor), Amtoli, Mohakhali the correct address with that pin?
6. Service area: which of Dhaka, Cumilla, Barishal, Noakhali, Chattogram, Sylhet, "Jalshiri Abason" and "Jatra Bari" are really served? (The last two are Dhaka neighbourhoods, not cities.)
7. Which of these services are really offered, so they can go on the profile: Residential interior, Complete flat, Living room, Bedroom, Kitchen, Custom wardrobe and cabinet, False ceiling and lighting, Commercial, HPL/acrylic sheet supply, board pasting, custom furniture?
8. Does INERIM also sell materials wholesale/retail (HPL, PVC boards, hardware, as Facebook says)? If so, add Home improvement or Building materials as a category?
9. Attributes: wheelchair access, parking, appointment required, online consultation, women-owned (already set — confirm it is accurate).
10. Description: approve an English version alongside the Bengali one? Any claims to avoid?
11. Is there an appointment/consultation link to add (the site's /contact page can be used)?
12. Search Console: who owns the property? Please add our Google account as an owner, or give us the verification access, so the sitemap can be submitted.
13. Is the review-reply tone approved? The latest reply is in Banglish; share a preferred language/tone and we will draft replies for future reviews.

## D. Not done / pending

- All GBP edits listed in C (waiting for client answers).
- Search Console sitemap submission and indexing check (no access).
- Website changes are not deployed: needs commit, merge to `main` and deploy (`dist/` already rebuilt locally).
- Before/after screenshots: before-state captured in session only; take final screenshots after client-approved edits.
