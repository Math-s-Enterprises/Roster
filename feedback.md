# Working with Aneesh on Roster - feedback for future sessions

Compiled at the end of a long build. Everything here is a correction he made,
a preference he stated, or a mistake I made and should not repeat.

Read this alongside `CLAUDE.md`. That file is about the *product*; this one is
about *how to work*.

---

## 1. How he wants to work

**Plan before coding. Always.** Stated early and repeated: *"Never jump
directly into coding"*, *"Before we start coding, we will go step by step."*
Explain the approach, get agreement, then build. He will say "yes please" when
ready - that is the signal, not silence.

**Ask when the decision is genuinely his.** He engages properly with
multiple-choice questions and often improves the options rather than picking
one. Examples: on skipped staff he rejected both of my options and wrote a
better third ("keep the shifts and the pattern but that employee should not be
added to the employee list"). On unknown roles he chose the conservative
option. Do not guess when the answer changes what gets built.

**Be concise.** His stated preference: *"as concise and direct as possible…
a good test is whether you can remove words and still get the same point
across."* Long explanations are not appreciated; the finding is.

**He has full permission to rewrite whole files.** The prototype came from
Emergent and is disposable. Do not tiptoe around existing code.

**He wants the reasoning, not just the result.** Every time I explained *why*
something broke - the mechanism, not the symptom - the conversation moved
faster. When I gave a conclusion without the chain, he asked for it.

**Currency is euros.** He corrected a `$` in the UI. Irish shop.

**Every requested product change updates this file.** Record the reported
behaviour, the diagnostic evidence, the agreed rule, the implementation and
the regression/sabotage result. Do not leave the next session to reconstruct
why a guard or threshold exists from code alone.

---

## 2. Corrections he made - and what I had wrong

**Overnight hours belong to the day the shift starts.**
I proposed a "scarcest hours first" fix for uncovered Sundays. He overruled me:
the real issue was that a Sunday night shift covers into Monday. He was right
and my fix would have been wrong. *Lesson: when he contradicts a diagnosis, he
is usually reasoning from the real shop and I am reasoning from the code.*

**Familiarity must block, not warn.**
I had it as a soft warning. *"These are not rules - if a person hasn't worked
that shift before, avoid it completely."* Same again for manual edits: *"It
should not allow me to do it. It should pop up a dialog saying it cannot be
done."* When he says a rule, he means a hard constraint.

**Let the solver choose shift lengths.**
I had fixed 10-hour blocks for contract staff. *"Let the solver decide the
shifts of full time workers based on the requirement… 8, 8.5, 9 and so on."*

**42.5 hours means time on the floor, breaks included.**
Not paid hours. This distinction moves every wage figure and I had it inverted
initially.

**Import comes before adding staff.** He reordered the setup checklist: import
is step 2, employees step 3, because the import creates the employees.

**12 hours, not 11, for maximum shift length.** He checked with his manager.

**Split shift ≠ back-to-back.** I was summing any two shifts in a day against
the 12-hour cap. He confirmed the distinction I proposed: touching shifts are
one long stint, shifts with a real gap are two. *"Yeah, that is what i meant.
Thanks for the correction."*

**He had already shared his repo link.** I ran `git init` and set up a fresh
repo when `github.com/Aneeeesh/Roster` already existed and he had told me so.
*Lesson: search the transcript before assuming something is missing.*

**"Have we built this or not?" - check the code, because twice it was "yes".**
He asked whether the app suggests a fixed shift when he keeps making the same
edit. It does: `corrections.py` → `/reports/corrections` → the What It Learned
page, 28 tests. He then asked whether pressing Agree sets it up automatically
or sends him to the employee page. It sets it up: `apply_suggestion` writes the
fixed shift or updates the employee record itself. Answering either from memory
would have had me rebuild working code. *Read the route before answering a
"does it do X" question.* The only thing actually wrong was the wording - the
suggestion said the setting lands "on their employee record where you can
change it back", which reads as an instruction to go and do it yourself.

**He collapses my design forks by reasoning about the manager.** I split his
request into A (suggest a fixed shift) and B (fix the learned demand shape) and
asked which. *"Option A. Because if the manager decides to put that change as a
fixed shift, there is no need for option B."* He is right that A covers the
case he has; the residue B would have handled - the shape still being wrong for
whoever covers when that person is off - is real but hypothetical, and by his
own §10b rule it waits for evidence.

**When my explanation is too abstract he says so, and the fix is his own shop.**
*"I did not understand this. Can you explain it to me like a ten-year-old?"*
came after a paragraph about double-counting and demand profiles. Rewriting it
as "twenty-four weeks, twenty-four votes, your change is one vote" landed
immediately. *Explain in shifts and weeks, not in weights and windows.*

**He expects the obvious thing, not a refusal.** On dragging a shift onto an
occupied cell: *"I want those two shifts to be exchanged."* The app said "that
slot already has a shift", which is true and useless - two people trading
shifts is the commonest reason to drag at all. Same instinct as §4b: refusing
is rarely the right answer to a manager who knows what they want.

**He knows his staff, and that beats my model every time.** In one session he
corrected four of my "findings" out of existence with facts the app already
held but was not using:

| I reported | He said | Where the app already knew |
|---|---|---|
| Teja 56.6h/week | - | duplicate week; `latest_per_week` |
| Everyone under their hours | six of them left months ago | `is_active` |
| Aneesh under by 8.8h | *"he changed his availability to Saturday and Sunday only… he might end up getting 16 or 17 hours. That's okay, that's how it works."* | availability rules |
| Emma and Jamie badly under | *"Emma was on holiday and Jamie was also on holiday"* | the holidays collection |
| Megan and John stealing each other's shifts | *"both of them work 6 to 4"* | `SlotHistory`'s own docstring |
| Emma stealing John's Friday 06:00 | *"Emma usually works on Friday at 6 a.m."* | same |

**Ask him before building.** Each of those was a question he could answer in
one line and I could not answer at all. A shortfall and a resignation are
indistinguishable from inside the data.

**"Top Oil data is not the universal data" - he has now said this three
times.** Once about the importer, once mid-session unprompted, and once more
after I proposed a fix. Every time he was right and every time it was because I
had started designing from one shop's symptom. The swap pass was built from a
gap that a corrupt import invented; deleting it was the direct consequence of
taking him seriously. **Treat the reference shop as a fixture that can be
wrong, not as the specification** (CLAUDE.md §9b, §10b).

**He asks the deflating question at exactly the right moment.** *"Do I have to
do these changes for my product to work?"* after I had laid out three
increasingly large options. The answer was no, and I should have led with it.
He also asked *"do I need AI because it decides whether it can swap or no?"* -
which correctly identified that I was reaching for machinery where arithmetic
would do. **When he asks whether something is necessary, he has usually already
noticed it is not.**

---

## 3. My recurring failure modes

**I diagnose from the symptom instead of the data.**
The worst instance: 66 uncovered hours. I confidently blamed the familiarity
rule, wrote several paragraphs of mechanism, and was completely wrong - he had
two employees and needed 109 hours of cover. The diagnostic output showed
`weeks learned: 0`, which killed my theory instantly.
**Fix: ask for the diagnostic output BEFORE explaining. One command beats four
paragraphs of plausible reasoning.**

**I assume schema and API shapes instead of checking.**
- Assumed `users.shop_id`; the link is actually `shops.owner_id → users.user_id`
- Assumed `read_xlsx` takes bytes; it takes a path
- Assumed `hours_by_day` returned a tuple; it returns a dict
- Wrote a test CSV with the wrong column layout for the parser
Each cost a round trip. **Grep the definition first - it takes seconds.**

**My arithmetic in tests has been wrong more than once.**
Wrote "87h vs 85h" when the numbers gave 82.5. Chasing that error did find a
better test, but I should verify the maths before writing the assertion.

**I write ambiguous status messages.**
`"Checked 0 employee(s)"` was equally true of a healthy shop and a mistyped
shop id - exactly when you need to tell them apart. Also wrote a genuinely
garbled comment in `models.py` about `min_rest_hours` that had to be rewritten.
**Read messages back as if you did not know the answer.**

**I introduce regressions in adjacent code.**
Made the calendar icon invisible with `filter: invert(1)` plus
`color-scheme: dark` - black on black. Left dead scaffolding (`if False else
None`) in a test. **Check the thing next to what you changed.**

**A rename is not a safe refactor, and I keep treating it as one.**
Renaming `was`/`now` to `was_start`/`now_start` in `_suggest_from` broke two
things at once: the block below still referenced the old names, and the guard
`if now <= was: return None` went with them. The second was the dangerous one -
without it the availability branch would have set somebody's earliest start
EARLIER than the one they already had, which is the opposite of what that
setting means and would not have looked wrong in the UI. Caught only because a
test existed for it. **After a rename, grep the old name before running
anything.**

**I nearly overturned a decided question as a side effect of an unrelated one.**
Asked to notice shifts being lengthened, my first version answered *any*
reshape with a fixed shift - which silently reversed
`test_an_earlier_start_suggests_nothing`, where somebody had deliberately
decided that being pulled in early says a person was free all along, not that
anything needs setting. The test failing is what stopped me; without it the
behaviour would have changed with no one noticing. **When a new branch widens
a condition, list what used to fall through it and check each was not a
decision.**

**I wrote an unverified claim into a comment again.** Same failure as the
`_apply_fixed_shifts` one below, one session later. I justified keying the swap
on `(employee, day)` by writing that matching on `shift_id` "would move every
shift at once" - true of that line in isolation, but the server stamps a
`shift_id` on every path that creates a shift, so it never happens. Checked
before committing and rewrote it to give the real reason (consistency with the
validator and `diff_roster`). **A comment that explains a choice by naming a
bug is asserting the bug exists. Verify it or do not name it.**

**I have stated things about his own app that were false.**
Told him no password reset flow existed when `ForgotPasswordReq` and
`ResetPasswordReq` were right there. Described the Supabase design register as
dark when it is white - and he picked a palette based on that, then had to
reject it. **Verify before describing, especially when he will act on it.**

**I used the wrong email.** Used his Claude account address in a script
instruction when his app login is different. Small, but it wasted a run.

**I write regression tests that pass without the fix.** Three times in one
session. Each looked green and proved nothing:

- The owner-reservation test gave the early slot's history only to its owner,
  so the second person was never a contender for it
- The "Regenerate actually varies" test matched on start time alone, and
  Monday runs TWO shifts starting 16:00 - it collected two names whatever the
  code did
- The Rebalance Day tests passed with the freeze disabled, because when every
  other day is fully locked, re-solving them changes nothing anyway

**Fix, and it is cheap: break the fix deliberately and re-run before moving
on.** `cp file /tmp/bak`, disable the branch, run the test, restore. If it
still passes, the test is decoration. This caught all three.

**I claim work is finished when it is not.** Said "everything in the queue is
done" with Phases 2–5 of the corrections work outstanding. He said *"nope,
everything in the queue is not done"*. **Before saying done, re-read the list
rather than recalling it** - the doc was right there.

**I infer intent from data when I should record it.** The setup checklist
worked out whether pay and age had been reviewed by comparing them to the
importer's defaults. It cannot tell a placeholder from somebody who genuinely
is 25 on that rate working 40 hours - their step could never be completed.
**"Has a human looked at this?" is provenance, not a property of the values.**
Same distinction as §5 of CLAUDE.md, from the other side: derive state where
you can, but a DECISION has to be recorded.

**I write a diagnosis into a comment before I have tested it.** The worst
instance this session: two people showed 60h against a 40h contract. I decided
`_apply_fixed_shifts` was placing them twice after a Rebalance Day, added a
guard, and wrote a comment stating that as the cause - then tested it and
found no duplicates at all, through the solver OR the route. The duplicates
were real in his data; my explanation was invented.

**A comment is a claim. If it says "this happens because X", X has been
demonstrated.** The guard stayed (nothing should place two shifts for one
person on one day) but its comment now says "defensive, not a fix for a
reproduced bug" - which is the truth and is still useful to the next reader.

**When the cause will not come out, move the check to the boundary.** I could
not find which pass created the duplicates. Rather than keep guessing I
asserted the invariant once at the end of `solve()` - remove the extra, undo
its accounting, and REPORT it by name. Cheaper than auditing five passes,
holds against a sixth, and the report will name the pass next time. That is a
better outcome than a lucky guess would have been.

**I keep blaming the environment before the code.** "Restart the backend",
"stale module", "warm --reload" - three times, and each time the app was
current and the cause was in the logic. He restarted everything twice on my
say-so. **Build the check instead of guessing** (`ml/check_live_code.py` now
answers it in one command).

**I check that the arithmetic is right without checking that the POPULATION
can give an honest answer.** This is the single most expensive habit I have,
and it cost most of one session in four separate forms:

- **Duplicate weeks.** Reported Teja averaging 56.6h - above his 40h cap and
  above the 48h legal limit. A week with two approved rosters had both counted.
  `demand.py`, `slot_owners.py`, `corrections.py` and `learning.py` all dedupe
  through `latest_per_week`; my diagnostic did not.
- **Leakage.** Solved an already-approved week to grade the solver against it.
  `_weighted_weeks` skips only `age < 0`, so the target week itself carries
  full weight - I asked it to reproduce something it had memorised and took
  the perfect result as evidence. *He* spotted this, not me.
- **A model I had only half read.** Reported eight shifts as stolen from their
  owners. `owner_of` returns ONE person; a shape that runs twice has two
  regulars, and `SlotHistory`'s own docstring says so in the very case he
  raised (Megan and John both on 06:00–16:00). My script had only ever met
  slots that run once a day.
- **Leavers.** "Everybody is under their hours" was six people who had left
  months earlier and were still marked active.

Every one of these produced a confident, plausible, wrong number. **Before
running a measurement, write down what a non-zero answer would look like AND
what would make the population unable to produce one.** Implausible outputs -
56.6h, a perfect score, eight simultaneous bugs - are almost always the
measurement, not the system.

**A test that a value is non-zero is not a test that it DISCRIMINATES.** I
built an hours-need ranking term, wrote nine passing tests, and it changed not
one hour of the roster. `hours_aim` was populated, `_hours_need` returned a
plausible negative number, everything was green - and it returned the SAME
number for everyone, because I had copied `_contract_need`'s `-min(shortfall,
span)` without thinking about what it needed to express. Early in a week
everybody is short by more than one shift, so everybody tied. **Anything whose
job is to ORDER things needs a test that two different inputs give two
different outputs.** A constant passes every other kind of test.

**Local rules cannot fix global properties.** The same hours term failed again
even once it discriminated, and the reason is structural: a per-slot tie-break
answers "who takes THIS shift", while "Jane should finish the week near 28.8h"
is a property of all forty slots together. No ordering rule inside a greedy
per-slot loop can express it. Ranking it higher does not fix the mismatch, it
just makes it steal settled shifts. **Before adding a term to a sort, ask
whether the thing being fixed is local to that decision.**

**I mixed two shops in one summary table and frightened him.** Listed an ILS
finding (Teja, 56.6h) in a table about Top Oil with no column for which shop
each row came from. He read it as a tenant-isolation leak, which is the most
serious class of bug this product can have. The data was fine - every query
filters on `shop_id` - but the presentation was not. **Two shops in one
session means every number carries its shop's name.**

---

## 4. What worked - keep doing

**Set the keep/delete criterion BEFORE running the measurement, then honour
it.** Twice in one session this deleted work I had just finished:

- **The swap pass** (338 lines, 26 tests, all green) - built to fill a Friday
  that came out empty. The criterion was "keep only if uncovered hours fall".
  Once a corrupt import week was unapproved, the gap disappeared and the pass
  never fired on any week. Deleted.
- **The hours-need ranking term** - built to even out hourly staff. The
  criterion was "keep only if fewer than 11 of 18 are off their aim". It
  changed not one hour, twice, for two different reasons. Deleted.

Neither deletion was a wasted session: the swap pass work found the corrupt
week, and the hours work produced four diagnostics and the structural insight
that a per-slot sort cannot fix a whole-week property. **Stating the bar first
is what makes it possible to walk away from something that already works and
looks reasonable.** Writing it down after the fact never survives contact with
having built the thing.

**Sabotage every test, including the ones that pass.** Three of four sabotages
failed correctly; the fourth - the guard against repeating the
`scheduler.py:1738` bug - stayed green when I deliberately moved the term up
the sort. It used an OWNED slot, where rank 0 wins regardless, so it could
never have caught the thing it was named after. The replacement uses a slot at
58% ownership, just under the bar, where the ordering actually decides.
**A test named after a bug is not a test for that bug until you have seen it
fail.**

**Build the diagnostic instead of theorising.** The Emma question went through
four wrong explanations from me - stale code, ownership ranking, apportionment -
before `explain_day.py` showed the actual arithmetic. Every one of those
guesses cost a round trip; the tool ended it. `ml/` now holds around nine of
them - `check_hours`, `check_contract_cost`, `check_live_code`,
`check_rest_gaps`, `diagnose`, `explain_day`, `show_roster`, `why_slot`,
`who_is_placeholder` - alongside the migrations, and they are the
highest-value thing built across these sessions. **Look for an existing one
before writing a fresh query.**

**Separate the layers before debugging.** "Emma is missing" had two completely
different possible causes that look identical on screen: the slot is not in
the day's plan at all, or it is and somebody outranked her. No amount of
tuning who-beats-whom helps with the first. Ask which layer before designing.

**A/B the rule instead of reading the symptom.** The question "did owner-first
starve a full-timer?" cannot be answered by looking at `under_contract` - a
person can be short because the trading hours are not there at all, and reading
that as proof owners caused it is how a fix gets built for a problem nobody
has. `check_contract_cost.py` solves the same week twice with
`OWNER_BEATS_CONTRACT` on and off, same seed, and diffs. Short in both runs
means the hours are missing; short only with it on is the evidence. Answer at
the reference shop: nobody short either way, and 18 placements across 12 people
would change hands if it were switched off. **Option B is not needed. Do not
build it without re-running this.**

**Ask what would make this number non-zero BEFORE running it.** Four times in
two days I measured a population that could not have produced a non-zero
answer, and reported the zero as if it settled something:

1. `under_contract` before establishing that anybody *could* be reported short
2. hour-rounding against the manager's **approved** rota - hand-built, 24h,
   continuous by construction, so no hole was possible. He spotted that one:
   *"this is the output from the last 24 weeks, which are made by my manager,
   not from the solver"*
3. the same check counting only hours where the shop is **completely empty**,
   when the actual question was headcount shortfall - a 17:30 start credited
   with 17:00 leaves nobody missing, just one fewer than needed
4. reporting "PASS - only Wednesday moved" when *nothing* had moved

Every one had the same shape and the same fix. The habit is not "check the
result", it is **state what a non-zero answer would look like, then confirm the
measurement can produce it.** A detector that has never fired is not evidence.

**Test the measurement on a case with a known answer.** After the third time,
`check_partial_hours` got 13 hand-computed cases - overnight wrap, Sunday night
into Monday, two people overlapping, leave not counting - and later a synthetic
roster with a deliberate hole, to prove the detector fires at all. That is what
made the eventual zero trustworthy.

**A second real file is worth more than another test.** He uploaded his own
month-in-one-tab spreadsheet and it broke the importer three ways at once -
weeks merged, dates lost, roles invented - none of which 60 passing tests had
caught, because every one of them was written against Top Oil's shape. His
framing is now §9b of CLAUDE.md:

> Top Oil data is not the universal data. I am just using that data to test
> and give the feedback and improve what is wrong.

The tell was that the symptom he reported ("it is using role priority, not
who works Mondays") was three layers downstream of the actual fault. When a
complaint is about the solver, check what the solver was FED before checking
what it did.

**Attribute before fixing.** Half-hour finishes had an obvious suspect and a
plausible story. Rather than edit it, `--edges` split every off-hour edge four
ways: start or finish, inherited or manufactured, salaried or hourly. It came
back 42 of 42 manufactured finishes on salaried staff - unambiguous, and worth
the extra round trip because the fix meant overturning a documented rule.

**Say how big the denominator is, or a clean result means nothing.** First
version of that script printed "nobody is below their minimum" - which is
equally true of "the solver reached everybody" and "there was nobody to reach",
and those lead opposite ways. Only salaried staff with a contract band can be
reported short at all. It now names them first: 6 of 31, five with tight bands
(40–40, 45–45, 41–42.5) and Martin on 18.5–42.5, whose floor is so low he
contributes almost nothing to the result. **Any "no problems found" needs the
count of things that could have been a problem.**

**Break only the new branch to check a new test.** Disabled the new same-start
condition with `if False` and left everything else intact: both new tests
failed, the regression guard still passed. A test that passes without its fix
protects nothing, and three of them did earlier in this project.

**With no browser, verify the logic in a scratch harness.** The swap fix was
pure frontend logic, so it went into a standalone node script - seven cases
including bystanders staying put and, the one that would actually corrupt a
roster, that no swap can put two people in the same `(person, day)` cell from
either drag direction. Not the same as seeing it work, and the commit says so.

**His bug reports are precise, and the numbers in them are the diagnosis.**
"60h but the roster shows 40" plus a dry run listing four duplicate rows was
enough to prove the bug, locate it to one roster out of sixty, and identify
which pass was involved - all before I understood the mechanism. When he
gives a number, do the arithmetic on it: Megan's six shifts of ten stopping
at exactly 60 pointed straight at `max_weekly_hours = 60` being the limiter.

**Say plainly when a refusal is correct.** Twice the app was right and he
thought it was broken - the five-day guard blocking my own test fixture, and
the checklist flagging four genuinely untouched records. Saying "no, this is
correct, and here is why" is more useful than fixing a non-bug. But both times
the MESSAGE deserved the complaint even though the LOGIC did not.

**Measure before designing.** Before making 11-hour rest a constraint, I
checked it against 2009 real shift pairs from his manager's rosters: 99.6%
compliant. That number decided the design. Had it been 70%, a hard block would
have left the solver fighting its own training data. He explicitly liked this
order of operations.

**Use his real roster as ground truth.** `new roster 26.xlsx` settled several
arguments - the familiarity question, the role mapping, the rest rule. When a
design question is really an empirical question, go to the file.

**Say when I was wrong, plainly and early.** He responds well to *"I was
wrong"* followed by the correct answer. No hedging.

**Flag consequences of his own choices.** He chose "block past weeks entirely",
which would have made imported historical rosters permanently unfixable. I
implemented his choice and named the trap; he then asked for the fix. That is
the right pattern - respect the decision, surface the cost.

**Dry-run everything that touches his data.** Every `ml/*.py` script prints
what it would change and needs `--commit`. He used these repeatedly and the
dry runs caught real problems, including a role migration that would have
ranked his most senior manager below the night staff.

**Argue against bad ideas with reasons.** Advised against replacing the solver
with an LLM, against Unlimited-OCR, against Supabase, against a software
patent. Each time with specific numbers and each time he accepted it. He does
not want a yes-man.

---

## 5. Facts about his setup

- Shop: **Top Oil South Link**, ~24 staff, Ireland, euros
- App login: **anishbond27032002@gmail.com** (not his Claude account address)
- Repo: **github.com/Aneeeesh/Roster**, private, branch `main`
- Shop id: `shop_645772aee6b5`; a second "Test Shop" also exists in the DB
- His role ladder uses abbreviations the sheets spell out - "Ass Manager" vs
  "Assistant Manager", "Shop Floor" vs "Floor Assistant". Hence `role_aliases`.
- Windows / PowerShell. Venv at `backend\venv`, activate before running scripts.
- Workbook lives at `C:\Users\anees\Downloads\new roster 26.xlsx`
- Second app login also in use: **aneeshthimmapurmath@gmail.com** (current
  shop, 25 staff, 24 approved weeks). The older `anishbond…` account is the
  earlier shop.
- **Code Runner's ▶ button uses global Python**, so anything in `ml/` fails
  with `ModuleNotFoundError: motor`. Always
  `.\venv\Scripts\python.exe ml\script.py --email …` from `backend\`.
- `craco build` takes longer than a sandbox tool call allows. Frontend changes
  can be Babel-parse-checked but NOT build-verified here - say so rather than
  implying the build passed.

---

## 6. Where the product stands

Built this session, all general behaviour with no shop-specific code:

- **Slot ownership** - 60% of the weeks a slot ran, over 4+ weeks. Owner beats
  contract need; owners are reserved from earlier slots; leavers cannot own.
- **Seeded Regenerate** - varies only unowned slots, weighted. Rebalance does
  not seed.
- **Extra staff** and **Rebalance Day**.
- **Corrections learning Phases 2–4** - the falling edit count, suggestions
  that write real settings, Rebalance made primary.

Since then: force approval with named breaches and a hard floor that no
password clears; editing warns instead of refusing; a printed rota built for a
wall rather than a screen; leave no longer counted as a contract shortfall;
recency-weighted demand with a seasonal echo, and the "Against the usual"
panel beside Advisories.

Latest additions:

- **A lengthened shift is now a suggestion.** Same start, different finish,
  three weeks running → "Make this a fixed shift" at the corrected hours,
  either direction. This was the commonest edit of all and it produced nothing,
  because the `moved` branch read only the start time.
- **Dropping a shift on an occupied cell swaps the two.** It used to refuse.
- **`OWNER_BEATS_CONTRACT`** is a named switch rather than an inline
  expression, so the decision can be turned off and measured. Production must
  never set it False.

**Option B is closed, with evidence.** `check_contract_cost.py` says nobody at
the reference shop is below their minimum with owner-first on or off, and 18
placements across 12 people would move if it were switched off. Do not build
the look-ahead. If a second shop complains, re-run that script first - the
answer is a fact about Top Oil's rota, not about the algorithm, and §10b's
constants were calibrated on the same rota.

**Hour-rounding: closed at the solver, open at the model.** The solver no
longer manufactures half-hour edges - off-hour finishes 11.2% → 1.1%,
over-counted hours 25/week → 12.75 against the manager’s own 12. Making
`hours_covered` strict (option A) is the only remaining source and would
re-base learning and solving together. See CLAUDE.md §7d.

**Two features built and deleted, on stated criteria.** `_swap_to_unlock` (fill
an empty day by freeing somebody from an earlier shift) and `_hours_need` (an
hours-distribution term in the rank tuple). Both worked, both were tested, both
changed nothing measurable. See §4. Do not rebuild either without new evidence -
and if a second shop reports "somebody could have covered that day", start by
running `find_corrupt_weeks.py`, because that is what the first report turned
out to be.

**The third attempt at hours distribution was KEPT** - see below. The pattern
across all three is the lesson: two local mechanisms aimed at a global
property did nothing at all, and the one that worked reads every person's
weekly total and moves shifts between them.

**The hours-distribution question is now ANSWERED - third attempt, kept.**
`_rebalance_hours` (CLAUDE.md §2f) runs after the fill and moves unowned
shifts from people above their usual week to people below it. Total distance
from usual 68.4h → 50.6h; worst case −15.8h → −8.8h; nobody left above their
usual. The COUNT of people more than 2h off did not move, which was the bar I
set, and I caught myself arguing past it - so the keep/delete call went to
him and he said keep.

Three things that only worked on the third try, and are the transferable part:

- **The target must be a WINDOW, not a decayed average.** An average lags
  anybody whose hours are changing, which is precisely who a fair share-out
  is for. He spotted this: *"maybe in the last few weeks jane is working 30
  to 34 hours a week."* She was, and my figure said 28.5.
- **The mechanism must be GLOBAL.** Two attempts inside the per-slot sort
  changed literally nothing. A sort answers "who takes this shift"; the
  target is a property of the whole week.
- **"Strictly fairer" is not enough on its own.** Total distance falling
  permitted stripping 16h off somebody 10h over. Roisín went +9.8 → −6.2
  before the "never push the donor below their own usual" rule existed.

His question *"will our hours be reduced and lost, or will Jane keep her
hours?"* found a guarantee nobody had written down: the pass MOVES work and
never deletes it. Now three tests.

**The earlier record of this, for context.**
On the 25-person shop, hourly staff come out spread around what they normally
work - Jane 13h against 28.8h, Roisín 31h against 21.2h - while the week is the
right size (+2%) and every displacement of an owner is lawful. Three ways to
address it, none built:

1. **Report it, do not solve it** - show "Jane 13h, usually 28.8h" beside the
   roster. No solver change, cannot produce a wrong roster.
2. **A balancing pass after the fill**, moving unowned shifts from people above
   their aim to people below. Global, so it CAN work - but it is the swap
   pass's shape, and that earned nothing.
3. **Replace greedy per-slot assignment with real matching.** Correct, and a
   rewrite of the solver's core.

**Measure whether it is a problem first.** "Aim" is a construct I invented and
never validated against what the manager actually corrects. `measure_edit_
burden.py` answers it from real corrections. If managers approve these weeks
untouched, the misallocation is mine, not theirs.

**New diagnostics, all shop-agnostic:**

- `why_empty.py` - why nobody could be placed on a day, in the solver's own
  words, including the silent rejections `_is_eligible` never states and the
  leave cases that never reach it at all
- `check_hours_vs_history.py` - recency-weighted usual hours vs generated,
  split salaried/hourly, bounded by availability and booked leave, with
  suspected leavers separated and a "is the week the right SIZE" verdict that
  distinguishes a demand problem from a distribution one
- `check_why_these_shifts.py` - owned vs tie-break hours, and whether any owner
  lost a slot without a lawful reason
- `find_corrupt_weeks.py` - approved weeks that cannot physically have
  happened; unapproves rather than deletes, dry run by default

**Two real faults found, neither fixed:**

- **Leavers stay active.** Six at Top Oil, gone 10–28 weeks, still holding
  ownership claims and still considered for every shift. `is_active` handles
  them correctly the moment somebody sets it; nothing ever prompts the manager.
  Small feature, affects every shop that has ever lost staff.
- **A corrupt import week survived in the data.** The multi-week parser was
  fixed, but the bad week it had already written stayed approved, and
  `demand.py` believed the shop ran four times the staff it does. Everything
  measured on that shop was wrong until it was unapproved. There is no guard.

Still outstanding: **Phase 5** (re-run `measure_edit_burden.py` and prove the
numbers moved). That is the only honest verdict on the whole session, and it
needs several more approved weeks before it can be run.

**Never seen in a browser, by me:** the printed rota and its page-count
chooser, force approval with red breach names, Add extra, the rebalance-day
links, the What It Learned page, the "Against the usual" panel, and the swap
drag. All are logic-verified and none is eye-verified. He has said he will look
"when everything is done" - offer to drive Chrome through them rather than
letting him find the broken one.

---

## 7. Still parked, by his choice

- **Billing / paywall** - disabled in two places that can disagree
- **Docker, CI, rate limiting, error tracking, backups, GDPR paperwork** (DPA,
  data export and delete). He will write the privacy policy himself before
  hosting.

**Resend email is DONE** - verified domain, dispatch working, roster PDF
attached, boss recipients configured. Remove it from any "parked" list.

He said "not now" to billing. On the §13 list generally: *"Leave this out."*
Do not re-raise unprompted more than once. When he asked what §13 was, the
honest answer was that it - not the solver - is what stands between this and a
paying customer, and that remains true.

**Also parked, from this session:**

- The three hours-distribution options above. He asked *"do I have to do these
  changes for my product to work?"* and the answer is no: the roster is legal,
  fully covered, respects settled shifts, honours contracts, and is within 2%
  of a normal week.
- `strict_days_off` as a per-shop setting. He chose it, I never built it. The
  field exists in `models.py` and the check at `scheduler.py:959` is already
  correct - the work is only the settings API and UI, default staying `True`.
  Worth knowing: because it defaults True everywhere, `relax_preferences`
  currently cannot reach the day-off check at all, so that branch is dead in
  practice despite the comment describing it as live.

---

## 8. The arrivals model, and two ways the measurement lied

The fix itself is in `CLAUDE.md` §7a. What belongs here is how nearly it went
wrong twice, in the same session, in the same way.

### The design mistake: a parallel fill instead of a different slot list

The first attempt wrote `_staff_by_arrivals` and `_place_one_arrival` beside
`_staff_by_slots` - a second fill path with its own ranking. It broke about
forty tests, because `_staff_by_slots` does seven things that had to be
reimplemented and were not: pins cancelling a slot, owner reservation across
the day, seeded variation (§2c), extras consuming nothing, `only_day`
narrowing, duplicate-day prevention, gap reporting.

The right change was **one line**: `_staff_by_slots` already matches pins on
START time, so arrivals only had to change where the slot list comes from.
`slots = self._slots_for_day(day)` instead of `self.demand.slots_for(day)`,
and everything downstream was already correct. Estimated at three times the
effort it needed, and the reason was not reading `_staff_by_slots` before
starting.

> **Before writing a second version of a pass, read the first one to the end.**
> Most of what looks like new behaviour is a different input to old behaviour.

### The measurement mistake, twice, both times a population that could not answer

**Once for the fixtures.** Five tests were written for the arrivals model and
all five passed with `USE_ARRIVALS = False`. Every one was vacuous: the
fixtures were small, tidy shops where the shape list happens to be right.
Reasoning about *when* it would be wrong also failed - a prediction about the
apportionment tie-break was wrong because recency weighting breaks the ties.
What worked was **searching**: 400 randomised fragmented shops, of which the
shape list gets 189 wrong, then freezing two as fixtures - one that starts
four openers where three open, one that starts **none** where two open.

**Once for a deletion.** The per-hour apportionment was measured over 120
randomised shops, changed the roster in **zero** of them, and was deleted on
that evidence, with a comment explaining why. Two existing tests failed
immediately. The 120 shops all had one structure - a pool of people who all
work all of an hour's shapes - which is precisely the case where
`_usual_finish` falls back to the shop's commonest finish and the placeholder
cannot matter. The fixture that catches it is a slot **shared by four people
who each work only that shape**, and `test_slot_scheduling` already had one.

Both are the same fault as the five before them, recorded in §2 above:
**arithmetic verified on a population incapable of giving a different answer.**
Randomising one dimension is not a general population. The question to ask is
not "did I test enough cases" but **"what structure would make this matter, and
is it in my sample at all"**.

### What the sabotage sweep is for

Every mechanism was switched off in turn and the suite re-run:

| sabotage | tests that fail |
|---|---|
| `USE_ARRIVALS = False` | 4 |
| collapse the hour onto its commonest shape | 2 (in `test_slot_scheduling`) |
| the slot's finish wins, not the person's | 2 |
| presence does not cap arrivals | 1 |
| the coverage floor obeys the cap | 1 |

Three of the five caught nothing on the first pass. A test that passes with
the fix removed is not a weak test, it is an absent one - and it is
indistinguishable from a real one until sabotaged.

### Still owed

`ml/check_arrivals_ab.py` has not been run against the real shop, because the
sandbox has no MongoDB. Until it has, the honest statement is that the model
is right in principle and green in tests, and **nobody has yet checked whether
it reproduces the manager better or worse**. The bar was fixed before the
model was built and the script applies that bar rather than a new one:

> arrivals difference falls substantially AND exact matches do not drop. If
> matches fall, revert - a model that is theoretically right and reproduces
> the manager worse is not an improvement.

Baselines to beat: arrivals difference **23.1 people-starts**, exact matches
**14** of the ~56 shifts the solver actually chooses (Megan's, John's and
Kelvin's fixed shifts excluded - the solver did not decide those).

### The verdict came back: worse, and worse in an informative way

31 approved weeks, each solved both ways and held out of its own history:

| | exact matches | arrivals distance |
|---|---|---|
| shape list | **702** | **870** |
| arrivals | 641 | 877 |

Reverted, per the bar, the same day it was measured. `USE_ARRIVALS = False`.

**The exact-match drop is not the interesting number.** The interesting one
is that the arrivals distance DID NOT FALL. That distance is the single
quantity the model exists to fit, and it is fitted *by construction* - the
day is built by asking how many people start each hour and placing that many.
It should have collapsed. It moved by 0.8%, in the wrong direction.

A model that cannot move its own objective on real data is not a model that
is merely unready. Either the fill is not placing what the profile learned,
or a later pass is undoing it. Both are bugs, not judgements about the model.

None of it is visible synthetically: 200 randomised shops agree exactly on
the day's total, and the presence cap does not fire in a reproduction of Top
Oil's own night-shift overlap. **Four weeks came out byte-identical under both
models**, which means arrivals was not active for them at all - worth
explaining before anything else.

`--explain WEEK` was added to print the chain the number travels along -
learned, placed, and what the manager wrote, hour by hour. `learned` vs
`placed` decides it: agreeing means the model genuinely suits this shop worse
and the matter is closed; disagreeing means a bug upstream of the model.

**The discipline that held:** the bar was written down before the model was
built, in the script, so the number could not be re-argued after the fact.
It said revert on exactly this result, and it was applied without
negotiation. Two days of work is not a reason to move a threshold.

### `--explain` found it, and found something else underneath

Eleven hours where the fill placed a different number from the one it
learned. Three were not losses at all - a start pulled an hour earlier, which
is the manager's own *"why can't he call somebody an hour earlier"* working
as intended. The other eight were real, about five a week, which is the ~155
shifts across 31 weeks that the A/B saw.

**The presence cap fired at five of them.** Monday 07:00, Tuesday 10:00,
Thursday 14:00, Friday 13:00, Saturday 18:00 - every one a shift he writes
every week.

The cap was `on_duty >= required`, the literal reading of his rule, and it
compared two different quantities. `required` is a rounded average of BODIES
PRESENT; `on_duty` at 07:00 includes everybody who started at 06:00 and has
not gone home. **That is the changeover double-count that killed the presence
model, reintroduced by the guard meant to protect the model that fixed it.**
Now `>`, which over 80 randomised shops falls from 331 firings in 4102 slots
to 17.

The remaining three losses are not the model's: Tuesday 13:00 was everybody
either left or already working, Saturday 08:00 an 8.5h rest gap against a 10h
rule, Sunday 16:00 seven people unfamiliar with the start. The shape list
places nothing at Friday 13:00 or Sunday 16:00 either.

**The thing worth remembering is what the wrong threshold was hiding.** A
test written the day before - "the solver does not invent a start the shop
has never used" - started failing the moment the cap was corrected. It turned
out `_close_short_hours` pulls a start back to `hour:00` to close a
changeover gap without asking whether the shop has ever started anybody then,
and **the shape list produces the identical `sun 05:00`**. A pre-existing bug
in both models, invisible because an over-eager guard was suppressing its
symptom, and credited to the guard by a test written the same day.

Two lessons, and the second is the uncomfortable one:

- a test that passes for a reason you have not verified is not a passing
  test, it is a coincidence you have not noticed yet
- **fixing a threshold can reveal bugs, and that is the fix working.** The
  temptation on seeing that test go red was to put the `>=` back. That would
  have restored a wrong threshold to keep a real bug hidden.

It is now `xfail(strict=True)`, so it fails loudly if somebody fixes
`_close_short_hours` and forgets to remove the marker. Not fixed in the same
change, deliberately: the A/B has to measure one thing at a time.

### The cap fix worked, and then the sixth measurement error appeared

After it: exact 641 → 679, arrivals distance 877 → 856. Still 23 behind the
shape list on 2175 shifts, so arrivals stays off - the bar was applied
without renegotiation for the second time.

Adding a shifts-produced column killed two live hypotheses at once. Both
models produce **exactly 2001 shifts, identical every week**, so "arrivals
builds a smaller week" was wrong. And both were 174 short of the manager.

I read that as a shared bug worth chasing - "four broken weeks, 148 shifts,
a bigger prize than arrivals" - and said so before checking. It was wrong,
and it was **the same error as the five before it: a population that could
not answer the question.**

`demand.py` line 279: `if age < 0: continue`, a week after the target is not
evidence of anything yet. So for the earliest approved week every other week
is in the future, the profile has nothing to read, it falls below
`MIN_WEEKS_FOR_DEMAND` and drops to generic block coverage. Jan 26 has one
prior week, Feb 02 two, Feb 09 three - and Feb 16, the first with four, is
**exactly** where the output jumps from 33 shifts to 70.

Nothing was broken. The solver cannot learn a shop's patterns from weeks
that have not happened, and should not pretend to.

The fault was in the A/B: the holdout guard was `len(history) >= 4`, which
counted every OTHER week including the thirty in the future. **Holding a
week out is not the same as only showing the model its past.** Fixed to
count weeks strictly before the target; the four are now skipped and named,
with the reason.

What it cost: 198 of 856 arrivals distance, 23% of the score, from weeks
where both models ran the same fallback and the comparison learned nothing.
The verdict does not change - arrivals is still 23 exact behind - which is
the only reassuring part.

Two things to carry forward:

- **A holdout has a direction.** Time-ordered data needs a past, not merely
  a gap. Any future A/B in `ml/` should be checked for this before it is
  believed; `check_arrivals_ab.py` had it wrong from the first line it ran.
- **Say "I have not checked this yet".** The 148-shift claim was stated as a
  finding and put to the shop owner as a recommendation before a single line
  of code had been read. It took four minutes to disprove afterwards.

STILL UNVERIFIED, because the sandbox lost shell access mid-change: the
holdout fix compiles-clean and the test suite passes. Both need running
before the next A/B is believed.

---

## 9. No-history and partial-history generation

Three reports that looked related had different causes. They were reproduced
separately before any fix was written.

**Zero history, after closing.** Plain opening-hour blocks stopped at 22:00.
Two later paths crossed it:

- `profile_from_shop_hours` accepted a configured `14:00-23:00` template with
  zero approved weeks, and `_ensure_supervisory_cover` placed it directly.
- `_fit_contract_hours` extended a generated `14:00-22:00` closing shift to
  `23:00` to put a full-timer inside their contract band. It checked the shift
  cap, curfew and rest, but never checked the shop's close.

The rule is now exact: generated work stops at close unless the same post-close
shape ran in at least four distinct prior approved weeks. This is the same
evidence bar as slot ownership. Fixed and pinned shifts remain the manager's
explicit decision. Legacy `00:00-23:59` shops remain 24-hour shops.

**Learned cleanup on arbitrary minutes.** Four weeks of `22:45-23:45` were
copied unchanged into `day_slots`. `finish_granularity` did not touch them; it
only sizes contract trims and defaults to 60 minutes under fifty shifts.
Supported post-close work is now normalised to half-hour boundaries while
preserving its duration (`22:45-23:45` becomes `22:30-23:30`). Both the current
slot path and the arrivals path consume the same clean shape.

**One prior week became three generic shifts.** The diagnostic showed
`learn_demand` correctly reading one prior Monday, a staff target of seven and
seven slots. `build_profile` then discarded the whole profile because it was
below `MIN_WEEKS_FOR_DEMAND`, returned three generic blocks, and generated
three people. A future roster included in the diagnostic was correctly
excluded, so this was not another `age < 0` fault.

One to three weeks now contribute headcount, role mix and daily staff totals,
but not exact shapes, arrivals or ownership. Generic within-hours blocks remain
the shape vocabulary until week four. This uses the only real volume signal
without treating one week as a settled habit.

**Sabotage evidence:**

| removed | regression that failed |
|---|---|
| post-close template filter | zero-history template test |
| contract-fit closing guard | zero-history contract test |
| half-hour normalisation | four-week cleanup test |
| arrivals normalisation | arrivals variant of the cleanup test |
| four-occurrence evidence bar | three-of-four cleanup test |
| partial-history merge | one-week seven-versus-three test |

After restoring every guard, the focused demand, scheduler and 24-week
reference-shop suites passed. The complete backend suite also exited zero;
the only non-pass was the existing expected xfail, with dependency deprecation
warnings unchanged.

---

## 10. Roster groups are separate learning problems, not separate employers

A client with one shop and two operating areas needed independently named
rosters: Shop Floor and Deli were the example, but the names must belong to
the shop rather than to the code. Some employees work in both areas.

The diagnostic found that `departments` already existed on shops and
employees, but it was only a partial UI filter:

- the importer wrote every employee to `Shop Floor` and treated a calendar
  week as a duplicate across the whole shop
- generation read every approved roster into one demand, ownership,
  familiarity and preference corpus
- independent solves did not know that the same employee was already working
  on the other roster

That partial boundary is worse than having none. It displays two groups while
quietly teaching one from the other and gives a shared employee a fresh hours
budget in each solve.

The rule now has two explicit halves:

- **department-local:** imported weeks, demand, arrival/shape history, slot
  ownership, familiarity, preferences, coverage, roster versions and scoped
  custom AI rules
- **shop-wide:** weekly/seasonal hour caps, paid hours, working days, rest,
  leave and double-booking

Shops create and name their own roster groups. Employees can belong to more
than one. Every import chooses exactly one group, and the same calendar week
may be imported once per group. A manually mapped existing employee gains
membership of that group instead of being duplicated.

When another group already has a shift for a shared employee, its latest
visible roster is passed to the solver as an **external commitment**. That
commitment spends hours and a working day and participates in rest checks, but
never counts as coverage or output for the roster being built. The grid and
print view show the other group's name and times as a read-only cell. A manual
edit or sick-cover choice that tries to put the person in both groups on the
same day is refused with the other group and shift named.

The boundary is also recorded in training evidence: generation stores its
group, only that group's history sources and the external commitments it had
to work around. A future model can therefore learn Deli decisions without
mistaking them for Shop Floor demand while still seeing why a shared employee
was unavailable.

**Regression and sabotage evidence:**

| removed | regression that failed |
|---|---|
| shop-wide external-hour seeding | a shared employee was scheduled in the second group after already using their weekly cap in the first |
| department filter on approved history | a Deli import appeared in Shop Floor's `training_context.history_sources` |

The import regression also proves the same week is accepted once in each
group, and the API edit regression proves an existing other-group shift is
returned to the browser and cannot be overwritten from this roster.

---

## 11. A roster group is a workspace, not a dropdown filter

The first department implementation separated roster history and employee
membership, but left one shop-wide settings document and one job title on the
employee. That still made Deli behave like Shop Floor with a filtered list:
it inherited Shop Floor's opening hours, role ladder and supervisory roles,
and the browser had no durable current-workspace context. Reports could also
mix corrections from both groups even though generation had learned them
separately.

The product boundary is now explicit:

- every request carries the selected roster group; legacy clients with no
  selection continue in the shop's primary group
- each group owns its opening hours, shift limits/templates, role ladder,
  supervisory roles, import aliases and demand settings
- an employee may hold a different role in each group, without becoming two
  employees or receiving two hour balances
- import review offers employees from every group for explicit mapping; a
  mapped person gains the new membership and that group's mapped role instead
  of being duplicated
- employees, holidays, fixed shifts, AI rules, current/past rosters, imports
  and learning reports render inside the selected workspace
- employment and legal facts stay shop-wide: weekly caps, paid hours, working
  days, rest, leave entitlement and double-booking do not reset at a group
  boundary
- only the primary workspace has a Dashboard; it deliberately fetches all
  groups, labels every recent roster with its group, and shows the combined
  shop activity feed

The storage remains one shop document. Group scheduling settings are overlays
under `department_settings`; `ShopScope` exposes the effective selected view.
That keeps tenancy, billing, leave and employment attached to one employer
instead of creating fake shops merely to obtain separate settings.

**Regression and sabotage evidence:**

| removed | regression that failed |
|---|---|
| selected group's settings overlay | Deli lost its own hours and role ladder |
| correction-report group filter | each group's learning report counted both groups' approved weeks |
| import mapping membership update | the mapped employee remained invisible in the new group |

The restored tests also prove holiday-balance lists contain only the current
group's people while the primary activity feed includes actions from both
groups. This distinction is deliberate: the list is a workspace view; the
dashboard is the owner's whole-shop view.

---

## 12. Delivery diagnostics must not repeat the message they failed to send

CodeQL found two high-severity clear-text logging paths in `_send_one`.
Failure handling logged the recipient address together with either the email
provider's raw response body or the raw network exception. A provider may
echo parts of a rejected payload, and exception text may contain request
details, so truncating either to 200 characters did not make it safe. The
disabled password-reset path also logged the account address.

Delivery failures now record only a provider status code or an exception
class. The dispatch result returned to the authenticated caller is sanitised
the same way; recipient addresses, response bodies, exception messages,
subjects, HTML and reset links never enter the diagnostic string.

Regression tests use an address and a private marker deliberately embedded in
provider and exception messages, then assert neither appears in logs or in the
returned error. The password-reset-not-configured path has the same check.
Sabotage reintroduced the recipient argument into the provider-status log and
the regression failed on the exact leaked address before the safe line was
restored.

---

## 13. A correction count is not evidence until its opportunities are counted

The fixed `MIN_REPEATS = 3` trigger in `corrections.suggestions` counted only
the weeks where a manager made a correction. It never counted the comparable
weeks where the generated proposal was accepted unchanged. That made three
corrections out of twelve opportunities look identical to three out of three,
and the UI then inferred refusal from the absence of an offer.

The correction learner now compares each pattern with its real proposal
opportunities in the last twelve approved rosters. Recent approvals receive
more weight, a Wilson lower bound keeps one-offs below the offer bar, and the
manager's applied/dismissed decisions calibrate how cautious later offers are.
Leave remains outside correction evidence. The report returns opportunity
count, correction rate, confidence and explicit applied/dismissed state; no
setting changes until the manager accepts the suggestion.

This is a small deterministic online evidence model over each shop's own
approvals, not an LLM call or a deployed cross-shop ranking model. Its later-
week predictive usefulness remains to be measured as clients create new data.

**Sabotage evidence:** replacing the confidence decision with the former
`count >= 3` rule made
`test_three_corrections_do_not_win_against_five_accepted_proposals` fail: it
offered a day-off setting despite five accepted proposals contradicting those
three corrections. Restoring the evidence decision made the focused learner
and correction-report API suites pass.

---

## 14. Test configuration must override `.env`, not politely defer to it

The backend tests promised an in-memory database and no network, but their
bootstrap used `os.environ.setdefault`. `config.py` then loaded `backend/.env`,
so a developer with real Anthropic or Resend credentials silently enabled
those integrations inside pytest. Every roster generation called Anthropic for
an optional summary. The suite became slow, network-dependent and potentially
billable even though scheduler execution itself was fast.

Profiling disproved the first theory. Replacing the solver with a minimal stub
left the five correction-report API tests at about 130 seconds. Printing only
feature booleans then showed `llm_enabled: true` and `email_enabled: true` in
the test process. The fix is at the shared bootstrap: tests now assign their
database/JWT environment explicitly and blank every external integration key
before importing the app. Production configuration is unchanged.

The health test now requires all test integration flags to be false. Sabotage
removed only the Anthropic override; the test failed with `llm: true` without
making a live request. After restoration, the correction-report class fell
from roughly 130 seconds to 10.6 seconds, and the complete backend suite ran in
about 1 minute 42 seconds instead of roughly 12 minutes in the same session.
All tests passed apart from the existing expected failure.

---

## 15. Destructive confirmations belong to the app, not the browser

Employee deletion called `window.confirm` directly in `Employees.del`, which
produced the browser-owned “localhost says” prompt and bypassed the app's
modal styling. The page already had a reusable `Modal`, so no component library
or new CSS was needed.

Delete now opens an in-app `DeleteEmployeeDialog` with the same warning about
retaining past rosters and preferring Inactive for leavers. Only its explicit
“Remove employee” action calls the existing API deletion. Buttons and backdrop
closing are disabled while removal is in progress, and the shared employee
modal now exposes dialog semantics and labelled close controls.

The regression renders the dialog and also asserts that `Employees.js` contains
no `window.confirm`. Sabotage restored a browser confirmation in `del`; the test
failed on that exact call before the app-only path was restored. Frontend tests
and the production build then passed; the existing `RosterView.js` hook warning
is unchanged.

---

## 16. Verify the served bundle, not just the edited source

The employee app-dialog fix was present locally, but the user's browser still
showed the old native confirmation. Fetching localhost:3000's actual
`/static/js/bundle.js` confirmed it contained a browser Remove confirmation
and did not contain `DeleteEmployeeDialog`. This is evidence of a stale or
different served frontend, not evidence that the local source fix is live.
The settings page also still contained three real `window.confirm` calls:
roster-group, role and recipient removal. Those were missed in the earlier fix.

Settings now uses the installed Radix alert dialog with the existing app styles,
keyboard/focus handling and explicit Cancel/Remove actions. The existing server
checks remain unchanged, and removal still requires Save changes. The regression
clicks group removal, verifies Cancel preserves it, then verifies confirmation
removes it only from the form and makes no save request. Sabotage bypassed the
dialog and removed immediately; the test failed before restoration. All six
frontend tests passed after restoration.

Docker Desktop Start/Stop does not rebuild an image. Live updates require a
source bind mount and a watching development process; code copied into an image
requires rebuilding and recreating the relevant container. No Dockerfile or
Compose configuration was found in this checkout, and Docker CLI was unavailable
in this session. Do not claim the user's containers were rebuilt or live-tested;
first locate their configuration and verify the bundle they actually serve.

---

## 17. Official workspace for VS Code, Codex and Docker

**Use `C:\Users\anees\Roster` for development, reviews and testing.**
Aneesh confirmed this is the primary workspace. The Desktop repository is a
separate historical checkout. Changes there do not reach Docker. Check the
active branch and uncommitted changes before working. A saved local branch
does not change what the running containers serve.

See [Docker development](docs/DOCKER_DEVELOPMENT.md) for the distinction
between Atlas and the local MongoDB volume. Verify the mounts and database
target before testing. Keep private settings and backups outside Git.

### Previous Docker setup

During the earlier transfer, fixes made on Desktop were cherry-picked onto
`working-fixes-docker` in the Docker repository. Both copies and the MongoDB
backup were preserved. The frontend and backend were verified against the
Docker checkout at that time. The backend tests required `mongomock_motor`,
which is now a declared dependency.

## 18. Leavers need an action, not advice buried in a removal prompt

The user wanted the employee removal dialog to match the smaller shop-settings
card in their second screenshot, not the rounded employee-edit modal. They also
wanted a visible inactive action, a separate inactive list and blurred backgrounds
for all delete confirmations. Employee deletion reused its page-specific edit
modal while settings used Radix; other pages still called native confirmations.

The shared `ConfirmDialog` reuses installed Radix and the existing `card elevated`
colours/layout, with a blurred backdrop, focus handling, Cancel and an explicit
destructive action. Employees, settings, AI rules, fixed templates, illness and
imported-history removal now use it. Holiday deletion keeps its existing per-day
controls and matching card while gaining the same blurred backdrop; its backdrop
cannot dismiss while deleting. The shared dialog disables cancellation and repeat
submissions while saving and stays open when a caught API failure returns false.

The employee detail now offers Mark inactive/Reactivate; the removal dialog also
offers Mark inactive instead. These persist the existing shop-wide `is_active`
field, preserving employee details rather than deleting the person. Active filters
exclude leavers and the Inactive section lists them separately. Scheduler guards
already exclude inactive employees; no new scheduler ranking or rule was added.
Already-created rosters remain unchanged, and reactivation makes the employee
eligible again. The change applies across shops and roster groups.

Frontend regressions exercise the inactive update, list separation, reactivation,
alternative removal action, shared card, blur, safe cancellation and duplicate
submit prevention. Sabotage removed the inactive filter and blur: both regressions
failed, then all eight frontend tests passed after restoration. The new isolated
API regression verifies stored inactivity, exclusion from new generated rosters,
retention of old shifts and reactivation; it and the existing availability suite
passed (62 tests). Frontend production compilation passed with only the existing
RosterView effect-dependency warning. Changes are in the Docker-mounted working
checkout, `C:\Users\anees\Roster`, not the Desktop copy.

---

## 19. New employee actions must reuse the existing action typography

The user reported that Mark inactive looked different from Edit, Adjust holiday
and Delete, and asked to maintain the existing style/theme. Its button had only
`esp-act`, which inherits the font family but does not specify the neighbouring
actions' size, weight or colour. Adding the existing `esp-act-2` class applies
the same 14.5px size, 600 weight, theme colour and hover styling to both Mark
inactive and Reactivate. No new CSS, palette or behaviour was introduced.

The employee workflow regression now checks the shared action classes in both
states. It failed before the fix with `esp-act` instead of `esp-act esp-act-2`,
providing the same negative control as removing the fix. All frontend tests
passed after applying the class. Keep new actions in the page's established
style instead of introducing another typography variant.

---

## 20. A shared cloud database requires a verified copy and an explicit Docker switch

The user requested database-only cloud migration, leaving frontend/backend hosting
for later, and authorised pausing Docker writes and copying existing data. Atlas
authentication was verified privately, then the empty target and source population
were checked: 3 accounts, 33 employees, 112 rosters and 458 total documents across
13 collections. Keep existing IDs, password hashes and tenant relationships; do not
re-register accounts or transfer only employee records.

Base Compose hardcodes `MONGO_URL=mongodb://mongo:27017`, overriding backend `.env`.
The opt-in `docker-compose.atlas.yml` resolves `ATLAS_MONGO_URL` from the explicitly
supplied private env file, fails when missing, and disables development reset/seed
routes for shared data. Default local Compose and the original MongoDB volume stay
unchanged. Start/recreate with both files; Desktop stop/start keeps current container
configuration, while a plain Compose recreation can switch back to the old local DB.
The two databases do not synchronise themselves.

Backend writes were paused for the native backup/restore. Docker's restore process
could not access its private credential config even when explicitly run as root;
the installed Windows tool passed a no-write dry run and performed the restore.
The local backend was restarted while diagnosing failed attempts. No local data
was deleted, and Atlas was confirmed empty before retrying. Raw credential-bearing
tool output was suppressed/redacted; the temporary credential config was removed.

Before switching, every copied document/ID and index was checked against the frozen
source manifest, not merely collection counts. A negative control changed only an
in-memory expected account count and correctly failed verification, without altering
either database. The running backend then confirmed Atlas connection, matching core
counts, disabled development reset routes and HTTP 200 health. This is migration
verification, not a claim that the full scheduler suite or a browser login was run.

The sensitive archive remains under ignored `mongo-backup/atlas-transfer/` as a
fallback. Cloud backup scheduling and app hosting are still separate work. Keep
teammate secrets private and isolate experiments from the shared customer database.

---

## 21. Pending roster data is not an empty shop; avoid per-version cloud reads

After the Atlas migration, the roster page said "No employees yet" while the
sidebar showed 25. The diagnostic returned all 25 employees in 0.20s, but the
parallel roster request took 3.95s and transferred 84 complete versions (2.9MB).
`RosterView` initialised employees to an empty array, rendered the empty state
before `Promise.all` completed, and did not catch load failures. Setting its
department after loading also triggered a redundant fetch. This was not lost data.

The page now distinguishes loading, failed/retry, and successfully empty states.
It requests only the selected week; explicit archived-version links still fetch
their named roster directly. A stable load callback avoids the department-triggered
duplicate request, and a request counter prevents older responses from overwriting
new navigation. Existing page styling is reused, with status/alert semantics.

`list_rosters` now accepts an optional week filter, preserving the unfiltered API
for other callers. Its cross-group cover previously queried MongoDB once for each
version. It now reads the relevant weeks once through the tenant-scoped collection,
then reuses those candidates in the existing cover helper. No persistent cache,
scheduler ranking change, or loss of current cross-group commitments was introduced.
The previous per-week 500-candidate ceiling and latest-visible-version ordering
remain intact; the batched query itself is not globally truncated.

The regression checks week filtering, tenant isolation, latest Deli coverage for
both Shop Floor versions, and exactly two roster reads. Frontend tests check a
pending populated list, caught failures/retry, a genuinely empty response, no second
department-triggered load, and direct archived-version fetching. Sabotage restored
per-version reads: the backend failed with four queries instead of two. Disabling
the loading/error UI made both frontend state tests fail. All fixes were restored;
the API and roster-group suites, all 11 frontend tests and production build passed.

Measured against Atlas afterwards: employees 0.184s, selected-week roster request
0.219s (that week has no saved versions), and shop 0.178s. The unfiltered historical
request fell from 3.95s to 1.65s but still transfers 2.9MB; this is not a claim that
every page now loads in 0.22s. Do not hide that denominator or equate API timing with
a browser-render benchmark. Data, credentials and original migration backups remain
unchanged. Product changes are in the Docker-mounted working checkout.

---

## 22. Loading screens must use the page's typography, not the legacy global heading

The user reported another font mismatch after the roster-loading fix. The new
early return used a generic card and `h2` outside `.wr-page`: that bypassed the
roster's Plus Jakarta Sans font and selected the global Inter heading instead.
Loading and error states now reuse `.wr-page`/`.wr-empty`, and the error title
and retry button use existing roster classes. No new fonts, CSS or palette were
added; fetch/error behaviour is unchanged. The regression asserts the roster
font wrapper and existing retry classes and rejects the generic loading heading.
Both state tests failed before the styling change, then passed after it. Keep
transient states inside the same page theme as loaded content.

---

## 23. Launch safeguards must hold at authentication and upload boundaries

The user authorised four fixes after the launch review: authentication rate limits,
safe Google linking, removing Emergent scripts/analytics, and bounded upload reads.
Diagnostics found no rate limiter; Google sign-in matched email and overwrote
`google_sub`, including its concurrent-signup fallback; public HTML loaded Emergent
and initialised PostHog against its endpoint; both roster and contact uploads read
the entire file before checking size. Google clock tolerance and Stripe billing
were deliberately outside this requested patch.

Authentication now uses shared atomic MongoDB fixed-window counters, hashed client
addresses, expiring indexes, HTTP 429 with Retry-After, and fail-closed database
errors. Never substitute per-process counters that reset with workers/restarts.
Deployment must validate the trusted proxy/client address; arbitrary forwarded
headers must not become a bypass. Shared office IPs share limits, and application
limits do not replace ingress DDoS/body-size/timeout controls.

Google sign-in looks up the verified stable subject first. A conflicting subject
cannot replace an existing link; unlinked local accounts may link automatically
only when Google is authoritative for the email (Gmail or Workspace). Other existing
accounts use password sign-in. The signup-race fallback applies the same checks,
and linking uses compare-and-set plus a unique partial subject index. Do not delete
accounts to make an index build over conflicting historical identities.

Roster/contact handlers read only their existing size allowance plus one byte and
return 413 before parsing oversized input. Multipart disk spooling and compressed
spreadsheet expansion still need separate deployment protection. Emergent scripting,
analytics and its error-suppression hook were removed; existing fonts/styles remain.

Twenty focused backend security regressions passed. Disabling limits, bypassing
link validation and restoring unbounded reads only inside an isolated test process
made all nine targeted negative controls fail. The wider API/security run passed
203 tests before three additional focused concurrency/index tests were added (those
also passed). The frontend script-removal regression passed. The full frontend run
found three existing RosterLoading failures; strict CI compilation stopped on the
existing RosterView useEffect/load dependency warning. A normal production build
passed with that warning. Neither page was changed by this patch. Do not report
the whole application green or launch-ready.

The complete backend suite subsequently passed (937 passed, one existing expected
failure). The original committed HTML also failed the script-removal guard, while
the generated production HTML passed it. No code was committed or pushed.

---

## 24. Restore lost loading safeguards without undoing newer approval behaviour

Step one of the launch preparation was to fix three RosterLoading test failures
and the Google timestamp rejection. Git history identified commit `5b542ad` as
removing the previously working load/error state, selected-week query, direct
archived-version read and stale-response guard from `9c51bd3`. Restore only those
parts, not the whole page: the newer approved-only export/print behaviour remains.
The original three tests failed before restoration and passed afterwards. Two new
tests also verify that older successful or failed requests cannot replace a newer
week. Loading and retry reuse the existing roster typography and theme.

Google's token was one second ahead of backend time, and the verifier defaulted
to zero skew. The shared verifier now passes a bounded five-second tolerance;
this also allows five seconds past expiry, so never describe it as an unlimited
clock workaround. Tests use genuinely signed RSA tokens, Google's real verifier
and local certificates: one/five seconds pass, six/sixty seconds in the future
or past expiry fail, and bad audiences, issuers, signatures and unverified email
remain rejected. Disabling tolerance only in an isolated process made the one-
and five-second tests fail, then the unchanged on-disk source passed.

The issuer regression exposed another boundary issue: GoogleAuthError was not
caught by the old ValueError-only handler. It now becomes the app's credential
error; transport failures instead become temporary unavailability. Raw library
timestamps/provider details no longer reach sign-in errors. Do not relax signature
checks or tell a customer that restarting their browser fixes backend clock skew.

All 14 frontend tests and the strict CI production build passed without the previous
hook-dependency warning. Google/launch-security tests passed with external services
disabled and a fake database; no live Google account login or production proxy
verification was performed. Billing and deployment are still separate next steps.

---

## 25. CI must test the real app, not hide imports that stop its tests loading

After step one's fixes were merged, PR #31 added an `@/styles/roster-weeknav.css`
import. The stylesheet existed and the production build worked, but Jest could
not resolve that alias and the roster-loading suite stopped at collection. CRACO
configured the alias only for Webpack. Its Jest configuration now resolves the
same `@/` root, preserving CRA's existing module mappings and stylesheet handling.
Do not mask this with a virtual CSS mock: NotificationsDrawer uses the same alias
and another page would simply hit the problem again.

The user authorised CI before the Railway-first deployment. The workflow runs two
independent checks on main-targeting PRs, main pushes and manual runs: full backend
tests and frontend tests plus strict production compilation. It uses the existing
Python 3.11/Node 20 runtimes, frozen frontend lockfile, cached dependency downloads,
read-only permissions, commit-pinned Actions, no persisted checkout credentials,
cancellation of superseded runs and bounded job duration. No deployment credentials
or automation was added; initial production releases remain manual.

Fresh installations also need JWT's cryptography extra and Google auth's requests
extra. Both are now explicit requirements; the existing signed-token regressions
must not depend on whichever libraries happen to remain in a developer's Docker
image. CI uses test-only environment values and the existing MongoDB mock fixtures,
never Atlas or live API keys. No MongoDB service is needed just to run these tests.

The alias regression failed before the shared mapping and all 14 frontend tests
passed afterwards; strict compilation also passed. Workflow YAML was parsed and
asserted to contain the intended triggers, two checks, pinned actions, read-only
permissions, test/build commands and no secret references. GitHub-hosted execution
and required-check enforcement are not claimed: after the first successful PR run,
the existing main ruleset must explicitly require both checks. Keep all pre-existing
branch protections and do not bypass checks merely to meet a launch date.

The complete backend run passed: 951 passed, one skipped and one existing expected
failure in 96 seconds. Updated dependency extras also passed pip's no-install
resolution check. These are local Docker results, not a claim that GitHub Actions
has already run or that production deployments are gated.

## 26. Empty supervisory selections do not require closing cover

The staging shop had only Night Shift staff and no supervisory role selected,
but approval demanded a manager at 23:00 on every day. Both the solver and
compliance treated the presence of supervisory_roles (even []) as a closing
requirement. The first fix wrongly made all closing requirements depend on AI
Rules, contradicting the user's intended Supervisory switch. The user clarified:
selecting ANY supervisory role requires one of those roles at every close;
selecting NONE must not create that requirement. Both solver and compliance now
test the list's contents rather than the field's presence. Do not redesign a
documented product setting while fixing its empty-list bug. Explicit AI closing
rules remain an independent requirement through closing_supervisor_rules and report
missing cover, including when no qualifying role exists; 24-hour exemptions
and learned soft supervisory targets are unchanged. Shop Settings no longer
claims this rule is universal or that supervisory selections are not saved, and
explains the selected-versus-empty behaviour instead.

The page also said ready to approve while its approval dialog listed breaches.
Needs attention omitted the live audit's breaches. It now displays those same
breaches and explains the override boundary. A missing/pending audit cannot
produce an all-clear, and a previous roster's audit cannot replace a newer one.
Existing edits remain visible in their separate historical panel; no roster,
role, or stored warning is deleted. Tests cover empty/populated role selections,
explicit missing/covered closes, scheduler behaviour, hard/overridable warnings,
and an unavailable audit. Changes must reach both backend and frontend before
the deployed site can be claimed fixed.

Verification: all 18 frontend tests passed using existing dependencies from the
Desktop checkout, while testing the working C:/Users/anees/Roster source. The full
backend run had no assertion failures and one Windows temporary-directory setup
error; that test passed when rerun with a fresh task-specific directory alongside
all 29 focused closing/compliance tests. One existing expected failure remains.
After the user's clarification, the corrected selected-versus-empty behaviour
passed the full backend suite: 961 passed, one existing expected failure. All 19
frontend tests passed. Removing a role now removes its supervisory selection too;
loading/saving settings excludes supervisory roles no longer on the ladder, so a
deleted role cannot remain as a hidden closing requirement. The regression saves
settings after removing the final selected role and checks supervisory_roles=[].
No production build, remote deployment, or live account test was performed here.

## 27. Merge the shared roles table without losing the supervisory fix

Main's PR #34 extracted RolesTable for both settings and first-run setup, while
ci-launch-checks fixed the old inline tables. Their two Onboarding conflicts must
keep the shared component, not restore duplicated markup or accept both sides.
The corrected selected-versus-empty explanation belongs in RolesTable now.
Preserve hydration filtering, saved selections, removal cleanup, and the live
approval-breach panel. A wizard regression toggles the shared supervisory switch
off and confirms the next save sends an empty list. Merge main into the published
branch without rebasing or force-pushing; do not push or deploy for the user.

Merged-source verification: all 20 frontend tests and 205 backend tests for
compliance, low-history scheduling, learned slots and contract pay passed. The
production build and full merged backend suite were not rerun; GitHub CI must
finish before merging the updated PR. No remote writes or deployments performed.

## 28. Fix diagnostic privacy at the output, not in the scheduling inputs

PR #37's logging autofix inserted a top-level helper in the middle of the async
staff-email importer. Its remaining body, including an await, ended up inside
the synchronous helper and the script could not compile. Masking two diagnostic
lines also left names exposed in other staff tables, lookup errors and free-text
notes. Repair the importer and remove identities from these output paths without
changing the records used for matching or solving.

diagnose.py now uses report-local Employee labels consistently; who_owns.py
reports the selected employee without echoing their name or listing other staff.
set_emails.py reports CSV line numbers and reasons instead of names and addresses.
It still defaults to a dry run, rejects ambiguous matches and shared addresses,
and requires --replace before overwriting an existing address. Diagnostic reports
retain scheduling details and are not a guarantee of complete anonymisation.

The user explicitly chose to restore the generic login error. Unknown addresses
and wrong passwords return the same 401 response, and the frontend no longer
renders the old email_not_found message. Successful sign-in and account
restoration are unchanged; the deletion regression expects the generic error too.

Regression evidence: the new CLI tests initially had 11 failures, including the
syntax error and identity leaks; all 13 passed after the fix. Reintroducing the
raw employee name in an isolated, in-memory mutation made its privacy test fail,
without changing a source file. The updated login tests had four failures before
the backend response was repaired. Final verification passed 1,221 backend tests
with one existing expected failure, and all 22 frontend tests. Tests used mock
data, not live Atlas records. Production build and GitHub CodeQL were not run
locally; remote required checks and review must finish before merging. The
account-deletion loop only runs while the backend is awake; hosting was not
changed as part of these fixes.

## 29. Follow the scanner path beyond names and emails

After 754f826, PR #37 still had two CodeQL findings in diagnose.py. The user's
expanded paths traced employee role text into the staff table and raw
preferred_days_off entries into the warning line. Names and email checks alone
did not cover those outputs. Do not dismiss a remaining alert or claim the
remote check passed on the strength of unit tests.

The report now gives equal roles equal report-local Role labels, without
printing role text. Preferred-day output is drawn from the scheduler's fixed
DAYS list, with stored preferences used only for membership checks. Warning
checks use those same canonical days. Employee records, role-based scheduling
and stored preferences are untouched. This is an output change, not a change
to what the manager configured or to the solver's rules.

A regression seeds distinct/shared private role strings and a malformed legacy
preference/shift, checks that neither string is printed, and preserves normal
Monday/Wednesday warnings and the stored inputs. It failed before the fix.
All 14 CLI privacy tests now pass. Independently reintroducing either raw role
output or the raw preference warning in memory made the regression fail again;
no source files were changed by those negative controls. The full backend and
frontend suites were not rerun for this diagnostic-only follow-up. GitHub
CodeQL must rerun after a future push; it was not run or suppressed locally.

## 30. Dashboard usability: verify the geometry, not the audit's guesses

The user asked to implement six usability suggestions without redesigning the
app. A browser fixture rendering the real Dashboard and stylesheet reproduced
inline version/approval text spilling across numeric columns. The column edges
themselves already matched exactly. Normal activity entries did not overlap,
but an unbroken long entry escaped its 515px column to 2704px. At a 1024px
viewport, the sidebar and numeric tracks left the roster title zero width.

Roster title/subtitle are now separate blocks, long titles remain readable by
wrapping, and the dashboard stacks its columns below 1280px. Activity text and
timestamp occupy separate grid rows with natural height and long-word wrapping.
Approved is plain status text, not another outlined control. Existing primary,
secondary and text actions are retained rather than inventing a new button system;
the unused dashboard danger-button style and custom reset-dialog styles are gone.

Reset moved away from Generate into collapsed Advanced shop actions. It reuses
ConfirmDialog, still requires exact RESET, blocks duplicate submissions, keeps
the dialog open on request failure and reloads data after success. The warning
also mentions the shop-hours/setup reset. ConfirmDialog accepts an optional
disabled-confirm flag (default false for existing callers) and restores focus
to the connected opener. Radix supplies modal focus containment and Escape.
No endpoint, data model, scheduler, live account or database was changed.

Verification: all 25 frontend tests pass, including three new dashboard tests;
CSS variable checks pass (112 definitions), and git diff --check is clean.
Each new regression was independently made to fail by an in-memory mutation:
removing confirmation disabling, removing focus restoration, or misrouting a
roster activity entry. Source files were never altered by these sabotages.
Browser layout assertions pass at 320, 375, 768, 1024, 1280, 1440 and 1920px,
including long titles/messages, equal header/row column edges and no overflow.
Keyboard checks confirm Cancel receives focus, Tab stays in the dialog, RESET
enables confirmation, and Escape restores focus to reset. No console errors.
The browser used mocked API responses, never the local Docker backend (which
can point to real Atlas data). Full production build, backend suite and live
staging checks were not run. No commit, push or deployment was performed.

## 31. Keep the getting-started checklist when redesigning the dashboard

The user reported that Review steps now opened Shop Settings instead of expanding
the ordered onboarding checklist. Imported staff's missing pay/age and employment
type reminders had vanished too. Git history still contained GettingStarted, and
/setup-status still returned all seven steps, their explanations, completion,
actions and named `who` records. The dashboard redesign retained only its summary
and replaced the expansion with a generic /onboarding link. The data had not gone.

Restore the workflow, not a second definition of readiness. The dashboard renders
the server's ordered steps and live progress, expands unfinished setup by default,
and keeps completed setup reachable through Review steps. Hide steps collapses it.
The next required step is labelled Start here; optional fixed shifts/leave remain
visible but do not enter the required count or displace the next required task.
The final unfinished step offers Try generating a roster. An unavailable checklist
has a visible retry instead of disappearing silently.

Named reminders open that employee's existing edit form, focusing hourly pay,
contract pay or employment type as appropriate. Add people opens the new-person
form. The relevant roster group is selected before navigating to somebody outside
the current group, using the existing group-change event. A deep link is consumed
once so closing or saving does not reopen the editor. The shop setup link focuses
the name field in either the initial wizard or the existing settings screen.
No automatic saves, completion flags, scheduler changes or database migration.

Verification: all 37 frontend tests pass, including 12 new onboarding cases; all
12 existing backend TestSetupStatus tests pass. Removing checklist rendering,
employee deep-link handling and name focusing in an isolated process made all
12 new cases fail while the prior 25 still passed. No source files were changed
by that sabotage. CSS variable checks and git diff --check pass. Real React
pages with mocked API responses passed browser checks for expanding completed
setup, the named hourly-pay and employment forms, shop-name focus, and adding a
person. All seven steps fit without overlap/overflow at 320, 375, 768 and 1440px.
There were no console errors after the isolated preview was configured correctly.
The preview initially omitted CRA's environment substitution; correcting that
fixture required no app change. No real account/data was used. Full production
build, full backend suite and live staging/production were not tested. No commit,
push or deployment was performed for this follow-up.

## 32. Keep the roster-group storage contract when addressing CodeQL

PR #39's CodeQL alert traced employee.departments[0] into localStorage in the
onboarding review link. The attached autofix suggested storing the department's
numeric index instead. Do not apply that suggestion in isolation: AppLayout and
the API interceptor read this key as a group NAME, sent unchanged in the
X-Roster-Group header. A number would silently select the wrong workspace.

The review link now selects its stored value from shop.departments, using
employee memberships only to find a matching configured group. It keeps the
current group when already valid, ignores unconfigured membership strings,
finds a configured alternative after an invalid membership, and does not switch
when group configuration or employee memberships are absent. Existing navigation
and the group-change event remain unchanged. No alert suppression or encryption
workaround was added, and the storage/header format is unchanged.

The expanded regression had three failures before the fix. All 42 frontend
tests pass afterwards. Bypassing the configured-group selection and no-switch
guard in memory made all six group cases fail; no source file was changed by
the sabotage. git diff --check passes. Browser/live-site checks, a production
build and the backend suite were not rerun for this frontend-only follow-up.
GitHub CodeQL was not run locally: it must rescan after the user's push before
this alert can be claimed resolved. Do not dismiss it based on unit tests.

## 33. A selected photo-import week wins over an AI date

On staging, the user selected 26 October 2026 for a roster photo, but the preview
showed 20 January 2025. The frontend sent week_start correctly; the backend only
used it for undated weeks and accepted the model's guessed date first. The crop
was initially misread by the assistant as eight shifts. Reopening the original
image established that FIVE is correct: Megan works Tuesday to Thursday, John
Wednesday and Thursday; the other nine cells are OFF or holiday/bank holiday.
The earlier preview wrongly reported those nine cells as unreadable. An earlier
larger image also failed with a raw JSON comma error; its exact cause was not
established because the raw staging model response was not available.

For one image or one-page PDF, an explicitly selected week now takes priority
before the OCR date is interpreted, and is normalised to Monday. Dated workbook,
CSV and multi-page PDF weeks keep their dates; the existing fallback still dates
undated weeks. Invalid selected dates fail before an API call. The field's helper
text and endpoint description explain that distinction.

Image reading now uses the existing Anthropic structured-output mechanism with
a Pydantic roster schema, validates the returned JSON locally, and allows 8192
output tokens instead of 4096. The shared completion helper refuses truncated or
refused structured responses rather than treating them as finished data. The OCR
prompt asks for every row/day, normalised times without bracketed hour totals,
and no guessed month or year. Existing absence parsing handles OFF/bank-holiday
notes, and missing working times become unreadable cells rather than vanishing.
Nothing invents missing shifts or removes the human review step. A bad PDF page
does not discard successfully read pages. No database migration is needed.

Before the fix, the initial regression run had 11 failures and 3 preservation
cases passed. The initial focused importer/rule-parser run passed all 112 cases
afterwards. Regression coverage includes preview through commit with mocked
shifts on the selected week, exact shift times, absence handling, invalid response
shapes, truncation, bad selected dates, and preservation of dated multi-week files.
Further checks cover undated photos and partial PDF failures. These are mocked
provider responses, not proof of live model accuracy. The fixture was corrected
to the original image's five shifts and nine absences after the assistant's
miscount was discovered; the application logic did not need another change.
The full backend run passed 1236 tests with one existing expected failure. Three
additional cases were added after that run started; the complete image-import
file then passed all 17 tests separately. git diff --check passes. The frontend
change is helper text only; no production build or browser test was run. No keys
were read, no external model calls made, and no commit, push or deploy was
performed during that implementation pass. A subsequent user screenshot shows
the selected date 2026-10-26, five shifts and no unreadable-cell warning: those
aspects now match the source image. Individual extracted times are not visible
in that screenshot and still require checking.

## 34. Double-booking is an interval, not a weekday or a calendar week

A shared employee could receive Deli Monday 22:00-06:00 and Shop Floor
Tuesday 00:00-08:00. The solver skipped actual overlaps in its rest check,
assuming another guard handled them. Approval caught that same-week overlap,
but missed the previous Sunday's night because external commitments only
loaded the exact week. Both failures were reproduced with mock shop records.

Commitments now retain their calendar offset and include relevant neighbouring
weeks. One interval helper is shared by generation, validation, approval and
sick-cover checks. Adjacent weeks constrain overlap/rest but do not consume the
current week's hours, days or contract balance, and never count as coverage.
Safety lookups stream all versions so a page of newer drafts cannot hide an
older group's commitment. The mock ignores to_list length, so the many-version
regression explicitly models Motor's real page limit.

The grid and print sheet place overnight continuations in the actual affected
day, not the same-named weekday of the wrong week. A continuation does not
prevent opening the editor for a later shift; the server checks its actual
times. Genuine overlaps remain non-overridable, including password approval
and sick replacement. No existing rosters are rewritten or deleted.

Tests compute future Mondays at runtime, include a date fifty years ahead,
both week boundaries, manual refusals, non-overlaps, shared weekly accounting,
tenant isolation, version counts, sick cover and actual grid/print rendering.
In-memory removal of either backend safeguard made its regression fail;
removing the display projection made all five display regressions fail.
See docs/CROSS_GROUP_OVERNIGHT_TDD.md for commands, results and verification
limits. Existing image-import edits are preserved separately. Nothing is pushed
or deployed automatically.

## 35. A local check must fail honestly when hosted CI cannot run

GitHub's screenshot reported that the job never started because the account
was locked for a billing issue. That is not a failing code test. The user
authorised one free local command before pushing, not a billing change,
repository migration, disabled required checks or automatic push.

`check-local.ps1` uses the existing Docker Compose backend/frontend containers
and their installed dependencies. It runs the full isolated backend suite,
the existing CSS and leave-display checks, frontend tests without watch mode,
then a strict CI production build. Backend credentials/integration overrides
are test-only process variables; no `.env` or app configuration is changed.
It stops on the first failed stage, returns 1 on failure and 0 only after the
whole check passes. It installs no hook and never pushes or deploys.

The standard-library runner tests fake Docker in a child PowerShell process.
They prove backend failure skips the frontend, frontend failure never reports
success, and success requires both invocations using the absolute Compose path
even when launched outside the checkout. All three pass. The real command
also passed in C:/Users/anees/Roster: 1,313 backend tests passed, one skipped,
one expected failure; all 48 frontend tests passed, CSS variables and all 19
leave-display cases passed, and strict production compilation succeeded.
The skipped/expected-failure cases are not claimed as passes. Existing import
fixture edits were preserved. This does not run CodeQL, clear a billing hold,
satisfy GitHub's required checks or verify a live deployment. Rebuild local
containers after dependency changes before relying on their installed tools.

## 36. Password-encrypted Excel needs recovery instructions, not a ZIP error

A client reported a spreadsheet-format error. Render logs showed three Excel
open failures on 23 October, all ending in `BadZipFile: File is not a zip file`
inside openpyxl, before any roster rows were parsed. The original client file
was not available; password encryption was suggested by the user, not proven
from that generic exception alone. Unrelated layout limitations must not be
presented as this failure's cause.

The user authorised an upload notification. `_read_spreadsheet` now uses
olefile to inspect actual compound-document directory entries and recognises
the `EncryptionInfo` and `EncryptedPackage` streams of encrypted OOXML. The
existing UnsupportedFile response and frontend error toast explain that the
file is password-protected and ask for a copy saved without password protection.
No password is requested, stored or decrypted by the app. Ordinary workbooks
and files that restrict sheet/workbook editing remain readable. Corrupt files
and containers lacking either encryption stream are not called encrypted.
No new dialog or application API was needed. Rebuild/redeploy the backend to
install the one declared format-reader dependency; nothing deploys automatically.

The fixture is a genuine encrypted workbook containing fictional data only.
It was generated once with a temporary encryption tool, and decryption was
verified to return the original workbook bytes. That generator was removed
from the local container and is not a runtime or test dependency. Before the
fix, four encrypted-upload cases failed and seven preservation cases passed.
Afterwards, all 97 focused import cases and both upload-page tests passed.
Weakening detection to label any OLE container encrypted, in memory only,
made both missing-stream regressions fail. Tests also prove failed uploads
create no imports, history, employees or rosters, and the UI can retry with an
unlocked copy. The client's original workbook and live deployment remain untested.

The complete local check then passed: 1,324 backend tests passed, one skipped,
one existing expected failure; all 50 frontend tests, CSS checks, all 19 leave
display cases and the strict production build passed. No commit, push or
deployment was performed. Prior local-check and image-import edits are preserved.

## 37. Post-upload review is part of the import design, not a legacy exception

The redesigned import landing page still opened an old review screen: tiny
9-11px metadata, truncated names and roles, legacy glass panels and cyan totals.
The user asked for readable light and dark themes while keeping the encrypted
Excel notification as the first separate change.

The review now uses the existing import font, spacing and shared theme tokens.
File totals have separate Weeks/Shifts/People figures; the confirmation area
reports only selected weeks and shifts. Names, roles and sheet names wrap.
All per-week warnings are available in native expandable details outside the
checkbox label, so opening a warning does not select a week. Spreadsheet source
counts say worksheets; image/PDF counts say pages. Selects have visible labels,
and busy controls are disabled. Selection, staff mapping, past-staff handling and
the commit payload are preserved. No new dependency or API was introduced.

Panels stack on narrow screens. The confirmation footer follows the content;
a sticky version covered mobile rows during review and was removed. Scrollable
lists remain keyboard focusable. Styles are scoped to this review and reuse
the actual app palette rather than an outdated design reference.

All 55 frontend tests across ten suites passed, together with the CSS-variable
check, all 19 leave-display cases and the strict production build. After the
final CSS-only footer adjustment, the seven import tests, CSS check and strict
build passed again. Two in-memory negative controls independently removed the
theme wrapper and empty-selection guard; each failed its intended assertion.

Browser checks used the actual React page, layout and stylesheet with mocked
APIs and fictional data: 30 weeks, 2,106 shifts and 31 people. Both themes were
checked at 320, 375, 768, 1024, 1280, 1440 and 1920px. Checked text was at least
13px, sampled contrast was at least 5.25:1 in light and 9.96:1 in dark, tested
names/counts did not clip and the page did not overflow horizontally. Primary
buttons and selects met 44px height. Real browser interactions checked warning
expansion, selection totals, past-staff mapping and the enabled import action;
no commit request or live backend call was made. No browser console errors
were reported. Screenshots are under the ignored local browse report folder.

The password-encrypted Excel change and previous unrelated working edits are
preserved. Nothing was committed, pushed or deployed. Live client imports and
the original client workbook were not tested by this design verification.

The user then caught a remaining role problem and explicitly kept it within
Change 2. Employee options were showing roster-group memberships (often all
"Shop Floor") rather than job titles. Separately, `_map_role` fabricated the
bottom role when a file had no title. Both paths are now corrected: employee
choices show the actual group-specific job title, memberships are labelled
separately, source titles are labelled Role in file, and a missing source title
says No role in file. Blank imported titles now stay blank, including the
restore path that shares the resolver. No existing staff records are migrated.

The upload supplies the effective group's configured role options. New staff
and new group memberships have a role selector; exact/configured alias matches
can be preselected, while unfamiliar titles require a choice (including No
role) before the UI enables import. An existing member keeps their saved role
even when the file differs. The reviewed `role_map` is validated against the
group's current settings before any employee or history writes; employee IDs
are checked within the tenant too. Explicit No role remains distinct from an
omitted role choice, especially when adding a group membership. Legacy API
callers omitting role_map retain the existing verbatim-title behavior for
unrecognised titles; the redesigned review requires their resolution. No
guessed abbreviation dictionary or automatic retitling of existing staff was
added. Deploy the backend and frontend together for these role choices.

Nine new backend regressions cover missing titles, configured aliases,
reviewed titles, blank choices, invalid choices/retry, existing roles,
cross-group roles and tenant boundaries. The failing-before run demonstrated
the missing-role fallback and ignored selections; a multi-group test fixture
also needed to submit its group explicitly and was corrected. Four new UI
regressions cover true job-title labels, absent titles, unknown-title
resolution, existing matches and the new-group commit payload.

The complete local check passed after this correction: 1,333 backend tests
passed, one skipped and one existing expected failure; all 59 frontend tests,
CSS variables, all 19 leave-display cases and the strict production build
passed. The actual UI was checked again with fictional known, unknown and
missing titles in both themes at seven widths from 320 to 1920px. All checks
passed (minimum sampled contrast 5.25:1 light and 9.96:1 dark). Browser actions
proved the unresolved role blocks import and choosing a configured role
enables it; only the mocked upload was requested, with no console errors.
Additional previews use the roles- filename prefix in the local report.
Change 1 remains intact. Nothing was committed, pushed or deployed; the live
client workbook and live employee data were not changed or tested.

The user next reported the AI availability warning and the lost visible
acknowledgement of a selected week. Read-only checks against the local running
backend found no Anthropic key in either its environment or mounted .env;
/api/health reported llm=false and /imports/capabilities reported image=false,
pdf=false, spreadsheet=true and csv=true. Only key-present booleans were
printed, never credentials. The capability warning already exists at HEAD;
neither the AI requirement nor environment configuration was changed by
Change 2. A supplied date cannot replace AI reading the image contents.

The date path was intact: the upload still submits week_start, photos and
one-page PDFs give it priority, undated file weeks use it as a fallback, and
dated spreadsheet/multi-week entries keep their own dates. But the redesigned
review had collapsed all warnings, hiding the acknowledgement. That UI change
was a regression. Review warning details now open by default, restoring
visibility without changing the parser or date-assignment rules. A new UI
regression sets the actual date input, checks multipart week_start, verifies
the acknowledgement is visible and checks the selected week in the commit
payload. It failed before the one-line visibility fix and passes afterwards.
All 60 frontend tests, the CSS check and strict production build passed.
Targeted backend date, capability and encrypted-upload regressions also passed.
No credential was changed, no paid AI call was made and no deployment was
performed.

Customer-facing import copy must describe availability, not configuration.
The user explicitly rejected exposing API-key names, .env paths and package
installation instructions in the product UI. The import page now lists only
available and unavailable formats, independently of technical reasons an older
backend might return. File-picker refusals and unavailable-upload responses
use the same customer language. Backend capability and unavailable-reader
responses also use customer copy; diagnostic details remain in server logs.
Availability flags and the actual supported formats are unchanged.

The date acknowledgement also needs to sit outside the scrolling week list.
A preview-only flag records whether each parsed week's date was actually
assigned from the manager's selection. It is not persisted in roster history
and does not alter date assignment. The upload exposes that provenance only
when a date was supplied, and the review shows a prominent notice below the
file totals: selected date used, selected date not used because file dates
already exist, or a mixture of assigned and retained dates. This avoids both
hiding the warning and falsely saying a dated workbook was force-redated.
Existing per-week warnings remain open by default.

Before the fixes, four new/extended UI cases and five backend cases failed
on the missing notice/provenance and exposed setup text. The focused import
checks passed afterwards. Additional cases protect a partially available
format list and a 503 from an older backend. Browser checks with fictional
data confirmed no configuration instructions in visible text and the date
notice above the week list in both themes at 320, 375, 1440 and 1920px.
Checked contrast remained at least 5.25:1 light and 9.96:1 dark, with no page
overflow or console errors. Only a mocked preview upload was sent. Screenshots
use customer-formats and date-notice prefixes in the local browse report.
No credentials, real client records or date-assignment rules were changed.

The full local check passed: 1,337 backend tests passed, one skipped and one
existing expected failure; all 65 frontend tests, CSS variables, 19 leave-run
cases and the strict production build passed. No commit, push or deployment
was performed. A fresh upload is required for an already-open review to receive
the new date-provenance response. Live client workbooks remain untested.

## 38. Light is the default; a saved theme is a preference, not a login reset

The user requested light for a login with no prior choice, with dark retained
after sign-out/sign-in once chosen. The existing browser-local roster_theme
preference already survives logout. Startup and AppLayout independently fell
back to dark, so both defaults now use light unless the stored choice is dark.
Existing dark preferences are preserved. No backend setting, profile field,
dependency, authentication behaviour or palette was added or changed.

Seven regressions execute the real startup entry and the real AuthProvider /
AppLayout with mocked APIs. They cover startup with no/light/dark preference,
first password and Google sign-ins, choosing dark, logout, either sign-in
method, app remount with session refresh, and returning to light. Before the
fix, the three default-light cases failed and the four preference-preservation
cases passed. The test router is mocked because the CRA Jest resolver does not
resolve this installed router package's exports; auth and theme state are real.

All 72 frontend tests across twelve suites, CSS variables, all 19 leave-display
cases and the strict production build passed. The choice remains local to the
browser, as before; cross-device preference sync was not requested or added.
The backend suite was not repeated for this frontend-only change. Changes 1
and 2 and unrelated existing edits are preserved. Nothing was committed,
pushed or deployed; no live account was used for the theme tests.

## 39. A first Google signup must choose a Roster password before an account exists

The user requires new Google signups to create a password before entering the
app. Existing accounts retain their sign-in behaviour, including legacy
Google-only accounts; no migration or forced password reset was requested.
Work starts from merged main (edc53ab) on codex/google-signup-password.

The existing Google endpoint now returns password_required and the verified
email for a new identity when no password was submitted. It creates no user,
shop or app token at this point. Login shows the existing sign-in frame with
password/confirmation and the normal business terms control. Submitting sends
the Google credential again with the chosen password; Google verification runs
again, and only then are the user, bcrypt hash, shop and app session created.
The new field follows the existing eight-character minimum and rejects input
that exceeds bcrypt's 72-byte bound, including multibyte text.

This avoids provisional accounts, special JWT types, backend session gates or
new endpoints. A refresh/cancel discards the in-memory credential and form;
expired Google verification can be restarted with Back to sign in. Credentials
and plaintext passwords are not saved in browser storage. The app token is
saved only after signup succeeds. An existing account found during either
step uses the existing safe linking rules and its password is never replaced
by the new request. Database uniqueness and concurrent-signup handling remain
in place. The requested return path remains the existing safe same-origin path.

Nine new backend cases cover no partial writes/access before password setup,
both later login methods, invalid/overlong passwords, re-verification after
expiry, existing password preservation and an account appearing between steps.
Before the fix eight cases failed and the existing-password preservation case
passed. Legacy Google-only deletion fixtures now explicitly seed pre-existing
accounts so those protections stay tested without creating new passwordless
users through the API. Linking/takeover regressions still exercise the real
new-account insert path by supplying a password.

Five new login tests cover setup-before-navigation, terms/length/confirmation,
pending submission and return path, existing accounts, error recovery and
cancellation. A real AuthProvider regression proves the setup response leaves
the user signed out with no app token, while completion stores only that token.
The full local command passed: 1,346 backend cases, one skipped and one existing
expected failure; all 78 frontend tests, CSS variables, all 19 leave-display
cases and the strict production build passed.

The actual Login, AuthProvider, password form and stylesheet were checked in
the browser with fictional Google verification and mocked APIs. At 320, 375,
768 and 1440px the page did not overflow; both password fields were labelled,
50px high and the first was focused. Browser interactions checked mismatch,
completion, existing sign-in, expired verification/fresh retry, cancel and
refresh. No plaintext password or Google credential reached browser storage.
After clearing old documentation-page CSP warnings, the fixture run reported
no console errors. Screenshots and details are in the ignored local browse
report folder for 2026-10-28-google-signup-password.

No live Google OAuth, real account, email delivery or production deployment was
tested. The backend and frontend must be released together because the first
Google response can now request password setup instead of returning a token.
No commit, push or deployment was performed for this change.

## 40. Unknown links need a real page, not a silent dashboard redirect

The user requested a custom 404 page. The top-level wildcard in App.js used
to redirect every unknown URL to /. It now renders NotFound outside the
authenticated layout, so both signed-out and signed-in visitors can see what
went wrong without changing the address. Existing valid routes and their
authentication gates are unchanged.

The standalone page uses the existing Roster typography, icons and semantic
theme tokens, with no dependency or theme preference writes. A recovery link
leads signed-in users to the dashboard and signed-out users to sign-in; while
the session loads it leads home. The page has one main heading, keyboard focus
on arrival and a temporary document title that restores on leaving.

Four real-router regressions cover both session states, nested missing URLs,
recovery navigation, title/focus, light/dark preservation, loading and existing
route protection. CRA's Jest resolver needs explicit CommonJS router and
router/dom entries for the installed package exports; only this test uses
those adapters. All 82 frontend tests, CSS token validation and the strict
production build passed.

Gstack checked the real local app at localhost:3000 with no account sign-in or
record changes. Light/dark screenshots were inspected; 320, 375, 768 and
desktop layouts did not overflow, the recovery action was 48px high, and
direct-link refresh, sign-in recovery and browser Back worked. Signed-out
auth/me 401 responses are existing session discovery, not a 404 page error.
The backend suite was not rerun for this frontend-only change. This is a
client-side missing-page view under the existing SPA fallback (HTTP 200),
not a server status-code change. Hosted deep links were not checked.
Work is on codex/custom-404 from merged main 045fc04. No commit, push or
deployment was performed.

## 41. Hourly pay accepts cents, not only half-euro increments

The customer could type 16.15 but Save was refused by native browser step
validation, which offered 16 and 16.5 instead. The shared add/edit employee
rate input used step=0.5. It now uses step=0.01 with the existing required
and non-negative validation preserved. Contracted-hour increments are unchanged.
The save payload and backend float field already support cents, so neither
needed changing and no existing pay records were modified.

A regression enters 16.15 into the real employee form, checks native validity,
clicks Save and asserts the update API receives exactly 16.15. It failed with
the original step mismatch and passed after the one-line fix. All 83 frontend
tests and the strict production build passed. Backend tests and a live browser
save were not repeated for this frontend-only attribute change. Work is on
codex/hourly-rate-cents from merged main 94b6838. No commit, push or deployment
was performed.

## 42. Print only the roster, excluding app controls and extension hosts

The user reported the mobile menu and a yellow Apollo browser-extension widget
over the printed/downloaded grid. Apollo was identified by the user; its code
is not part of this repository. The menu is a sibling of the sidebar, so
hiding aside/nav did not suppress it when narrow print layout rules showed it.

Print CSS now explicitly hides the mobile menu/backdrop, and, when a roster
print sheet exists, suppresses all elements except that sheet, its descendants
and its layout ancestors. This includes extension containers attached directly
to body, inside the app root or inside the page, including iframe/shadow-DOM
widgets via their host. Screen behavior and print behavior on pages without a
roster sheet are preserved. No extension identifiers, scripts or new packages
were added. A print-only white-paper correction replaces the theme-dependent
strong color on wr-page: with backgrounds enabled the light theme had printed
dark behind black table text, despite the existing white-paper comment.

Two regressions apply the real print rules to the actual roster sheet, verify
that menu/overlay hosts (including late insertion) disappear, preserve the
sheet's ancestors/table/content and white background, and keep ordinary pages
printable. Before the fix the overlay/menu case failed and the ordinary-page
case passed. All 85 frontend tests, CSS token validation and the strict build
passed with the pending hourly-pay fix preserved.

Gstack checked a local fixture with the real component/styles and 25 fictional
staff. Simulated fixed, nested, shadow-DOM and iframe extension hosts were
visible on screen and absent in print. PDFs in both themes contained all 25
staff, no app-menu/extension text, A4 landscape layout and the expected one
or two pages. The actual PDF was rendered and visually inspected. Ordinary
pages stayed visible and the mobile menu returned in screen media. No browser
console errors were recorded. Evidence is in the ignored 2026-11-02-clean-print
browse report; no real records, accounts or extension settings were changed.

Actual Apollo was not installed into the test browser. A website cannot promise
to defeat an extension that overrides print rules or injects inside the sheet;
an extension may also overlay the PDF viewer without being embedded in the PDF.
The broad isolation uses modern browser :has support; the explicit menu hiding
does not depend on it. Backend checks were not repeated for this CSS-only fix.
No commit, push or deployment was performed.

## 43. Use the existing Roster wand as the browser tab icon

The browser showed its globe fallback because public/index.html declared no
favicon and public/ contained no icon asset. The existing AuthShell WandMark
path is now reused as a small rounded terracotta SVG favicon, matching the
app brand. index.html links it via PUBLIC_URL so CRA produces the correct
asset URL for the configured deployment base. No new logo, dependency or
theme preference behavior was added.

The strict production build passed; built index.html points to /favicon.svg
and the built SVG parses correctly. Gstack verified the icon link from a
nested local route: HTTP 200, image/svg+xml and successful browser image
decoding. The dev server ignores public-file watch changes in craco, so only
the frontend container was restarted to refresh the HTML template. Backend
and database were untouched. The prior 85-test suite was not repeated for
this static HTML/SVG-only change. The two pending pay/print fixes remain
intact; all three changes are local, uncommitted and undeployed. No new
durable browser learning beyond the public-template restart was needed.

## 44. A cookie banner must describe the storage we actually use

The user requested a cookie banner as change 4, keeping all changes local for
one later push. The current app sets no first-party cookies, stores sign-in
and preferences in browser storage, and has no analytics/advertising tracker
code. The existing Privacy Policy already explains this and discloses Google
fonts/sign-in. A fake Accept all / Reject all control would imply optional
tracking settings that do not exist, so this is an informational notice with
Privacy Policy and Got it; it does not grant consent or alter signup terms.

CookieBanner mounts once above the routes, so it covers public/authenticated
pages, remembers only an acknowledgement in roster_cookie_notice, and leaves
tokens, theme and login behavior alone. Failed storage reads show the notice;
failed writes still allow dismissal until remount. It takes no focus on open.
The existing LegalLink/LegalDialog opens the full policy in place and restores
focus on close. New styles use existing semantic light/dark tokens and the
no-print convention. The Privacy Policy now names this extra preference and
its displayed update date/version have been advanced.

Four component regressions exercise initial display, no session/theme changes,
dismissal/remount persistence, real policy dialog/Escape/focus and blocked
storage. Real App route tests also assert banner presence on public and
authenticated missing paths. All 89 frontend tests, token checks and the
strict production build passed; the previous three changes remain intact.

Gstack checked the actual local app in light/dark at 320, 375, 768 and desktop
widths, with no horizontal overflow. Got it was 44px high and the policy
target 32px high. The policy opened without dismissing the notice; Escape
returned focus. Dismissal survived navigation to login, refresh and a fresh
missing path. Print emulation hid the banner. Local Google sign-in logged its
existing origin-not-allowed/403 error; no Google configuration was changed and
no sign-in or real records were used. Screenshots/report are in the ignored
2026-11-02-cookie-notice browse folder. No new durable browser learning arose.

Backend tests and legal compliance review were not part of this UI change.
No tracking, consent manager or preference categories were added. All four
changes remain uncommitted, unpushed and undeployed on the current branch.

## 45. Replace the notice with consent that actually controls storage and scripts

The user asked for a complete consent solution after learning that section 44
was only an acknowledgement. This supersedes that notice and remains change 4
in the current batch (pay, clean printing, favicon, consent); nothing is to be
committed or pushed until the user finishes the batch.

The audit classified sign-in tokens, login security counters, selected roster
group and the consent decision as required. The roster group must remain: API
requests use it to select the correct group. Optional purposes are separately
remembered preferences, Google fonts and Google sign-in. No analytics,
advertising, dummy toggles or new dependencies were introduced.

cookieConsent.js stores a versioned decision with three explicit booleans and
decision/expiry times for 180 days. Missing, malformed, future-dated, expired
or obsolete choices default to off. The earlier Got it key is removed and
never upgraded to consent. Blocked storage keeps a choice only for the current
visit; a failed write attempts removal of older permission so withdrawal does
not resurrect an older opt-in after reload. Expiry is checked in open tabs
using bounded timers and changes synchronize through storage events.

The initial banner gives Accept all and Reject all equal prominence, plus
Cookie settings. All optional switches start off, with a separate Save choices.
Settings remain available on every route, and Cancel never accepts anything.
Opening settings focuses its heading; saving/cancelling returns focus. The
existing in-place Privacy Policy dialog remains available. Both the banner
and its persistent settings link use no-print. Semantic theme tokens are used.

All theme, fixed-view and report-sort reads/writes use a consent-aware helper.
Without preferences permission they work in memory for the current visit.
Notifications likewise remain in memory and persist only after opting in.
Rejection/expiry clears these optional copies from local/session storage,
including each account's notification prefix, while preserving required and
unrelated keys. Startup clears previously saved optional copies when there is
no valid permission. The dark-theme persistence regressions now explicitly
grant preferences; the first-sign-in default-light case expects no optional
write. Authentication, shop records and selected group behavior are preserved.

Both automatic Google font sources (public HTML and CSS import) were removed.
ConsentServices mounts/removes the font stylesheet after the corresponding
choice. GoogleSignInButton loads no SDK or iframe before its own permission.
After rejection, an explicit Allow Google sign-in button describes the request
and enables only that purpose; signup's existing disabled agreement gate still
applies. Removing a script does not undo executed code, so withdrawing Google
permission reloads any open app tab that has loaded the SDK. A prominent
warning above the actions tells the user to save unfinished work first.
Already-set Google-domain cookies cannot be removed by this site's JavaScript;
the settings and policy say so. The Privacy Policy is now version 2.4, dated
5 November 2026, and describes these purposes, controls and retention.

All 105 frontend tests across 20 suites passed, including real preference and
notification persistence, existing login/signup/routing, storage quota and
blocked-storage failures, defaults/migration/expiry, live-tab expiry and
cross-tab events, selective choices, disabled Google signup, SDK callback and
withdrawal reload. Static checks prevent automatic Google tags from returning.
CSS token validation, all 19 leave-run checks and the strict production build
passed. No backend behavior changed or backend test run was required here.

Gstack verified the actual local app: zero Google resource requests, script
tags or font links before permission and after rejection/refresh; fonts-only
permission loads no SDK; explicit Google permission leaves fonts/preferences
off; withdrawal reload leaves no SDK/font requests. Real tabs synchronized
font grant/rejection. Accept/Reject had equal dimensions/colors. All switches
were unticked initially, focus and policy navigation worked, both themes and
320/375/768/desktop layouts were usable without overflow, and print hid both
controls. The warning and actions fit at 320x640 with a scrollable settings
body. No account sign-in, real records, email, payments or external changes
were made. Evidence is in the ignored 2026-11-05-cookie-consent report.

The official DPC guidance and detailed PDF were read for default-off consent,
equally prominent rejection, purpose-specific choices, withdrawal and asking
again within six months. This is a working implementation for the services
currently in this app, not a legal certification or support for future trackers
automatically. Live Google-account sign-in and other browser engines were not
tested. All four changes remain uncommitted, unpushed and undeployed.

## 46. Account actions belong under one flat sidebar Settings row

First change in the next batch. The user found the persistent bottom-right
Cookie settings control distracting and requested Settings in the left sidebar,
containing Change password, Delete account, Sign out and Cookie settings.
He reviewed a visual proposal before authorizing implementation. He rejected
the padded, rounded trigger in both themes: Settings must look like an ordinary
navigation row, not a boxed button. Account details and the theme switch stay.

AppLayout now uses the installed dropdown-menu component with a flat nv-item
trigger. Its menu has those four actions in the requested order, a red deletion
label, keyboard navigation, Escape and outside dismissal, and no-print styling.
The existing password/deletion dialogs and sign-out handler are reused unchanged.
The menu is positioned above the account block so it does not obscure the name
or theme switch, and its position is measured when opened rather than assuming
one footer height. Viewport collision handling remains with the dropdown.

CookieConsentProvider keeps the existing consent controls global. AppLayout
registers its Settings trigger while mounted, suppressing only the duplicate
floating link. Selecting Cookie settings opens the real panel with its saved
choices. Saving or cancelling returns focus to Settings. Public routes and the
404 page retain a fallback cookie control because they have no sidebar.
The initial unanswered/expired consent banner still appears. No consent rules,
storage categories, expiry or account backend behavior changed.

The regression caught a real focus race: the dropdown's close auto-focus stole
focus back after the consent heading received it. Only the cookie action now
suppresses that automatic return; ordinary dismissal still restores the trigger.
Tests wait for the existing animation-frame focus restoration before opening
another menu. New checks cover the four entries, dialog dispatch without API
writes, Escape focus, cookie reopening/rejection/focus, first-visit consent,
sign-out fallback and the existing theme persistence flow.

Browser evidence uses the actual dev bundle with fictional API responses in an
ignored local fixture. Desktop light/dark and 320px mobile fit without horizontal
overflow; at 320x640 the menu bottom was 461 and account top 469. The trigger has
zero border/radius and a transparent resting background. Cookie controls receive
focus and return it correctly, the existing confirmation forms open without
submission, and sign-out restores the public cookie link. No real account,
password, staff or roster was changed. The fixture initially hit a cross-origin
script policy and was corrected to serve the copied bundle on the same origin.
The browser screenshot optimizer lacked its Windows sharp module, but raw PNGs
were saved and visually inspected. These are tool/fixture limits, not app changes.

All 110 frontend tests, CSS variable checks, 19 leave-run checks and the production
build passed. Evidence is in the ignored 2026-11-06-settings browse folder.
Backend tests were not rerun for this frontend-only change. Keep the change
uncommitted until the user finishes the new batch; do not push or deploy it.

## 47. Collect age groups instead of exact employee ages

The user asked to minimise employee data. The Add and Edit employee forms now
require a choice of Under 16, 16–17, or 18 or over. The employee CSV and new
scheduling evidence use the age group. Managers update it when staff move
into another group.

New imports and restored records without age information stay unconfirmed.
Legacy imports still carrying the unreviewed default of 25 are also
unconfirmed. Other valid legacy ages map to their group on read. The employee
profile and setup checklist flag unconfirmed staff. Until confirmation, they
use the same 08:00–19:00 window as under-16 staff. Generation, shift checks,
approval and sick cover share the backend check, and approval keeps it as a
hard block. Existing decisions are not rewritten by this change.

Saving a confirmed group removes the old exact age from that employee record.
To clean up all older employee records, run
`python ml/migrate_employee_age_groups.py` from the backend directory for a dry
run against the intended database. Use `--commit` to apply it. The script
converts and removes the exact age in one update, preserves a previously
selected group, and can be rerun. Old roster decision snapshots can still hold
exact ages at rest, but roster responses hide them. The employee migration has
only been exercised on mock data.

Regression checks cover the boundaries at 16 and 18, legacy conversion and
repeat runs, the import review prompt, API removal and redaction of exact ages,
the shared scheduling restrictions and the required dropdown. This is change
two in the local batch with the sidebar Settings work.

## 48. Review leave before generating a draft

The user approved an Astryx-informed reminder with the week and roster group,
three questions, and Go back and Generate draft actions. Dashboard Generate
roster now opens that review on the roster page. Generate and Regenerate on
the roster page open the same dialog. Rebalance stays on its existing path,
and regenerating with pinned shifts still explains what will be discarded.

The dialog fetches live leave for the exact week and group. Weekly lookup
filters in the database before reading the results because the general leave
list is capped and can omit older bookings. The summary counts each active
staff member once, merges adjacent days, clips summaries to the displayed
week, and distinguishes an empty week from a failed load. Review leave opens
the matching week and group in Holidays. The URL group scopes its requests
without replacing the manager's selected sidebar group.

Cancel and Escape send no scheduler request. The confirm action uses the
existing generation path, so automatic constraints and resulting coverage gaps
are still handled there. Tests exercise group and date boundaries, range
merging, the empty and failed summaries, and explicit confirmation. This is
change three in the uncommitted batch.

## 49. Google linking, document imports and paid access

The security review found that linking by email could keep a password
chosen by someone else. Google sign-in now checks the bound subject. An
explicit link requires an authenticated user, the current password and the
matching Google credential. Old Google signups with passwords and automatic
links are indistinguishable, so both need one email reset. New Google
signups still choose a password before the account is created.

The existing upload byte caps could not bound an expanded workbook or the
pixels in a rendered PDF. Roster and contact imports now share workbook
limits and a separate process with a timeout and memory ceiling. Tests
exercise sparse sheets, PDF area and access from a second shop during parsing.

Checkout completion could grant access before settlement and the old Pro
flag survived expiry. Both the profile and roster generation now use the
verified transaction and paid invoice period. Tests cover failed and delayed
payments, stale events, renewal, expiry and reopening an account before its
cancellation webhook arrives. Only Pro checkouts are invalidated on closure.

## 50. Keep the Desktop fixes together with the Docker workspace changes

The Docker repository already includes the protections in §49. Keep its
theme controls and the Settings action for linking Google together. Hide
that action once a Google identity is linked. Limit linking to five attempts
per 15 minutes and refuse the link if account deletion started while the
request was in progress.

The mounted backend can reload changes against shared Atlas. Test a separate
source copy with networking disabled before activating it. Keep the running
checkout and its local changes intact when saving a branch for review.

## 51. Free generations belong to the shop and survive roster deletion

With enforcement on and a limit of one, a single import caused the first
generation to return 402. Every version, including restored history, was
being counted. The approved rule charges only a fresh Generate or Regenerate
that saves a draft under enforced Free billing. Rebalance must start from a
generated editable draft in the same week and group. A full week requires
real pins or extras. A day holds the other six days. Neither consumes credit.
There is no monthly reset. All groups share the allowance. The permanent
account purge includes usage records, while reopening keeps the balance.

The generation receipt uses unique shop and operation keys plus a unique
numbered place for free usage. A pending draft stays hidden until its receipt
is secured. Retrying or reading usage reconciles interrupted saves. Older
activity logs cannot prove billing status or identify deleted operations.
Use the dry-run migration described in README.md before any proposed backfill.
The frontend uses the usage endpoint and retains request keys on ambiguous
failures, including a memory fallback when session storage is unavailable.

The import regression commits 100 weeks, removes them through the individual
history endpoint and restores them. In a separate MongoDB 7 test with a limit
of four, 32 distinct competing saves produced four drafts and 28 refusals.
32 requests for a single operation produced one draft and 31 replays.
All 27 backend and seven UI safeguard removals failed their targeted tests,
including expired workers, missing unique indexes, guessed historical usage,
retry key reuse, and blocking free rebalances at zero credit.

## 52. Reserve before solving and restore imported weeks independently

Claim the operation key and any free place before history processing, solving
or requesting a summary. A reservation is temporary. Only a published draft
uses credit. Release failed preparation immediately, including when a manager
approves that week during the summary. After a write has started, preserve
the existing recovery path so a lost acknowledgement cannot cost a second
generation. Retry a busy operation with its original key.

A batch of history removals can arrive together. Append each removal to the
source upload before deletion and clear only the matching removal on restore.
Claim a removed week before creating employees. A failed restore releases its
claim and a crash leaves it recoverable after five minutes. New history writes
share one MongoDB key per shop, group and week so a simultaneous re-upload
cannot duplicate the restored week. Older records keep their existing IDs.

Two rounds against disposable MongoDB 7 each removed 24 weeks and submitted two
restore requests per week. Each round restored 24 weeks, refused 24 duplicates
and recorded zero generation usage. Moving the reservation after scheduling
or overwriting another week's removal record fails the concurrency tests.
