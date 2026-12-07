# MVF Google Ads — agent digest

**Use this when the user asks how ads are doing, whether campaigns are live, spend, keywords, or leads.** Operational detail also lives in `ads/README.md` and `ads/campaigns.yaml`.

## Who owns what

| Role | Who |
| --- | --- |
| Client (site subject, receives consultation forms) | Marc Fertout |
| Operator (site, ads, **pays the bill**) | Jonah (you) |
| Google Ads account billing | Jonah’s Google account (not Marc’s) |

Lead forms go to **marc.fertout@mvfdatasystems.com** via FormSubmit. Google Ads billing/alerts/notifications go to whoever administers the Ads account (Jonah). Conversion fires only after FormSubmit confirms delivery (`js/main.js`).

## Account (setup completed 2026-11-18)

- **Customer ID:** `774-692-0731` — account name “MVF Data Systems” (USD, America/Los_Angeles).
- **Local config:** `ads/account.local.yaml` (gitignored).
- **Campaign IDs:** Business `24497370893`, Healthcare `24497370698` (`ads/state.json`).
- **Conversion tag on site:** `AW-18583552195`, label `xuiDCMDFkrsdEMOBqp1F` (consultation form submit).
- **API auth:** Application Default Credentials via `mvf-ads@serious-music-515223-b9.iam.gserviceaccount.com` (GCP project `serious-music-515223-b9`). Jonah’s Google account uses Advanced Protection, so gcloud impersonation is required. OAuth client: `~/.config/mvf/client_secret.json`.

## Campaigns (as of last `status` check)

| Campaign | YAML key | Monthly budget | Daily (avg) | Landing page | Max CPC (start) |
| --- | --- | --- | --- | --- | --- |
| MVF \| Business Consulting \| Los Angeles | `business` | $900 | $29.61/day | `/business-consulting/` | $10–16 by ad group |
| MVF \| Healthcare IT \| Los Angeles | `healthcare` | $600 | $19.74/day | `/healthcare-consulting/` | $10–15 by ad group |

**Targeting:** Google Search only (no Display / Search Partners), English, **Presence** in Los Angeles + Orange County counties, Manual CPC, exact + phrase keywords, shared negatives in `campaigns.yaml`.

**Ad groups:** Business — Business Systems & Operations, Reporting & BI, Data & ERP Integration. Healthcare — Clinical Workflow, Health Informatics, HL7 FHIR & Interoperability.

## Monitoring for Jonah

- **Per lead (who):** FormSubmit CC to `jvb2007@gmail.com` via `leadNotifyEmail` in `js/site-config.js` (Marc remains primary recipient).
- **Daily ads (clicks/cost/terms):** `ads/.venv/bin/python ads/mvf_ads.py email-report` with `ads/email.local.yaml` + `MVF_ADS_SMTP_PASSWORD`; optional launchd in `ads/launchd/`.

## How to answer “how are the ads doing?”

1. Run (from repo root):
   ```bash
   ads/.venv/bin/python ads/mvf_ads.py status
   ads/.venv/bin/python ads/mvf_ads.py report --days 7
   ```
2. Summarize: enabled/paused, ad approval state, impressions/clicks/cost/conversions, top **search terms** (from `ads/reports/*_search_terms.csv`), wasted queries to negate.
3. If `doctor` fails, say auth is broken and point to `ads/README.md` § Connecting — do not print tokens.

**Snapshot 2026-11-19:** Both campaigns **ENABLED**; all ad groups **APPROVED**. Through **2026-11-18:** **0 impressions, 0 clicks, $0 spend** on both (typical first day or two after enable; `report` lags and may exclude “today”).

**Snapshot 2026-11-20:** Both ENABLED, all ads APPROVED, billing APPROVED, landing pages 200. Through 2026-11-19: Healthcare 2 impressions (1 term: "healthcare technology consulting"), 0 clicks; Business 0 impressions. $0 spend total.

**Change 2026-11-20 (approved by Jonah: "you can increase our spend per click… and our spend per day, up to you"):** Diagnostics showed most volume keywords BELOW_FIRST_PAGE_BID (e.g. business systems consultant ~$15, healthcare it consulting ~$14 vs $5–6 bids); many long-tail/LA-suffixed keywords RARELY_SERVED. Raised ad-group max CPC: Biz Systems & Ops $16, Reporting & BI $10, Data & ERP $12, HC IT & Clinical Workflow $15, Health Informatics $12, HL7 FHIR $10. Deliberately left out of reach: hl7 consultant (~$77), business intelligence consultant (~$37), power bi consultant (~$27). Budgets $600→$900 (business), $400→$600 (healthcare): ~$1,500/month total. New command: `mvf_ads.py set-bids [campaign] --i-approve-spend` pushes YAML bids. Review ~2026-11-27: search terms, CPCs paid, any leads; consider adding broader keywords for rarely-served ones.

