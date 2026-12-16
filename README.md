# PPE Stockpiling Cost-Benefit Calculator

An interactive calculator comparing three options for an employer:

- no stockpile;
- a stockpile of disposable N95s;
- a stockpile of reusable elastomeric half-mask respirators (EHMRs) with P100 filters.

For each option it estimates the expected yearly cost of holding a stockpile and the losses that remain.

It was built for the Blueprint Biosecurity private-sector stockpiling project at the National Center for Disaster Preparedness, Columbia University. It is a Phase 1 working model for testing how the investment case is framed. It is not a forecast for any one company.

**Live app:** https://ncdp-research.github.io/PPE-Stockpiling-Cost-Benefit-Calculator/

**Full documentation:** https://ncdp-research.github.io/PPE-Stockpiling-Cost-Benefit-Calculator/readme.html

## Using it

Use the live app above, or open `index.html` in a browser. It is one self-contained page with no build step and no server. Its only outside request is for the Libre Franklin web font.

The live app is served by GitHub Pages from the root of the `main` branch, so a push to `main` updates it within a few minutes.

Inside the app:

- **Inputs.** Change any of the 62 inputs with its slider or number box. The ten inputs that move results most are grouped at the top. The **i** button shows each input's source and tested range.
- **Presets.** Six scenarios: the base case, an office-based firm, an outdoor workforce in the West, a firm with routine respirator use, high-exposure roles and a long event.
- **Results.** Net benefit per worker for the employer and for society, the benefit-cost ratio and the break-even pandemic probability.
- **Three options.** Each option's total expected cost: what the stockpile costs plus the losses that remain. Losses are broken down by source: illness, comp claims, fear-driven absence, operations, emergency buying and smoke days.
- **Charts.** Costs and benefits by component, break-even markers, and a tornado chart of the 12 inputs that move the result most. The tornado chart can show EHMR net benefit, the EHMR advantage over N95s, or N95 net benefit.
- **Policy levers.** Set any combination of tax credits, reimbursement, grants, a low-interest loan, a buyback guarantee, liability protection, a mandate penalty, program cost support and critical infrastructure planning. The lever families follow Pathway Policy Group (October 2025). For each lever the app shows what it is worth to the firm and how large it would have to be, on its own, to close the gap.
- **Saving and sharing.** Inputs you change are marked, can be undone and are remembered in your browser. **Copy summary** copies the results and every changed input as text.

## What the model does

Every result is an expected value per year for a risk-neutral employer:

- Pandemic costs and benefits are weighted by the annual probability of a severe respiratory pandemic. Wildfire smoke days recur every year.
- Purchases are spread over shelf life with a capital recovery factor, so stock that expires sooner costs more per year.
- Each stockpile is compared with having no stockpile. In that baseline the employer can buy only a share of what it needs once a pandemic starts, and pays a surge price for it.
- **Three options view.** Each option's expected annual cost is what the stockpile costs plus the expected losses that remain. No stockpile's total minus a stockpile's total equals that stockpile's net benefit, so the two views always agree.
- **Benefits:**
  - lost workdays and workers' compensation claims avoided;
  - higher willingness to work, modeled as an odds ratio on stated willingness;
  - continuity of operations, meaning output kept when peak absenteeism would exceed what the operation can absorb;
  - emergency purchasing avoided;
  - output protected on smoke days.
- **Costs:**
  - replacement at expiry, storage and inventory management;
  - an annual fit-testing and training program;
  - onboarding, restocking and EHMR cleaning time during a pandemic;
  - wildfire-season use.
- **Societal view.** Adds medical costs, deaths valued at the value per statistical life, and onward infections. It drops workers' compensation, which is a transfer.

At the default inputs (1,000 workers, 2% annual pandemic probability, annual fit testing and training), having no stockpile is the cheapest option for the employer, and EHMRs come closer to it than N95s:

| Per worker per year | No stockpile | N95 | EHMR |
| --- | --- | --- | --- |
| Stockpile costs | $0.00 | $104.78 | $91.51 |
| Losses that remain | $244.00 | $163.43 | $164.19 |
| Total expected cost | $244.00 | $268.21 | $255.70 |

| Per worker per year | N95 | EHMR |
| --- | --- | --- |
| Net benefit against no stockpile, employer | −$24.21 | −$11.70 |
| Net benefit, society | −$1.28 | $9.44 |
| Benefit-cost ratio | 0.77 | 0.87 |
| Break-even annual pandemic probability | 2.68% | 2.35% |

About 85% of the benefit comes from willingness to work and continuity of operations. Both rest on assumptions that no study measures for non-healthcare employers, so they are the first inputs to calibrate.

## Limitations

- Evidence on protection, fit and cost comes almost entirely from healthcare settings.
- The time needed to issue respirators, fit test and train workers is not modeled, so a readiness program adds cost but earns no credit for faster protection.
- The model uses expected values only: one event type at a fixed probability, no risk aversion, and no link between smoke seasons and pandemics.
- Willingness to work responds to protection through a single odds ratio.
- The smoke benefit assumes no respirators without a stockpile. That overstates the gain in states that already require them: California, Oregon and Washington.

## Repository layout

| Path | What it is |
| --- | --- |
| `index.html` | The app. Generated: edit `src/app_template.html` or `src/spec.py`, then rebuild. |
| `readme.html` | The model's full documentation (workbook map, how to use it, every formula, assumption and source), linked from the app. Exported from the project's README doc. |
| `src/spec.py` | Single source of truth: every input (base, low, high, unit, source) and every formula. |
| `src/model.py` | Python evaluator of `spec.py`, the reference implementation. |
| `src/levers.py` | Python reference for the policy levers. |
| `src/gen_web.py` | Writes `src/model.js` from `spec.py`. |
| `src/model.js` | The model in JavaScript (generated). |
| `src/app_template.html` | The page: layout, controls and charts. |
| `src/build_app.py` | Regenerates `model.js` and inlines it into `index.html`. |
| `tests/check_model.py` | Compares the JavaScript model with the Python reference. |

## Changing the model

```bash
python3 src/build_app.py      # rebuild index.html after editing src/spec.py or src/app_template.html
python3 tests/check_model.py  # needs Node.js
```

The check runs three sets of cases, about 24,000 values in all, and must report 0 mismatches:

- the base case;
- every input at its Low and High value;
- several policy-lever settings.

The same formulas, from the same `spec.py`, produced the project's model spreadsheet and its Excel copy, so all three give the same results.

## Main sources

- BLS Employer Costs for Employee Compensation (June 2026).
- NIOSH (2025) on respirator shelf life.
- OSHA's 2008 stockpiling guidance.
- Pompeii et al., JAMA 2020 and Workplace Health & Safety 2024.
- Andrejko et al., MMWR 2022.
- Marani et al., PNAS 2021.
- HHS Pandemic Influenza Plan.
- Gershon et al. (2010).
- Aoyagi et al. (2015).
- Borgschulte, Molitor and Zou (2024).
- HHS value per statistical life (2025).
- NASEM (2019) on reusable elastomeric respirators.
- Pathway Policy Group (October 2025).

Each input's source and reasoning is in `src/spec.py` and behind its **i** button in the app.
