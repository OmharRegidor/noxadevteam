---
name: dashboards-and-data-display
description: This skill should be used by Gemini and Jazelei whenever a screen shows data - admin panels, dashboards, reports, analytics, tables, lists, KPIs and charts - so people can read it at a glance and act on it - start from the decisions the screen supports, key numbers with context (change, target, period), the right chart for the question, accessible colours and labels, tables with sorting, filtering, pagination and good mobile behaviour, number formatting, loading, empty, partial and error states, and density that suits the user. Triggers on 'dashboard', 'admin panel', 'analytics page', 'report', 'KPI', 'stats', 'chart', 'graph', 'data table', 'table design', 'data grid', 'filters', 'export', 'metrics page'.
---

# Dashboards and Data Display

A dashboard is for decisions, not decoration. Show the few numbers that matter, with enough context
to know if they are good or bad, and the way to act.

**Who:** Gemini designs; Jazelei builds (with the project's chart and table libraries); Omhar
provides the data with pagination and limits (`api-design-standard`); Franco tests states and
accessibility. Severity: a wrong or misleading number, or a chart with no labels or units, is
**P1**; a table that breaks on phones is P1; inconsistent formatting is P2.

## 1. Start from decisions

- For each dashboard, write the 3 to 5 questions it must answer ("Are bookings up this week?",
  "Which staff are fully booked?") and what the user will do with the answer.
- Put the most important answer top left (top on phones), then detail below.
- Each number links to the detail behind it (drill down) and, where it applies, to the action.

## 2. Key numbers (KPI cards)

- A label, the value, the period, and **context**: change versus the previous period (with
  direction and whether it is good), or progress to a target.
- Units and formatting always shown (currency, %, "bookings"); compact large numbers (12.4k) with
  the exact value on hover or tap.
- No more than about 4 to 6 KPI cards in a row of attention.

## 3. Choose the chart by the question

| Question | Chart |
|---|---|
| Change over time | line chart (bars for few periods) |
| Compare categories | bar chart, sorted, horizontal for long labels |
| Part of a whole (2 to 5 parts) | stacked bar; a donut only for very few parts |
| Distribution | histogram or box plot |
| Relationship | scatter plot |
| One number against a goal | progress bar or bullet chart |
| Exact values to look up | a table, not a chart |

- Start bar axes at zero; label axes and units; label lines directly instead of a far legend where
  possible; no 3D, no decoration that changes the data's shape.
- **Colour:** one colour for the main series and neutral grey for the rest; a categorical palette
  of at most about 6 to 8 colours that passes colour-blindness checks (`color-system`); never colour
  as the only way to tell series apart (labels, patterns, markers).
- Accessible: a text summary or the data table behind each chart for screen readers; keyboard
  focus and readable tooltips.
- When the session has the `dataviz` skill, follow it for chart craft.

## 4. Tables

- Right-align numbers (tabular figures), left-align text; consistent decimals; units in the
  header.
- Sorting on the useful columns, filters with visible active filters and "clear all", search where
  the table is large, pagination or virtualization (`main-thread-performance`) with the total count.
- Sticky header and first column on wide tables; row actions in a consistent place; bulk actions
  with select-all and a clear count.
- **Phones:** turn rows into cards showing the 3 or 4 key fields with a link to the detail, or let
  the table scroll inside its own box with the first column fixed and a visible scroll hint. Never
  make the whole page scroll sideways.
- Density options (comfortable, compact) for professional users (`audience-design`).
- Export (CSV) as a background job for large data (`backend-latency` section 4).

## 5. States

- **Loading:** skeletons shaped like the final content; numbers do not jump when loaded.
- **Empty:** explain why and what to do ("No bookings in this period. Try a wider date range.").
- **Partial or delayed data:** say when the data was last updated and if some sources are missing.
- **Error:** per widget, with "Try again", so one failed chart does not blank the dashboard.

## 6. Dates and filters

- A global date range with clear presets (Today, Last 7 days, This month, Custom) and the time zone
  shown; comparisons use the same length period.
- Filters and date range live in the URL so a view can be shared and bookmarked
  (`frontend-data-safety`).

## 7. Check

- Every number matches the source query (Franco compares 3 numbers against the database).
- Report: `Dashboard: <n> questions answered · KPIs with context ✓ · charts labelled ✓ · tables
  mobile ✓ · states ✓ · last-updated shown ✓`.

Sources (checked 24 October 2026): [NN/g: dashboards](https://www.nngroup.com/articles/dashboards-preattentive/);
[Material 3: data tables](https://m3.material.io/); the `dataviz` skill when available in the
session.
