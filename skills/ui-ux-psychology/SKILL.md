---
name: ui-ux-psychology
description: Conversion psychology standard for every user-facing surface. Enforces four mechanics - smart defaults, the goal gradient effect, endowment/loss aversion, and contrast/anchoring - plus the honesty gate that separates them from dark patterns. Use BEFORE designing, proposing, or building any form, booking form, quote or enquiry form, onboarding or signup flow, progress indicator, multi-step wizard, paywall, upgrade or retention prompt, pricing table, add-on or upsell, cart, checkout, or WhatsApp/call CTA. Triggers on 'form', 'booking form', 'enquiry form', 'onboarding', 'signup flow', 'progress bar', 'multi-step', 'wizard', 'default value', 'too many options', 'drop-off', 'abandoned cart', 'paywall', 'upgrade prompt', 'free trial', 'churn', 'retention', 'cancellation flow', 'pricing table', 'add-on', 'upsell', 'price anchor', 'discount', 'urgency', 'countdown', 'CTA copy', 'conversion rate', 'why are users not completing this', or any request to make a screen convert better.
---

# UI/UX Psychology

These rules are NON-NEGOTIABLE on any surface where a user is asked to decide, complete, pay, or stay. When this skill conflicts with a designer's instinct or a client's first draft, this skill wins.

Read this file completely before writing any conversion surface. Four mechanics, one truth gate. The mechanics are cheap to apply and expensive to retrofit, so they are decided at build time, not at polish time.

## When to invoke

- **Gemini**: BEFORE any UI proposal, UX Directive, or Lovable verdict. A screen that is beautiful and converts at zero is a FAIL, not a P3.
- **Jazelei**: BEFORE building ANY form, onboarding flow, paywall, pricing table, or cart/checkout UI. Mandatory, same standing as `react-performance`.
- **Zelix**: on EVERY client landing page and conversion surface. Applies alongside `zeta-web-standards`, never instead of it.
- **Manny**: when reviewing conversion, retention, or business impact. Manny owns the Truth Gate verdict (section 5) and blocks ship on a failed claim.

## The four laws

| # | Law | The one-line enforcement |
|---|---|---|
| 1 | **Smart Defaults** | Every field ships pre-answered. Max 4 visible choices per decision. |
| 2 | **Goal Gradient** | Never render 0%. Credit work the user already did, and name the remaining steps. |
| 3 | **Endowment / Loss Aversion** | Show what they lose by name and by number, not what they gain in the abstract. |
| 4 | **Contrast / Anchoring** | Never show a cost in isolation. Control what renders first. |
| 5 | **Truth Gate** | Every claim above must be backed by a real value you can point at. No exceptions. |

## Decision matrix

Find the surface you are building. Apply every MUST in its row. `n/a` means the mechanic does not belong there; do not force it.

| Surface | Smart Defaults | Goal Gradient | Endowment / Loss | Contrast / Anchor |
|---|---|---|---|---|
| Booking / appointment form | MUST | MUST if >1 step | n/a | n/a |
| Quote / enquiry form | MUST | MUST if >1 step | n/a | MUST if a price appears |
| Onboarding / signup | MUST | MUST | n/a | n/a |
| Profile / account completion | MUST | MUST | SHOULD | n/a |
| WhatsApp / call / vCard CTA | MUST (pre-filled message) | n/a | n/a | n/a |
| Pricing table | SHOULD (pre-select recommended tier) | n/a | n/a | MUST |
| Add-on / upsell / protection plan | MUST | n/a | SHOULD | MUST |
| Cart / checkout | MUST | MUST (named steps) | SHOULD | MUST |
| Paywall / upgrade prompt | n/a | n/a | MUST | MUST |
| Retention / cancellation flow | n/a | n/a | MUST | SHOULD |

**Order of operations on a single screen** (contrast is order-dependent, so this is a build rule, not a preference):

1. Render the anchor first, in DOM order and in visual weight.
2. Then the pre-answered fields.
3. Then progress, if the flow is multi-step.
4. Then the loss framing, immediately adjacent to the decision it is meant to inform.

