# UP Bhulekh portal discovery — Mathura pilot

**Discovery date:** 2026-12-29  
**Official portal:** https://upbhulekh.gov.in/

## What was observed

The official homepage exposes these relevant services:

- `खतौनी (अधिकार अभिलेख) की नक़ल देखें` — view a copy of the Khatauni / Record of Rights.
- `ऑनलाइन पेमेन्ट द्वारा खतौनी की प्रमाणित प्रति प्राप्त करें` — certified-copy payment workflow.
- Plot/Gata sale-status and dispute-status services.
- Separate Khatauni login, real-time Khatauni login, and e-Khasra links.

The real-time Khatauni screen contains:

1. District selector (`जनपद चुनें`).
2. Tehsil selector (`तहसील चुनें`).
3. Village selector (`ग्राम चुनें`).
4. Current Khatauni / previous Fasli-year selector.
5. Search methods including Khasra/Gata number, Khata number, holder name, land category, and mutation date.
6. Search and `उद्धरण देखें` (view extract) actions.
7. Numeric keypad controls on some search fields.

The page may present a CAPTCHA or other manual verification prompt. A human must complete it. The bot must not solve, evade, or automate around CAPTCHA, OTP, login, or other access controls.

## Mathura district selection

A public guide lists five Mathura tehsils: Mathura, Chhata, Mat, Mahavan, and Govardhan. Treat this as a discovery hint only; the live official dropdown is authoritative. Do not hardcode village lists or assume that every village/period has a downloadable PDF.

## Current automation readiness

**Status: discovery only — not production-ready.**

The connected browser's current tab was observed on the real-time Khatauni route. Its currently rendered district selection showed Amethi, with tehsil and village not selected. Therefore Mathura has not been re-validated in the current live session.

Chat-mode browser access in this session can read page content but cannot click, type, or capture downloads. The portal's actual Mathura dropdown values, record result layout, download/print mechanism, PDF response, and rate/usage constraints remain unverified.

## Required next validation (manual, on official site)

1. Open the official portal and select the public Khatauni copy service.
2. Select Mathura from the district dropdown.
3. Record the exact tehsil names returned by the official portal.
4. Select one tehsil and one village that the operator is authorised to inspect.
5. Confirm the current/previous Fasli options actually offered for that village.
6. Use a valid record identifier supplied by the operator. Do not harvest names or personal data indiscriminately.
7. If CAPTCHA/manual verification appears, pause for a human.
8. Open one record and identify the official print/download action.
9. Save one sample PDF and run the repository PDF verifier.
10. Record whether the output is marked `अप्रमाणित प्रति` (uncertified copy). Do not represent it as a certified government copy.

## Acceptance criteria before enabling automation

- A reproducible Mathura → tehsil → village flow has been tested.
- Selectors are based on observed stable attributes, not guessed text or positional indexes.
- Manual checkpoints are explicit and supported.
- The PDF is captured from the official portal's permitted flow.
- PDF signature, parseability, page count, and SHA-256 are recorded.
- Failed or empty responses are not marked complete.
- Rate limits, terms, and portal permissions are respected.
- No CAPTCHA, OTP, authentication, or access-control bypass is implemented.

## Source notes

- Official portal: https://upbhulekh.gov.in/
- The online view is informational; certified copies may require the official certified-copy workflow or an authorised service centre. Check the live portal for current requirements and fees.
