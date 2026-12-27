# Advent of Code 2026, made fast by AI agents

What does speed cost once an AI agent has a correct solution? The agents in [`../2026`](../2026/README.md) were asked for correct answers, not fast ones. For this folder, one new agent per language (Claude Opus 5.6) got those solutions and one job: make each day run as fast as possible, in a loop of small measured experiments, and stop when a gain is no longer worth its extra code.

An idea was kept if it cut a day's time by at least 10%, or saved time without adding lines. More than 20 extra lines had to buy at least 25%. Savings below 0.3 ms counted as noise. Each agent had about 40 minutes. The spreadsheets had [the same round](#the-spreadsheets) a little later.

## Results

| | Rust | Blood | C# | Python | TypeScript |
|---|---|---|---|---|---|
| All 12 days, before | 767 ms | 745 ms | 2,066 ms | 2,499 ms | 1,888 ms |
| All 12 days, after | 20 ms | 28 ms | 69 ms | 275 ms | 471 ms |
| Times as fast | 38 | 26 | 30 | 9 | 4 |
| Code lines, without blank lines and comments | 1,021 → 1,123 | 1,080 → 1,180 | 870 → 1,040 | 565 → 802 | 713 → 826 |

- **A better idea beat a faster language.** The fast Python versions need a bit more than a third of the time of the original Rust ones.
- **Day 10 was most of it.** In Rust and Blood it took about 90% of the original time. Smaller tables for its search made it 78 and 66 times as fast.
- **C# won with a build setting.** Compiling the same scripts ahead of time to native programs cut day 1 from 80 to 5 ms without changing the code.
- **TypeScript is mostly waiting for Node to start**, about 25 ms per program. That is why it gained least.

## What the speed cost

| | Rust | Blood | C# | Python | TypeScript |
|---|---|---|---|---|---|
| Agent time (min:s) | 38:38 | 46:24 | 48:28 | 38:53 | 42:40 |
| Of that, waiting for commands (min:s) | 23:06 | 35:24 | 38:12 | 20:54 | 29:00 |
| Output tokens | 107,379 | 76,812 | 77,757 | 122,880 | 100,682 |
| Compared with solving the puzzles | 2.3 times | 1.2 times | 1.8 times | 3.1 times | 2.2 times |
| New input tokens | 200,266 | 227,470 | 224,876 | 203,149 | 223,546 |
| Input tokens read from cache | 9,195,801 | 9,173,423 | 4,897,251 | 7,007,461 | 7,936,731 |
| Ideas kept / tried | 21 / 32 | 19 / 25 | 48 / 58 | 28 / 31 | 25 / 70 |
| Run time saved per 1,000 output tokens | 7 ms | 9 ms | 26 ms | 18 ms | 14 ms |

- **The first idea paid best.** In Rust and Blood, one change to day 10 gave more than 90% of the total saving for less than a quarter of the output tokens. Python had 78% of its saving at about half of its tokens. C# and TypeScript wrote their logs in batches, so this can't be measured for them.
- **Many ideas failed.** Among the rejected ones: extra compiler flags in Rust (about 5%), a start-up snapshot in Node (slower), a smarter choice of the next equation in C# (slower) and switching off Python's garbage collector (2%). [`experiments/`](experiments) has every idea with its measured times.
- **One run per agent.** Small differences mean little. The C# time includes 4.6 minutes lost to a command that hung, so that agent got 5 minutes extra.

## Time per day

In milliseconds, before → after:

