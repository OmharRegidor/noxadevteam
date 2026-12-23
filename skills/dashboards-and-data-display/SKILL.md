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
| Where things are | map: shaded areas for rates, sized dots for counts |
| How amounts move between steps | Sankey (flow) diagram; a funnel when there is one path |
| Parts inside parts | tree when the links matter, treemap when the sizes matter |
| Who or what is connected | network diagram, only when the links are the question; else a table |
| Exact values to look up | a table, not a chart |

- Start bar axes at zero; label axes and units; label lines directly instead of a far legend where
  possible; no 3D, no decoration that changes the data's shape.
- **Colour:** one colour for the main series and neutral grey for the rest; a categorical palette
  of at most about 6 to 8 colours that passes colour-blindness checks (`color-system`); never colour
  as the only way to tell series apart (labels, patterns, markers).
- Accessible: a text summary or the data table behind each chart for screen readers; keyboard
  focus and readable tooltips.
- **Keyboard:** the chart is one Tab stop; arrow keys move between points, each point's label and
  value is read out, and Escape leaves. When the library cannot do it, the data table behind the
  chart is the keyboard way in.
- **One scale per chart.** Never put two unrelated measures on a left and a right axis: the crossing
  points mean nothing. Use two charts, one above the other, with the same time axis.
- **Say the point.** When the data is fixed (a report, a case study), the title is the finding
  ("Bookings fell 18% after the price change"), with 1 to 3 callouts on the points that prove it.
  When the data is live, the title names the measure and period, and any finding text is worked out
  from the data, never typed in.
- **Overview first,** then zoom and filter, then the details of one item on demand. The first view
  answers the main question with nothing clicked.
- When the session has the `dataviz` skill, follow it for chart craft.

### Maps, flows, trees and networks: use a proven library

Never write a layout algorithm by hand. Start with the chart library the project already has
(Apache ECharts covers maps, Sankey, trees, treemaps and networks). Otherwise:

| Need | Library |
|---|---|
| Map | MapLibre GL JS (vector tiles, many points) or Leaflet (simple) |
| Sankey | `d3-sankey` |
| Tree, treemap | `d3-hierarchy` |
| Boxes and arrows, workflows | React Flow (`@xyflow/react`) for the screen, `@dagrejs/dagre` for a simple layout, `elkjs` when groups are nested or lines must be routed |
| Small network | `d3-force` |
| Large network | Sigma.js with graphology (WebGL) |

Check the current version and API first (`tech-trial`), and the licence (`supply-chain-security`):
`elkjs` is EPL-2.0 or GPL, not MIT.

### Large data

Starting points, not laws; measure on a mid-range phone (`performance-testing`):

| Marks drawn | Draw with |
|---|---|
| Up to about 1,000 | SVG: sharp, easy to style and make accessible |
| About 1,000 to 10,000 | Canvas |
| More than about 10,000 | WebGL, or show less |

- **Show less first.** Group on the server (per day, per area) before sending; nobody reads 50,000
  dots. Say what was grouped ("daily averages").
- Heavy layout or number work runs in a Web Worker (`main-thread-performance`), and chart animation
  is off for large data.
- Canvas and WebGL are invisible to screen readers, so the summary or data table is required.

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
- Every chart: one scale, readable by keyboard or through its data table, and smooth with the real
  amount of data.
- Report: `Dashboard: <n> questions answered · KPIs with context ✓ · charts labelled ✓ · one scale ✓ ·
  keyboard ✓ · tables mobile ✓ · states ✓ · last-updated shown ✓`.

Sources (checked 24 October 2026): [NN/g: dashboards](https://www.nngroup.com/articles/dashboards-preattentive/);
[Material 3: data tables](https://m3.material.io/); the `dataviz` skill when available in the
session. Checked 23 December 2026: [ECharts: Canvas or SVG](https://github.com/apache/echarts-handbook/blob/master/contents/en/best-practices/canvas-vs-svg.md)
(Canvas above about 1,000 points); [Sigma.js rendering](https://www.sigmajs.org/concepts/rendering/)
(WebGL, tens of thousands of nodes); [React Flow: layout libraries](https://reactflow.dev/learn/layouting/layouting).
The ideas for chart types, large data, callouts and keyboard movement came from
[NTCoding's data-visualization skill](https://github.com/NTCoding/claude-skillz), in our own words.
