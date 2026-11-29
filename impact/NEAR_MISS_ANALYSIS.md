# What the "~30% reduction in near-miss incidents" figure represents

## Where the figure appears

The figure appears only in application and profile text written by the project author:

* award and grant application answers: "post-implementation observation noted a ~30% reduction
  in near-miss incidents in surveyed zones";
* CV and résumé lines: "surveyed near-misses fell ~30%";
* award essays: "near-misses in the zones we surveyed fell by roughly a third".

It does **not** appear in the research paper, the evidence dossier, the Google Drive evidence
report, the invention working paper, or the project handoff. The Mayor's letter drafts mention
that the author "went back to ask the drivers how they were managing" but give no number.

## What would be needed to support it

| Element | What a reader needs | Found? |
|---|---|---|
| Definition | What counted as a "near miss" (driver-reported close call? observed hard braking? police log?) | No |
| Instrument | The questions asked, or the observation protocol | No |
| Sample | Number of drivers or observation hours, how they were chosen | No |
| Baseline | Near-miss count or rate *before* reflectors were fitted, same people/places | No |
| Follow-up | Count or rate *after* fitting, and the time window | No |
| Comparison | Vehicles or corridors that did **not** receive reflectors over the same period | No |
| Raw records | Notes, forms, spreadsheets | No |

## What the figure can honestly be called

On the available evidence the most it can be is an **informal, self-reported, before-and-after
impression from follow-up conversations with drivers who received reflectors**. Even if the
records are found, a design of that kind:

* has **no control group**, so it cannot separate the effect of reflectors from seasonal change
  (for example, fog season ending, festival traffic), police presence during the drive, or
  drivers changing their own behaviour after the conversation;
* is exposed to **recall bias** (people remember recent events better) and **social-desirability
  bias** (drivers who were given a free reflector by a student working with the police are
  likely to report that it helped);
* suffers **regression to the mean** if the corridors were chosen *because* they had many
  incidents;
* gives **no exposure denominator**: fewer near misses could reflect fewer night trips.

It is therefore an observational pilot signal at best. **It is not evidence that the reflectors
caused a 30% reduction, and it must not be described as a measured or controlled result.**

## How this repository reports it

* In this repository the figure is reported as **"unverified; no underlying records located"**.
* The revised paper does not include it as a finding. It is mentioned once, in the impact
  section, as a claim made in earlier materials that could not be substantiated.
* If the author locates the original notes, they should be added to `impact/records/` (with
  personal details removed) and this page updated with the actual definition, sample size,
  period and comparison.

## A study design that could measure the effect

A proportionate design for a future pilot, sized for a student-led project with police support:

1. **Pre-register** the outcome, the corridors and the analysis before fitting anything.
2. **Units:** at least 6 comparable corridor segments; randomly assign half to receive
   reflectors in the first phase (stepped-wedge: the rest receive them in phase two, so no
   corridor is denied them permanently).
3. **Outcome A (objective):** at fixed night-time camera points, measure the *detection
   distance* or *time-to-collision at first braking* of following vehicles approaching
   treated vs untreated rickshaws. The Redline detector can count and classify rears in this
   footage; a human checks a random 10% of its outputs.
4. **Outcome B (self-report):** a short structured questionnaire to drivers (same questions
   before and 4 to 8 weeks after), with a fixed definition of "near miss", administered by
   someone other than the person who fitted the reflector.
5. **Exposure:** record night trips or hours driven in each period.
6. **Analysis:** difference-in-differences between treated and not-yet-treated corridors, with
   confidence intervals; report the number of drivers, trips and events, not only percentages.
7. **Ethics:** informed consent from drivers, no faces or plates stored from roadside video,
   data held by the traffic department or an academic partner.
