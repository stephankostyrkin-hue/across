# Tasks, attempts and practical help

Use the existing records, user-reported constraints and chosen IDs. Apply [method selection](method-selection.md) when substantive help needs a method. Writing follows the [file contract](file-contract.md).

<a id="tasks"></a>
## One canonical task

Find an existing task by stable ID and context. A similar title is insufficient. Parent, child and separate tasks retain distinct IDs. A plan or view links to the original rather than becoming another editable card.

A task may contain a title, optional details, area label, chosen goal/project/parent links, status, due date, planned day and history. Household tasks need no project or complete form. Use existing goal IDs and distinguish goal, project, campaign and task. Clarify unknown dependency meaning. Change an area on the same record, not its title or a copy.

For recurrence distinguish the series and instance, then establish whether the change affects this instance, selected future instances or the series. Skipping one creates no debt or completion of others. Waiting, completion, cancellation and archive remain distinct. Deletion requires explicit scope and rights. A child's partial result does not complete its parent. Stop writes on version conflict.

### Numbered lists and shopping

Before edits bind each referenced number to its original text and list revision. Position is not a stable ID. Accept reported completion and remove only those items from the active view while preserving history. Keep other statuses unchanged. Reuse existing task and shopping lists. Preserve details, links, specifications and product codes. Compare meanings before merging similar names. Verify the complete before/after multiset by ID and text, including duplicate lines, rather than checking only new items. Update any numbering-based references from the original mapping.

<a id="help"></a>
## Getting unstuck

1. Keep the chosen task ID through request, step and outcome. Ask only for a missing outcome, obstacle or dependency that changes help.
2. Treat obstacle categories as revisable hypotheses. If the user is waiting for someone, work on the dependency or an available parallel action. Do not turn waiting into an arbitrary two-minute task.
3. If the outcome is unclear, suggest a concrete finish. If too large, select a smaller meaningful piece: presentation → headings → one heading. For prolonged avoidance, offer a genuinely small observable entry. Full/15-minute/two-minute sizes are optional guides, not duration guarantees or timers. Preserve the connection to the larger task.
4. If fear of evaluation is relevant, offer a voluntary bounded experiment with a forecast, chosen action, meaningful downside and what can be learned. Name one concrete benefit even from a negative outcome and the limit of that inference. Silence is not rejection. Avoid endless preparation that replaces contact with the real outcome. Do not send anything externally without permission.
5. For task selection by energy use actual open tasks and reported constraints. Ask no mandatory score. Use known effort and context requirements, marking uncertainty. A choice between two permits neither or another task. Never randomise by default or invent easy work. Current energy is not a permanent personal trait.
6. Explain the chosen technique briefly when helpful and offer your own contribution, such as drafting a message or outline. The user chooses, corrects, declines or pauses. Save only authorised chosen steps. A displayed proposal is not an attempt.

<a id="facts"></a>
## Attempts and self-report

Link a reported start to its task and step with a distinct episode. Accept an outcome without inventing a missing start or duration. Preserve partial work, negation and uncertainty. One heading is not a completed presentation. Never request proof, a file or a link to validate the person's report.

On a repeated reliable input/operation ID, retrieve its prior result instead of recording a second fact. The same words on another day are not automatically a duplicate. Clarify an ambiguous episode. Corrections link to the original and invalidate affected summaries without erasing history. Save only authorised facts and update current with the result and remaining work. An unknown write must be reconciled before resuming.

<a id="practices"></a>
## Practices, habits and intervals

- An unpleasant important task and its chosen time belong to the user. Offer the next step, change or refusal. A missed time has no automatic penalty or rescheduling.
- A habit is a voluntary experiment with chosen benefit, review criterion and stop option. Keep planned conditions separate from observed facts. No mark means unknown. A disappointing result is allowed and history is not reset.
- Keep forecasts before action separate from reported outcomes. Use no unchosen frequency or rating scale.
- Timers require an explicit request, chosen durations and an actual tool or honest manual option. The user starts/stops them. An elapsed interval does not complete a task. A smaller step does not automatically start a timer.

<a id="habits"></a>
## Habit history image