**Snapshot 2026-11-22:** Both ENABLED, all ads APPROVED. 11-15→11-21: Business 14 impr / 1 click / $11.61 (kw "business systems integration"); Healthcare 33 impr / 0 clicks. 0 conversions. Search terms mostly off-intent (job seekers: "healthcare data analyst"; technical lookups: "hl7 pd1 segment", "fhir api documentation", "epic boost") — negatives proposed.

**Change 2026-11-22 (approved by Jonah):** Added Healthcare campaign broad negatives: analyst, documentation, segment, api, epic, ehr, specialist (blocks job seekers, technical-doc lookups, US-EHR searches). No bid/budget change. Next review ~2026-11-27 as planned; broader matching only with approval.

**Snapshot 2026-11-27:** Both ENABLED, all ads APPROVED. 11-20→11-26: Business 270 impr / 9 clicks / $114.00; Healthcare 267 impr / 10 clicks / $123.66. Total 19 clicks, $237.66, avg CPC ~$12.50, **0 conversions**. Spend driven by 5 keywords: business systems integration (phrase, $82, matches generic "erp system"/SAP/EDI lookups), healthcare it consulting ($74), healthcare interoperability services ($40), business process consultant ($32), healthcare data integration services ($10). Core "...consultant" keywords still ~0 impressions. Visible clicked terms mostly off-intent (sidebench competitor, mllp, hapi fhir, fhir developer, vertical vs horizontal integration); only "healthcare ai consulting" looks like a buyer. Proposed: more negatives; tighten business systems integration to exact.

**Change 2026-11-27 (approved by Jonah):** Business broad negatives sap, s4hana, edi, odoo, syspro, epicor, mulesoft, accenture, mckinsey, bcg + phrase "vertical vs horizontal". Healthcare broad negatives sidebench, hapi, mllp, developer, meaning, vs, standard, standards. "business systems integration" switched phrase -> exact (phrase criterion removed via API; `apply` only adds). No bid/budget change. Next review ~2026-12-04: does business volume collapse without the phrase keyword?

**Snapshot 2026-11-29:** Both ENABLED, all ads APPROVED. 11-22→11-28: Business 282 impr / 10 clicks / $128.03; Healthcare 294 impr / 12 clicks / $143.56 (total 22 clicks, $271.59, 0 conversions; all-time since 11-18: 23 clicks, $283.20). Post-11-27 (11-27→11-28): 4 clicks / $45.54 on Fri 11-27 and 0 clicks on Sat 11-28 (Thanksgiving weekend). Business clicks shifted to buyer keywords (`business operations consultant`, `business data analytics consultant`); Healthcare's 2 new clicks went to `snomed ct` ($19.90).

**Change 2026-11-29 (approved by Jonah):** Added Healthcare broad negatives snomed, hipaa, pointclickcare, meditech, eclinicalworks + exact negative `[fhir]` (added `exact` negative support in `mvf_ads.py`). No bid/budget change; hold until ~2026-12-04 review after a full non-holiday workweek. *(Note: these 6 negatives were left uncommitted/unapplied until 2026-12-07.)*

**Snapshot 2026-12-07:** Both campaigns ENABLED, all ads APPROVED. 11-30→12-06: Healthcare 197 impr / 12 clicks / $121.71; Business 212 impr / 7 clicks / $104.41 (total 19 clicks, $226.12, 0 conversions; all-time 11-18→12-07: Healthcare 570 impr / 27 clicks / $293.14, Business 514 impr / 18 clicks / $244.05, total 45 clicks / $537.19 / 0 conversions). Serving stopped at `2026-12-04 00:00` due to Google advertiser verification hold (API still showed ENABLED/SERVING); Jonah completed verification at `2026-12-07 15:14 PT` and account is verified. Business search terms improved after Nov 27 fix (`operational improvement consultants`, `manufacturing operations consulting`); Healthcare spend was still 88% HL7/FHIR/SNOMED lookups (`fhir` $29.64, `snomed ct` $19.42, `hl7 message types` $19.13, `hl7 and fhir` $9.91, `oru hl7` $9.74) driven by unapplied Nov 29 negatives and two phrase keywords. **Form audit:** `leadNotifyEmail` (`jvb2007@gmail.com`) was unpushed to `origin/main` since Nov 20; `formsubmit.co` returned **HTTP 521** (Cloudflare origin down) on 2026-12-07.

