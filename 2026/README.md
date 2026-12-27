# Advent of Code 2026, solved by an AI agent in six languages

How fast can an AI agent solve a whole Advent of Code, and how much does the language matter? On 27 December 2026, one agent per language (Claude Opus 5.6) solved the puzzles in [Blood](https://blood-lang.org/) 0.0.23, Rust, TypeScript, C#, Python and spreadsheet formulas. Each agent started with an empty context, the same puzzle files and the same instructions, apart from a short note about its language. The instructions asked for the puzzle's own examples to pass as tests before an answer was submitted.

Day 12 part 2 has no puzzle, so there are 23 parts.

## How long the AI took to write the solutions

Times in this table are minutes:seconds of agent work, not the run time of the programs.

| | Python | C# | TypeScript | Rust | Blood | Spreadsheet |
|---|---|---|---|---|---|---|
| Parts solved | 23 | 23 | 23 | 23 | 23 | 21 |
| Wrong answers | 0 | 0 | 0 | 0 | 0 | 0 |
| Start to last accepted answer (min:s) | 7:15 | 6:03 | 8:36 | 14:05 | 17:23 | 29:52 |
| Whole run, model working (min:s) | 5:23 | 5:02 | 6:04 | 5:37 | 6:30 | 14:55 |
| Whole run, waiting for commands (min:s) | 4:22 | 1:18 | 4:20 | 9:08 | 12:42 | 53:12 |
| Output tokens | 39,258 | 42,274 | 45,977 | 46,523 | 65,832 | 109,285 |
| New input tokens | 134,393 | 141,196 | 151,557 | 161,418 | 188,426 | 1,131,240 |
| Input tokens read from cache | 1,748,274 | 1,252,854 | 1,809,158 | 1,702,163 | 3,122,444 | 4,480,439 |
| Model calls | 17 | 12 | 17 | 14 | 23 | 32 |
| Code lines, without tests | about 550 | about 630 | about 710 | about 910 | about 900 | 634,000 formulas |

Read these with care:

- **"Whole run" is longer than "start to last accepted answer"**, because it includes the agent's cleanup and final report.
- **One run per language.** Small differences mean little: C# took 9:42 in its first run and 6:03 in its second.
- **TypeScript and C# show their second run.** In the first runs (16:07 and 9:42) an empty `python -` command hung for 456 and 121 seconds. The second runs used new agents, empty folders and one extra instruction: not to run that command.
- **Python and Blood went first**, so their time includes 57 and 11 seconds of waiting for Advent of Code's submission limit. Later agents were checked against the accepted answers.
- **The spreadsheet agent stopped after 68 minutes.** Day 10 part 2 was not attempted. The day 12 formulas give the right example answer but ran out of memory (4 GB) on the real input.

## How long the finished programs take to run

Total for all 12 days, taking the best of 20 runs per day, in Linux containers on the same PC. The PC was busy with other work, so the languages took turns and the best run counts. These are the first correct versions; [`../2026-perf`](../2026-perf/README.md) has the ones made for speed.

| | Blood | Rust | TypeScript | C# | Python |
|---|---|---|---|---|---|
| All 12 days | 0.75 s | 0.77 s | 1.89 s | 2.07 s | 2.50 s |
| Without day 10 | 0.06 s | 0.10 s | 1.50 s | 1.50 s | 1.41 s |
| Extra time to compile all 12 days first | about 43 s | about 9 s | none | about 4 s | none |

- **This compares the solutions, not only the languages.** Every agent chose its own algorithms, and day 10 alone decides much of the total.
- **Start-up counts.** TypeScript and C# need 0.05 to 0.07 s to start each program, which is 30 to 45% of their total.

The spreadsheets take minutes instead of seconds: LibreOffice needs about 4 min 5 s to open, calculate and save the 21 solved parts (best of 3 runs per day). [`../2026-perf`](../2026-perf/README.md) has faster ones.

## The same work in every language

To compare the languages themselves, `benchmark/` runs four identical tasks in each one: finding squares in a grid, counting 2 million values in a hash map, a flood fill of a 1500 by 1500 grid, and sorting 1 million numbers. Best of 18 runs, in milliseconds, without start-up time:

| | Rust | Blood | C# | TypeScript | Python |
|---|---|---|---|---|---|
| Finding squares | 13 | 12 | 26 | 31 | 382 |
| Counting | 194 | 296 | 291 | 720 | 1,677 |
| Flood fill | 80 | 75 | 141 | 282 | 2,236 |
| Sorting | 40 | 172 | 120 | 601 | 1,435 |

`benchmark/run.sh 10` repeats it. It needs Docker, a `blood-aoc` image with Blood and Clang installed, and prints a checksum per task that must match across languages.

## Running

Put your input in `day-N/input.txt`. Advent of Code [asks people not to share their inputs](https://adventofcode.com/about), so they are not in this repository and Git ignores them. Then, from `day-N`:

| Language | Solve | Test |
|---|---|---|
| Python 3.14 | `python solution.py` | `python -m unittest unit_tests` |
| C# (.NET 11, no project files) | `dotnet run solution.cs` | `dotnet run solution.cs -- test` |
| TypeScript (Node 24) | `node solution.ts` | `node --test` |
| Rust | `rustc --edition 2024 -O solution.rs && ./solution` | `rustc --edition 2024 --test -o tests solution.rs && ./tests` |
| Blood 0.0.23 | `blood run solution.blood` | `blood test`, from this folder |
| Spreadsheet | open `workbook.xlsx` | none in this repository |

Open `day-N/workbook.xlsx`, paste your input into cell A1 of the `Input` sheet as plain text, and read the `Answer` sheet. All the solving is done by the formulas on the other sheets, about 634,000 in total. The workbooks were tested in LibreOffice 26.2, not in Excel or Google Sheets, and some take a minute to calculate. Day 9 was changed afterwards, because one of its formulas was longer than the 8,192 characters Excel allows. The formulas cover the size of the input they were made for, so a longer one needs them extended. There is no workbook for day 12 here, but there is one in [`../2026-perf`](../2026-perf/README.md).