---

## 1. Smart Defaults

**Evidence, as the source states it.** There is a study in a store: offering 8 to 10 flavours of a product is not better for the customer; around 4 flavours was better, because the customer does not have to work out which one to take. Do not claim more precision than that.

**RULE: Pre-select the most common choice for every field. Do not make users think when you already know the answer.**

### MUST / NEVER

| MUST | NEVER |
|---|---|
| Ship every field with a value already in it | Render an empty required field when a sane default exists |
| Cap visible options at 4 per decision | Show 8 to 10 options in a dropdown or chip row |
| Put the overflow behind one secondary row ("View All Times") | Remove the escape hatch; a default the user cannot override is a trap |
| Delete fields the business does not act on | Keep an optional field because "it might be useful later" |
| Use steppers and chips for small numeric/enum values | Use free text or a dropdown for a 2-to-6 value range |
| Make the primary CTA live on first paint | Ship a disabled primary CTA as the initial state |
| State the payoff in the CTA, with a live count | Label the CTA with the action alone |

### BEFORE / AFTER (from the source screenshot, "Book a Table")

| Field | BEFORE (fails) | AFTER (ships) |
|---|---|---|
| Date | "Select date", empty | "Tomorrow, Fri 25 Mar", pre-filled |
| Time | "Select time", empty | 4 chips under a "POPULAR TIMES" label: 6:00, 6:30, 7:00 (pre-selected), 7:30, plus a "View All Times" row |
| Guests | "Number of guests", empty | Stepper defaulting to 2 |
| Seating | "Choose preference", empty | 3 chips, Indoor pre-selected |
| Occasion | "Select occasion", empty | Field deleted |
| CTA | "Search Available Tables", greyed out and disabled | "Search 12 Available Tables", active |

Five empty fields became zero empty fields. The option count went from a menu to four. The CTA went from reporting the action to reporting the payoff.

### Where this applies in our work

Booking forms, quote and enquiry forms, onboarding steps, cart and checkout address/shipping blocks, and WhatsApp CTAs. A WhatsApp CTA with an empty message body is an unfilled form field: pre-fill the message text ("Hi, I would like to book a consultation for teeth whitening") so the user sends instead of composes.

---

## 2. Goal Gradient Effect

**Evidence, as the source states it.** Researchers in Columbia ran a study in a car wash. One group got a loyalty card with 8 empty stamps: fill all 8, get a free wash. The second group got a card with 10 stamps, 2 already filled in. Same 8 washes required, but the group that started with 2 stamps completed the card at nearly double the rate. The closer people feel to finishing, the faster they move.

**RULE: Never start the user at zero. Find something they have already done and count it. That head start creates real motivation.**

### MUST / NEVER

| MUST | NEVER |
|---|---|
| Credit steps the user has genuinely completed already | Render "0% Complete" on any multi-step flow |
| Name every step in the tracker | Use anonymous hollow dots or a bare bar |
| Show the current step as active and distinct from the pending ones | Hide how many steps remain |
| Give something before asking for something | Ship "Sign up to see your result", "Create an account to continue", or "Enter your email to unlock" |
| Keep the actual work constant when you re-scope the denominator | Add steps that do not exist just to inflate the progress number |

### BEFORE / AFTER (from the source screenshot, "Profile Setup")

| Element | BEFORE (fails) | AFTER (ships) |
|---|---|---|
| Heading | "Let's get started" | "You're doing great!" |
| Sub | "We need a few details to create your profile" | "Just a few more details to complete your account setup" |
| Progress | "Your Progress 0% Complete", empty bar, five hollow dots | "Your Progress 20%", partially filled bar |
| Steps | unnamed | Sign up (done), Profile (active), Photo, Verify, Done |
| Fields | Full Name, Email, Phone | identical, unchanged |

The three form fields are byte-for-byte the same. Only the framing changed, and the 20% is credited for the signup the user actually completed.

### Where this applies in our work

Multi-step booking, multi-step quote builders, account/profile completion, document or photo upload flows, and checkout. On a single-step landing form, do not bolt on a fake progress bar; the mechanic does not apply and a fabricated tracker fails section 5.