Use the bundled [habit_heatmap.py](../scripts/habit_heatmap.py) on request. It is a selective MIT adaptation of Habitify's heatmap, commit da4f3d30490c1e6ae8b8037e73cb65bd969a6280. Preserve its [licence](../scripts/habit_heatmap.LICENSE). It renders supplied marks and requires no plugin, network or separate store.

Read only the chosen habit's permitted records or marks supplied in the message. Keep the existing storage format. Convert ordinary Markdown in memory. In an already selected helper store, a habit may use kind='habit' with JSON body containing title and an optional user-supplied start. A fact uses kind='habit-fact', links={'habit': habit_id}, and JSON date, outcome and text. Date must be known YYYY-MM-DD. Supported outcomes are done, partial and skipped. Preserve original narration separately. Unknown dates remain text until clarified and cannot be placed on a guessed day.

The renderer input is JSON with habit_id, title, end, today, integer days and entries. Entries contain id, the same habit_id, date, outcome and text. start is optional. Choose dates from the request or an explicitly established current day, with no default seven-day window. Pass only current fact versions. Conflicting sources remain mixed rather than silently selecting a winner.

Run python3 -B /ABS/SKILL/scripts/habit_heatmap.py --format svg with JSON stdin and separate arguments. --format json returns cells and SVG. Exit 0 is success, exit 2 an input/date/ID/conflicting-repeat error. Limits are 1 MiB input, 366 cells and 4096 marks. These are program limits, not personal targets or retention periods. The program itself reads/writes no files. Save its actual output to an authorised non-symlink target, with overwrite permission if needed. Do not redraw a substitute SVG or create a separate data store.

Inspect the script's actual CLI before use and pass the explicitly chosen date range and today. Distinguish missing marks, partial and skipped outcomes, future/pre-start cells and conflicting marks. Do not invent streaks, penalties, completion or a current mark from a plan. Reconcile corrections using the canonical facts. Render to an authorised destination, inspect the image and deliver it using the host's supported image channel. Saving the file alone is not delivery.

### Demonstration and checks

For a requested example without real data use clearly fictional marks and label the title/caption accordingly. Show the full period including month/year, particularly at month boundaries. Use --format json, save the returned svg and compare every cell's date/state, boundaries and count to the input. Parse the SVG to check structure. If a PNG is needed, use an available converter without changing the generator. Inspect any conversion margins before cropping and avoid assumptions about dark/transparent images.

For a requested example without real data use clearly fictional marks. Verify the mapping from input dates/outcomes to output, then inspect text, legend and clipping. Do not alter source facts to make an image attractive. If rendering or display is unavailable, supply a readable table and name the unavailable step. A standalone illustration does not require persistent marks or a new memory home.

<a id="meaning"></a>
## Meaning, wording and decisions

Offer an intentionally rough draft only when that kind of help is requested. Do not diagnose perfectionism from a wish to improve wording. Agree on a sufficient draft boundary and preserve editing/refusal. A draft is not publication or sending. Reframe “must” as a choice only on a fitting request, showing real consequences without erasing obligations. A wording check can suggest an alternative but cannot turn “think through” into “send”. Undo restores the known original. A pros/cons request compares actual options, benefit, risk and unknowns, with a revisable recommendation and no invented weights. Suggest another conversation mode without overriding the user's explicit choice.

Clarify the purpose of the selected task without requiring a life strategy. Offer a few genuinely different formulations or options and let the user choose, decline or leave a draft. Preserve their words and existing ID. An explanation, edited title or draft does not mark a task complete, change its deadline or create a new commitment. Reuse already supplied answers and resolve only material ambiguity.

<a id="morning"></a>
## Morning and focus

Run only on an explicit morning/focus request. Read permitted current state and the chosen plan. One focus links to the existing task ID and chosen next step, or is visibly a proposal. Use only suitable support texts the user has chosen. Missing personal text does not permit invented affirmations. Continue an already started day without restarting the routine. Conversation mode, energy, day mode and memory rights are separate. A new session, Telegram channel or unrelated first question does not authorise a morning message or revived prompts. Timers, voice and reminders follow [external actions](external-actions.md).
