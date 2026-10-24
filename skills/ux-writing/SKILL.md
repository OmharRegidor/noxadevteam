---
name: ux-writing
description: This skill should be used by Gemini and Jazelei whenever a screen has words on it - buttons, labels, headings, form hints, error and success messages, empty states, confirmations, notifications, onboarding and tooltips - so the words are clear, short, consistent and kind, in the client's voice and the audience's reading level. Covers verbs on buttons, errors that say what happened and how to fix it, confirmations that name the action and the thing, a word list so the same thing has one name, sentence case, numbers and dates, inclusive language, and writing for translation. Triggers on 'UX writing', 'microcopy', 'copy', 'button text', 'button label', 'error message', 'empty state text', 'confirmation message', 'tooltip', 'onboarding text', 'tone of voice', 'wording', 'labels', 'what should this say'.
---

# UX Writing

Words are most of the interface. Users scan, so every word must help them act.

**Who:** Gemini writes the words in the mockup (no lorem ipsum on screens the user approves;
sample data is marked); Jazelei uses them verbatim; Franco's simplicity walk flags confusing words
as `clarity` findings. Severity: an error that does not say how to fix it, or a destructive
confirmation that does not name what will be lost, is **P1**; inconsistent names for one thing is P2.

## 1. Voice and level

- Write in the client's voice from `brief.md` (friendly, formal, playful) and at the audience's
  reading level (`audience-design`): plain, common words; short sentences (under about 20 words);
  one idea per sentence.
- Talk to the user as "you"; first person ("my") only for things the user owns or chooses ("My
  bookings", "Send my quote", which `ui-craft` allows).
- No jargon, internal names, error codes or blame ("You entered an invalid...").

## 2. Buttons and links

- Start with a **verb** that names the result: "Book cleaning", "Save changes", "Send invoice",
  not "Submit", "OK" or "Click here".
- The button matches the screen's title and the next screen ("Pay ₱2,500" → "Payment received").
- Destructive actions say exactly what happens: "Delete 3 photos", with the cancel option as
  "Keep photos", not a vague "Cancel".
- Links describe where they go ("See pricing", not "Learn more" repeated five times).
- Sentence case everywhere ("Save changes", not "Save Changes").

## 3. Forms

- Labels above fields, always visible (no placeholder-only labels); short ("Email", "Phone
  number").
- Hints before the user types for format rules ("8 or more characters"), not after they fail.
- Mark the minority: if most fields are required, mark the optional ones "(optional)".

## 4. Errors and problems

Every error answers: **what happened, why (if it helps), and what to do now**, next to the problem.
- "That email is already registered. Log in instead or use another email." (with a "Log in" link)
- "We couldn't save your changes because the connection dropped. Your text is still here. Try again."
- No "Oops!", no "Something went wrong" alone, no codes without words (a reference ID may follow
  for support).
- Never lose what the user typed (`frontend-data-safety` section 8).

## 5. Success, empty, loading and confirmation

- **Success:** name what happened and what comes next: "Booking confirmed for 3 November, 10:00.
  We sent the details to ana@example.com."
- **Empty:** what will appear here and the action to start: "No invoices yet. Create your first
  invoice."
- **Loading:** for waits over about 2 seconds, say what is happening ("Checking available
  times..."); for long jobs, progress and an estimate.
- **Confirmations** only for actions that are hard to undo; otherwise act and offer "Undo".

## 6. One name for one thing

- Keep a short **word list** in the UX Directive: the product's key terms and the one name each
  gets ("booking" never "reservation" or "appointment" on other screens), plus words to avoid.
- Navigation labels, page titles, buttons and messages use the same names.

## 7. Numbers, dates, money

- Numerals for numbers ("3 photos"); local date and time formats with the time zone when it matters;
  currency symbol or code with the amount; thousands separators.
- Relative times for recent events ("2 minutes ago"), exact dates for anything older than about a
  week or anything legal.

## 8. Inclusive and translatable

- Gender-neutral wording; no idioms, slang or culture-specific jokes in core flows.
- Write for translation: full sentences in one string (no gluing fragments), placeholders for
  variables, room for 30 to 40% longer text (`cross-platform-testing` section 4).

## 9. Check

- No lorem ipsum or "TBD" on approved screens; every error, empty and success state has words.
- Report: `Words: buttons verb-first ✓ · errors say how to fix ✓ · word list <n> terms · sentence case ✓`.

Sources (checked 24 October 2026): [NN/g: UX writing](https://www.nngroup.com/topic/writing-web/)
and [error message guidelines](https://www.nngroup.com/articles/error-message-guidelines/);
[Vercel Web Interface Guidelines](https://vercel.com/design/guidelines) (copy rules, as adopted in
`ui-craft`); [Material 3: writing](https://m3.material.io/).