---

## 3. Endowment Effect and Loss Aversion

**Evidence, as the source states it.** The IKEA effect: when people build something themselves, they value it significantly more than an identical item someone else made. The simpler version is the endowment effect, where merely feeling ownership is enough. Humans are wired to protect what they already have.

**RULE: Whenever a screen asks the user to act, flip the framing. Do not sell what they gain. Show what they lose if they do not act.**

### MUST / NEVER

| MUST | NEVER |
|---|---|
| Name the user's own artifacts (filenames, booking dates, saved items, streaks) | List generic product features as the sole motivation |
| Quantify the loss exactly ("2.8 GB", "12 other files", "3 days") | Use vague scale words like "a lot of" or "most of your" |
| Give the decline option real words that state what declining means | Ship "Maybe Later", "No thanks", or "Dismiss" on a consequential decision |
| Keep the decline option genuinely reachable and equally tappable | Hide, grey out, shrink below body size, or delay the decline control |
| Only run this pattern where a real consequence exists | Manufacture a consequence to make the copy stronger |

### BEFORE / AFTER (from the source screenshot, "My Files")

| Element | BEFORE (weak motivation) | AFTER (strong motivation) |
|---|---|---|
| Headline | "Upgrade to Premium" | "Your Files Will Be Deleted" |
| Body | "Get 100GB of storage and unlock premium features" | "Storage is full. In 3 days, your oldest files will be permanently deleted to free up space." |
| Detail | 3 generic bullets: 100GB storage, priority sync, advanced sharing | Named files at risk: Project_Proposal.pdf, Design_Mockups.fig, and 12 other. Total: 2.8 GB will be lost |
| Primary | "Upgrade Now" | "Protect My Files Now" |
| Secondary | "Maybe Later" | "I'll Risk It" |

The strong version does three things the weak one does not: it names the user's own artifacts, it quantifies the loss exactly, and it makes the decline option a real, stated choice.

### Where this applies in our work

Paywalls, upgrade and renewal prompts, cancellation and downgrade flows, expiring quotes and held appointment slots, abandoned cart recovery, and unfinished-profile nudges. In dental, medical, and financial builds, the "loss" is almost always a held slot, an expiring quote, or an incomplete record. It is never a health outcome. Do not imply medical consequence to drive a click.

---

## 4. Contrast Effect and Anchoring

**Evidence, as the source states it.** A user adds a $1900 laptop to the cart. Directly below, a $50 protection plan appears with a small label: just 2.6%. Nothing about the offer changed; everything about how it feels changed. After processing $1900, $50 barely registers, because the brain is doing a relative evaluation against the number it saw immediately before. Restaurants put a $90 wagyu steak on the menu to make the $40 salmon look reasonable. Real estate agents show a slightly overpriced house first.

**RULE: Do not show a cost in isolation. Always control what the user sees first, because that first number becomes the ruler they measure everything else against.**

### MUST / NEVER

| MUST | NEVER |
|---|---|
| Render the anchor first in DOM order and give it the larger type | Place the add-on above or beside the anchor at equal weight |
| Express every add-on both absolutely and relatively ("$49" and "Just 2.6%") | Show a bare price with no reference point |
| Make the relative figure the visual accent (badge, colour, contrast) | Bury the percentage in caption text |
| Keep the anchor a genuine, purchasable price | Fabricate a strikethrough, a "was" price, or a phantom premium tier nobody can buy |
| Compute the percentage from the real anchor at render time | Hardcode a percentage that stops matching when the price changes |

### BEFORE / AFTER (from the source screenshot, "Order Review")

| Element | Isolated cost (fails) | Anchored cost (ships) |
|---|---|---|
| Order | add-on shown alone, or above the product | "MacBook Pro 14", "M3 Pro, 18GB RAM, 512GB SSD", "$1,899" set large, first |
| Divider | none | "RECOMMENDED FOR YOU" |
| Add-on | "Complete Protection, $49/month" | "Complete Protection", "Full coverage for damage, theft, and repairs", "$49 /month" with a green "Just 2.6%" badge |
| Totals | add-on folded silently into the total | Subtotal $1,899.00, Shipping Free, Total $1,899 |