**Change 2026-12-07 (approved by Jonah):** Applied all 6 pending Nov 29 Healthcare negatives + 18 new Healthcare broad negatives (`message`, `oru`, `adt`, `structure`, `specification`, `protocol`, `cloverleaf`, `mirth`, `healthlake`, `cms`, `qhin`, `datavant`, `mimic`, `labcorp`, `healtheintent`, `fhircast`, `iqvia`, `mcra`) + 5 Healthcare exact negatives (`[hl7]`, `[hl7 and fhir]`, `[hl7 fhir]`, `[fhir hl7]`, `[health level 7]`) + Business broad (`acumatica`, `eos`, `deloitte`, `pwc`, `ey`, `hotel`) and phrase (`"operations research"`, `"sage intacct"`, `"gas station"`) negatives. Switched `"healthcare interoperability services"` and `"healthcare data integration services"` from phrase → exact (old phrase criteria removed via API). Site: added pre-filled `mailto:marc.fertout@mvfdatasystems.com` error fallback in `js/main.js` for FormSubmit outages, exposed `window.gtag`, verified conversion tag (`AW-18583552195/xuiDCMDFkrsdEMOBqp1F`) via Playwright E2E, and pushed/deployed to `origin/main` (including `leadNotifyEmail` CC). **Next review 2026-12-14:** check 1 clean week of post-verification traffic, compare Business vs Healthcare buyer search terms & leads (consider pausing Healthcare or reallocating budget to Business if Healthcare still lacks buyer intent), and re-check `formsubmit.co` availability / migrate form backend if still unreliable.

## What searchers match (plan, not yet observed traffic)

Full keyword lists and RSA headlines/descriptions are in `ads/campaigns.yaml`. Summary:

**Business (live when enabled):** e.g. business systems consultant, business process improvement consultant, business intelligence consultant, power bi consultant, data integration consultant, erp integration consultant (+ LA variants where defined). Negatives block jobs/training/CPA/tax/payroll/software-buyer intent.

**Example SERP (business systems consultant LA):** sponsored link to `mvfdatasystems.com/business/systems` with rotating headlines like *Business Systems Consultant*, *Fix Disconnected Systems*, *Book a Free Consultation*; descriptions about diagnostics, ERP/inventory reconciliation, senior consultant; callouts (Free First Consultation, LA & Orange County); sitelinks to diagnostic, reporting, integration, about.

**Healthcare:** healthcare IT consultant, health informatics consultant, HL7/FHIR/interoperability phrases — lands on `/healthcare-consulting/`. Same creative pattern; healthcare forms must keep no-PHI notice on site.

After real traffic: trust **search terms report** over this plan.

## Spend / control rules

- **Do not** enable campaigns, raise budgets, or change bids without **explicit approval in the current conversation** (workspace rule).
- Emergency stop: `ads/.venv/bin/python ads/mvf_ads.py pause all`
- Enable (when approved): `enable business --i-approve-spend` / `enable healthcare --i-approve-spend`

## Claude CLI session history (digest source)

- **2026-11-18:** Site overhaul + ads tooling; campaigns created; conversion tag deployed; gcloud/Ads API connected.
- **2026-11-18 evening:** User approved turning on **business**; wanted Marc to get **customer** emails only (forms → Marc; Ads admin → Jonah).
- **2026-11-19 ~08:17:** Status check — business enabled; healthcare paused in that message; zero metrics through 11-18.
- **Later 2026-11-19:** `status` shows **both** campaigns enabled (healthcare may have been enabled in UI or another session).

## Still open (not ads metrics)

- **URGENT: FormSubmit outage / replacement:** `formsubmit.co` returned HTTP 521 on 2026-12-07 (pre-filled `mailto:` fallback is live, but migrate `formEndpoint` to Formspree, Web3Forms, or a small Cloud Run/Worker endpoint for reliable form submissions + Ads conversion tracking).
- Marc confirms test form email arrived (and whether any untracked direct inquiries arrived since Nov 18).
- Which phone to publish: (213) 255-5304 vs (818) 693-7944 (currently no phone on site/ads).
- Marc sign-off on sensitive facts removed from old site (case study figures, “30+ years”, named clients, etc.).

## Update this file

When spend or enablement changes materially, append a dated one-line note under **Snapshot** after running `status` + `report`.