| Day | Rust | Blood | C# | Python | TypeScript |
|---|---|---|---|---|---|
| 1 | 0.8 → 0.6 | 0.8 → 0.8 | 65 → 1.9 | 16 → 9 | 76 → 24 |
| 2 | 0.6 → 0.5 | 0.6 → 0.6 | 52 → 1.7 | 12 → 9 | 84 → 25 |
| 3 | 4.4 → 1.4 | 12.7 → 2.1 | 87 → 3.9 | 80 → 22 | 200 → 32 |
| 4 | 1.2 → 0.8 | 1.2 → 1.2 | 72 → 2.9 | 29 → 13 | 87 → 31 |
| 5 | 6.3 → 1.1 | 2.7 → 1.3 | 121 → 2.8 | 48 → 21 | 96 → 37 |
| 6 | 3.2 → 0.7 | 2.9 → 1.2 | 81 → 3.3 | 28 → 15 | 101 → 37 |
| 7 | 17.6 → 1.3 | 7.0 → 1.7 | 131 → 5.0 | 102 → 15 | 89 → 37 |
| 8 | 0.6 → 0.4 | 0.6 → 0.6 | 54 → 1.6 | 21 → 11 | 68 → 25 |
| 9 | 7.5 → 2.1 | 6.4 → 3.5 | 172 → 8.4 | 688 → 25 | 137 → 50 |
| 10 | 665 → 8.5 | 690 → 10.4 | 562 → 22.4 | 1,087 → 81 | 389 → 81 |
| 11 | 9.9 → 0.7 | 1.1 → 1.1 | 97 → 3.6 | 38 → 22 | 262 → 43 |
| 12 | 50.1 → 2.2 | 19.2 → 3.9 | 572 → 11.7 | 351 → 31 | 300 → 48 |

Every time is the whole program: start, read the input, solve and print. It is the best of 20 runs in Linux containers with 2 processors on the same PC. The PC was busy with other work, so all languages and both versions took turns. The times in `experiments/` were measured while the agents worked, so they are higher and only comparable within one line.

Build time doesn't count. For all 12 days it is about 8 s for Rust, 3 s for TypeScript and 1 s for Python. C# went from about 4 s to about 60 s, the price of compiling ahead of time. Blood uses the same command as before.

## The spreadsheets

One more agent did the same with the workbooks. "Run" here means that LibreOffice opens the workbook, calculates it and saves it, and the times are the best of 3 runs per day.

| | Before | After |
|---|---|---|
| Days 1 to 11, without day 10 part 2 | 4 min 5 s | 57 s |
| Formulas in those workbooks | 634,158 | 77,973 |
| Day 12 | out of memory | 6 min 28 s (one run) |
| Day 10 part 2 | not attempted | not attempted |

In seconds, before → after:

| Day 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 (part 1) | 11 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.4 → 0.9 | 0.7 → 0.7 | 36 → 2.8 | 21 → 1.9 | 26 → 2.4 | 5.9 → 3.1 | 48 → 22 | 1.6 → 1.0 | 33 → 18 | 68 → 2.9 | 2.3 → 2.0 |

- **Fewer, bigger formulas won.** One array formula for a whole column or step replaced thousands of single cells.
- **It is still a spreadsheet.** The fast workbooks need more than 20 times as long as the original Python programs.
- **The round took 41:48 (min:s)** of agent time, 24:48 of it waiting, with 105,627 output tokens (about as many as solving the puzzles), 224,083 new input tokens and 6,192,604 read from cache. It kept 13 of 18 ideas. After that the agent got extra time for the two gaps: 42 minutes and 35,688 output tokens later, day 12 worked.
- **Two formulas were shortened afterwards**, in days 9 and 12, because they were longer than Excel allows.

## Is it still correct?

- The examples from the puzzles still pass as tests, and every program prints the accepted answers.
- On one altered input per day, all five languages give the same answers as each other. So do the workbooks.
- Inputs that no puzzle would contain can behave differently from the originals. For example, the Python version of day 10 keeps searching if a region can't be solved, and some versions of days 10, 11 and 12 stop with an error on inputs beyond a checked limit.
- C# solves day 7 with remainders of one large prime number, so a wrong answer is possible in theory but extremely unlikely.

## Running

Put your input in `day-N/input.txt`. Inputs are [not in this repository](../README.md). Then, on Linux:

```bash
./run.sh rust 10    # or blood, csharp, typescript, python
```

`run.sh` builds and runs one day. It needs the same tools as [`../2026`](../2026/README.md), plus `clang` for C# and `tsc` 7 (`npm install -g typescript @types/node`) for TypeScript. The tests run with the commands listed there. On Windows, the Python versions of days 3 and 10 don't work, because they start a second process the Linux way.

The workbooks work as described in [`../2026`](../2026/README.md): open `day-N/workbook.xlsx`, paste your input into cell A1 of the `Input` sheet as plain text and read the `Answer` sheet. They use functions such as `FILTER` and `VSTACK`, so they need Excel 365 or a recent LibreOffice. They were tested in LibreOffice 26.2 only. Day 12 needs almost 4 GB of memory.