### Where this applies in our work

Pricing tables (the top tier is the ruler, and it must be a real plan), package and treatment-plan comparisons, add-ons and protection plans, deposit versus full payment, financing and instalment framing ("$1,899" versus "$158/month"), and any quote form that reveals a number. On a landing page, the anchor is usually the value of the outcome or the cost of the alternative, stated before the fee.

---

## 5. The Truth Gate (mandatory)

These four mechanics are the exact machinery of dark patterns. The only thing separating a strong conversion surface from a manipulative one is whether the underlying fact is true. That line is testable, so we test it.

**The Receipt Test.** For every psychological claim rendered on screen, name the field, query, config value, or timestamp that produces it, and show that changing that value changes the claim. If nothing can falsify it, it is hardcoded, and hardcoded is a lie.

| Claim on screen | Required backing | Fails the gate |
|---|---|---|
| "Search 12 Available Tables" | A live availability count for the selected date, time, and party size | A static number, or a count that never changes as inputs change |
| "Your Progress 20%" | A completed step recorded against this user | A constant 20% shown to every visitor on first paint |
| "Sign up (done)" | An account that exists | A step marked complete that the user never performed |
| "In 3 days, your oldest files will be deleted" | A scheduled job with that deadline that will actually run | A countdown that resets, or a deletion that never happens |
| "2.8 GB will be lost" | A real sum over the real at-risk records | A rounded guess, or a figure that ignores what is actually at risk |
| "Only 2 slots left today" | The real remaining capacity | A random number, a fixed number, or a per-session decrement |
| "Just 2.6%" | The add-on price divided by the real anchor, computed at render | A hardcoded percentage, or one computed from an inflated anchor |
| "$2,400 $1,899" | A price genuinely charged at $2,400 | An invented "was" price that was never charged |

**Severity.** A claim that fails the Receipt Test is a **P0 defect**, not a copy nit, and it blocks ship. Two independent reasons:

1. It is a correctness bug. The UI is asserting something about system state that the system does not implement. That is the same class of defect as a total that does not add up.
2. For the regulated verticals Zelix builds for, including dental, medical, aesthetic clinics, and financial advisory, a false urgency claim, a fabricated original price, or a deletion warning with no deletion behind it is regulatory and consumer-protection exposure carried by the client, not by us. We do not hand a client a liability and call it a conversion win.

**Enforcement in review.** Any reviewer, and Manny specifically, may ask "show me the receipt" for any number, deadline, badge, or progress value on the screen. The builder answers with a file, a field, or a query. "It reads better that way" is not an answer, and the claim comes out.

**When the fact does not exist, you have two legal moves:** build the fact (implement the real availability count, the real expiry job, the real progress record), or delete the claim. Softening the wording while keeping the false implication is not a third move.

---

## 6. Copy rules for shipped surfaces

- Every copy string in this file's BEFORE/AFTER blocks is shipped-copy shaped: no em-dash and no en-dash anywhere in visible text, per `zeta-web-standards` section 8. Prose inside internal skill files like this one may use them. Copy that reaches a user may not. Use a comma, a colon, a full stop, or restructure.
- Decline copy is copy. "I'll Risk It" must survive the same review as the primary CTA: no em-dash, sentence-appropriate case, and it must state what declining means.
- Primary CTAs state what the user gets, and where a live count exists, they state the count. This extends the `zeta-web-standards` rule that every CTA answers "what happens next".
- Numbers in copy are rendered from data, never typed into the markup. A typed number cannot pass the Receipt Test on the next deploy.

## 7. Instrumentation

When `analytics-tracking` is in play, every mechanic gets an event so the claim can be audited after launch, not just at review:

| Mechanic | Minimum event |
|---|---|
| Smart Defaults | Which defaults were accepted unchanged versus overridden, per field |
| Goal Gradient | Step entered and step completed, by step name |
| Endowment / Loss | Prompt shown, primary taken, decline taken |
| Contrast / Anchor | Add-on impression with the anchor value attached, and add-on accepted |

If a default is overridden by most users, it is the wrong default. Fix the default; do not remove the mechanic.

## 8. Anti-patterns to reject in review

- An empty form field that had an obvious default. Every empty field is a decision billed to the user.
- A dropdown with 8 or more options and no recommended value.
- A disabled primary CTA on first paint, waiting for the user to earn it.
- An optional field kept because someone might want the data one day.
- "0% Complete" on any tracker.
- Unnamed progress dots that hide how far the end is.
- A result, quote, or preview gated behind signup before anything has been given.
- An upgrade prompt whose only argument is a bullet list of features.
- "Maybe Later" as the decline option on a consequential decision.
- A price shown with no anchor above it.
- A percentage badge computed from anything other than the live anchor.
- A strikethrough price, countdown, or scarcity count with no system behind it. This one is P0.
- A progress bar credited for work the user never did. Also P0.

## 9. Output

**Review mode** (Gemini Mode A, Jazelei Mode A, Zelix Review). Include a `Conversion-psych` bucket even when the verdict is clean:

```
### Conversion-psych
- [Issue]: [File:Line] -- [Law 1-4 violated] -> [Fix from that law's MUST/NEVER table]
- [Truth Gate]: [Claim on screen] -- [receipt found / NO RECEIPT -> P0] -> [build the fact, or delete the claim]
- (or: "No issues - all four laws applied where the decision matrix requires them; every claim has a receipt.")
```

**Build mode** (Jazelei Mode B, Gemini Mode B, Zelix Design). The implementation report must carry one line per conversion surface:

```
- <Surface>: matrix row <name> - defaults [applied/n/a], goal gradient [applied/n/a],
  loss framing [applied/n/a], anchor [applied/n/a]; receipts: <claim -> source field/query>
```

## 10. Pre-ship checklist

Binary. If any item fails, fix it before presenting the output.

**Smart Defaults**
- [ ] Zero empty required fields on first paint where a sane default exists
- [ ] No choice set shows more than 4 options without a "View all" escape row
- [ ] Every pre-selected value can be changed in one tap
- [ ] Every field the business does not act on has been deleted, not collapsed
- [ ] Primary CTA is enabled on first paint
- [ ] Primary CTA states the payoff, and states the live count where one exists
- [ ] WhatsApp and call CTAs carry a pre-filled message body

**Goal Gradient**
- [ ] No tracker renders 0%
- [ ] Every step is named, not a dot
- [ ] The current step is visually distinct from pending steps
- [ ] Nothing is gated behind signup before the user has been given something
- [ ] The credited head start reflects work the user actually completed
- [ ] Re-scoping the denominator did not add real work

**Endowment / Loss Aversion**
- [ ] The prompt names the user's own artifacts, not generic features
- [ ] The loss is quantified with an exact figure
- [ ] The decline option states what declining means, and is not "Maybe Later"
- [ ] The decline control is equally reachable and at least body text size
- [ ] A real consequence exists behind the framing

**Contrast / Anchoring**
- [ ] The anchor renders before the cost, in DOM order
- [ ] The anchor carries greater visual weight than the add-on price
- [ ] Every add-on shows both an absolute and a relative figure
- [ ] The relative figure is computed from the live anchor at render time
- [ ] No cost appears anywhere on the page without a reference point
- [ ] Every anchor and comparison tier is genuinely purchasable

**Truth Gate**
- [ ] Every number, countdown, badge, scarcity claim, and progress value passes the Receipt Test
- [ ] No strikethrough or "was" price that was never charged
- [ ] Every stated deadline is enforced by something that actually runs
- [ ] No claim is hardcoded in markup
- [ ] For dental, medical, aesthetic, and financial builds, no urgency or consequence claim that the client cannot substantiate

**Copy**
- [ ] No em-dash or en-dash in any visible string, including decline copy and badges
- [ ] All numbers in copy are rendered from data, not typed into markup