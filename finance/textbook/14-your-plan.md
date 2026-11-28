# Chapter 14: Your Plan

## Twenty Hours at the Smallest Stakes

When Ed Thorp took his blackjack system from the IBM 704 at MIT to the casinos of Reno, Lake Tahoe and Las Vegas, he had something few gamblers ever have: a mathematical proof that his method had an edge. He had learned the Kelly criterion from Kelly's 1956 paper and built his betting around it ([Thorp card](../11-people-firms/thorp.md)). By every calculation, he should have bet as much as the formula allowed from the first hand.

He did not. In a talk in the lab's video corpus, Thorp describes sizing up in stages: of his first 20 hours at the tables, he spent 8 at the smallest stakes ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). He wanted to see the edge show up in real cards, with real dealers, before he trusted it with real money. He had the math. He still made the world prove it.

That habit is the plan. The lab has built a daily brief, five paper strategies and a set of rules for when any of them could earn real money. It has also tested 100 strategies and found none that clears its own bar. The plan that follows from those facts is Thorp's: learn, measure, start at the smallest stakes, and let evidence decide.

## The Daily Brief

The brief is a short report the lab's code writes each weekday morning. The trading system schedules it for 7:30 a.m. New York time on weekdays, delivered by Telegram, with the timer installed and left disabled until switched on ([trading system](../07-system/SYSTEM.md)). Its default view runs about 17 short lines in plain words. Here is the one it printed on Saturday 28 November 2026, from the sample in the atlas ([sample brief](../07-system/SAMPLE-BRIEF.md)):

```text
Nothing to do today.

Markets, Sat 28 Nov
The S&P 500 is at 7,297, up 1.6% since yesterday.
The 10-year Treasury rate is 4.94%, up 0.09 points since yesterday.
Bitcoin is at $59,858, down 1.1% since yesterday.
Gold is at $3,640 an ounce, up 2.9% since yesterday.
The 30-year mortgage rate is 7.21%, down 0.07 points since last week.

Warnings
Banks are paying more to borrow overnight than the Fed pays them, a sign cash is tight.
The Treasury is sitting on $916.6 billion of cash, above its own target, which pulls money out of the banking system.
The supply of dollar coins used in crypto fell more than 5% in a month to $281.9 billion, a sign money is leaving crypto.

Paper bets, $1,000 of pretend money each
Bitcoin trend: started today with $1,000, holding cash, paper only, 0 days of record.
Stocks above their 200-day average: started today with $1,000, holding cash, paper only, 0 days of record.
Stocks, 50-day against 200-day average: started today with $1,000, holding stocks, paper only, 0 days of record.
Stocks or bonds by earnings yield: started today with $1,000, holding Treasury bonds, paper only, 0 days of record.
High-rate against low-rate currencies: started today with $1,000, holding 6 currencies, paper only, 0 days of record.
```

Read it in four parts, top to bottom, and the whole thing takes under a minute.

### The First Line

"Nothing to do today" is the most important line, and the one you will see most mornings. The action section lists tripped kill switches and sleeves ready for promotion. When there are none, it prints that line. It is the brief telling you that no rule has earned a change to anything you own.

Most of investing is days like this. The brief was built to say so plainly, in words a reader outside quant finance can follow. Barber and Odean's households that traded most earned 11.4% a year while the market earned 17.9% ([Barber and Odean 2000](../14-papers/cards/barber-2000-trading-is-hazardous-to-your.md)). A system whose usual output is "nothing" is protecting you from the most common way people lose money.

### Markets

Five lines of prices and their change since the last reading: the stock market, the 10-year Treasury rate, bitcoin, gold, the 30-year mortgage rate. Chapters 1 through 7 cover what each is. Read these for awareness. A 1.6% day in the S&P 500 is ordinary; chapter 8 showed a yearly volatility near 18%, which works out to a typical daily move around 1%. A day of 4% or more is rare and worth reading about. None of these lines is a reason to act.

### Warnings

The warnings come from the macro dashboard, 39 gauges across Fed policy, interest rates, inflation, economic activity, credit and the dollar ([trading system](../07-system/SYSTEM.md)). A warning prints when a gauge crosses its alert rule. The three on 28 November read like this, in plain terms:

- **Overnight funding.** Banks were paying more to borrow cash overnight than the Fed pays on their reserves. When the price of short-term cash rises, someone is short of it. The crisis patterns card lists this as its third signal: the price of liquidity spikes first. Call money went from 9.5% to 100% in October 1907; in March 2020, Treasury yields rose during a stock crash as dealers ran short of cash ([crisis patterns](../01-money-history/CRISIS-PATTERNS.md)).
- **Treasury cash.** The government's own bank account held $916.6 billion, above its target. Money sitting there is money drained out of the banking system.
- **Stablecoin supply.** The total supply of dollar-backed crypto coins fell more than 5% in a month. These coins are the cash of the crypto market, so a shrinking supply means money leaving it.

Read warnings as weather reports. They describe conditions. The trading system is explicit: the dashboard informs, and no gauge changes a position. The detail view tags each threshold with its basis, and 28 of the 39 carry the tag `House`, meaning a working level the lab chose with no published source behind it. A gauge with no data prints `MISSING`; a reading older than its schedule allows prints `STALE, not scored`. The lab never fills a gap with a guess.

### Paper Bets

The last block has one line per paper sleeve: a strategy running on $1,000 of pretend money, marked every day. Each line shows what the sleeve holds and how many days of record it has. On 28 November they had just started, so every record read zero days.

## The Five Sleeves

Each sleeve is one rule from the lab's tests ([trading system](../07-system/SYSTEM.md)). Chapter 10 explained the strategies; here is what each one does in the brief and why it is there.

| Brief name | Rule | Why it runs |
|---|---|---|
| Bitcoin trend | Hold bitcoin when the Coinbase close sits above its 50-day average | Tracked rule; fails both deflation tests |
| Stocks above their 200-day average | Hold the S&P 500 when it sits above its 200-day average | Held out of sample; passed family deflation |
| Stocks, 50-day against 200-day average | Hold the S&P 500 when its 50-day average sits above its 200-day | Held; passed family deflation |
| Stocks or bonds by earnings yield | Stocks when the S&P earnings yield beats the 10-year yield, Treasury bonds otherwise | Held; passed family deflation |
| High-rate against low-rate currencies | Long the three highest-rate currencies against the dollar, short the three lowest | Held; neither deflation passed |

![The four lab rules that held, and their worst falls](figures/14-2-held-sleeves.png)

The chart shows what the four held rules earned in the lab's tests after their split dates, against buy and hold over the same dates. The margins are small: 0.79 against 0.71 for the yield gap, 0.63 against 0.52 and 0.56 against 0.52 for the two moving average rules. Carry earned 0.73 and has no buy-and-hold benchmark. Above each bar sits the worst drawdown each rule suffered over its full history: 82% for the yield gap, 62% for the 50/200 crossover, 34% for the 200-day rule and 24% for carry ([lab results](../lab/RESULTS-100.md)).

The sleeves are there to gather evidence. Each one keeps its own ledger: equity, holdings, days of evidence, observations, a live Sharpe over Treasury bills, its drawdown, and a live deflated Sharpe once it has 20 observations. The `--detail` view prints every number.

## Reading the Detail View

The command `python brief.py --detail` prints the full version. A few lines from the 28 November detail view, and how to read them ([sample brief](../07-system/SAMPLE-BRIEF.md)):

**`VIX: 23.81 (-11.2%)`** The VIX is the market's price for expected stock volatility over the next month. The regime dashboard reads under 15 as calm, 15 to 25 as normal and above 25 as stressed. At 23.8 it read normal, near the stressed edge.

**`10y minus 3m: +0.78 pts (upward sloping)`** The gap between the 10-year and 3-month Treasury rates. Below zero, the curve is inverted, a classic recession marker. The crisis patterns card dates seven inversions since 1973 and calls inversion a regime marker and a poor timer: the November 2022 inversion lasted into 2025 while the S&P 500 rose through it.

**`S&P vs 200-day average: -0.8%`** The index sat just under its 200-day average, which is why the 200-day sleeve held cash that day.

**`High-yield spread 3.77%`** The extra yield investors demand on risky corporate bonds over Treasuries. It widens when lenders fear defaults.

**`Fed decision in Dec 2026? Kalshi: Hike 25bps 94%`** The prediction market's odds on the next Fed meeting. Chapter 11 explains why these prices read as probabilities.

**`BTC SMA50 trend: OFF, close 59,858 vs avg 74,160 (-19.3%)`** The bitcoin rule's reading. OFF means the sleeve holds cash.

**`CAPE context, failed lab out-of-sample test: CAPE about 46.6 ... 10y real return -0.9%/yr`** The valuation gauge. Chapter 9 explains both halves: an expensive market has meant lower ten-year returns on average, and CAPE failed as a timing rule. The brief prints its own warning that this CAPE is an upper bound.

**`S&P 50/200-day cross: $999.50, holds SPX +100% ... live DSR n/a vs 0.95, evidence only`** One sleeve's line. It held stocks, had paid 50 cents of entry cost on $1,000, had no record yet, and showed the bar it is measured against.

**The Kalshi measurement book** lists the day's paper bets on favorites: "No" on rain in Houston at 93 cents, New Orleans at 88, Springfield at 93, Seattle at 93, and "No" on a Formula 1 pole at 86, each labeled `FLB favorite measurement`. Chapter 11 explains the experiment: whether the favorite edge seen in stale last-trade data survives at live prices.

## Why No Sleeve Is Expected to Graduate

The trading system sets two tests a sleeve must pass before any real money ([trading system](../07-system/SYSTEM.md)).

First, the pooled bar: a deflated Sharpe of 0.95 or more on the sleeve's own live paper marks, measured against the 317-trial registry and its cross-trial Sharpe variance of 0.166.

Second, the gate: 90 calendar days of marks, a positive Sharpe over Treasury bills, a drawdown above -25%, and a live Sharpe no lower than one standard error below the backtest. Live money stays capped at $1,000 until 180 days, and every live order waits for a human's approval. No code path submits one.

The system then says something rare for a trading system: the pooled bar is far, and no sleeve is expected to reach live money on it.

![Why no sleeve is expected to graduate](figures/14-1-promotion-bar.png)

### Worked Example: The Sharpe a Sleeve Would Need

Chapter 12 showed that the best of 317 zero-edge trials is expected to show a Sharpe of about 1.19. A sleeve has to beat that by enough to rule out luck.

Step one: the standard error of an annual Sharpe estimated from daily data. With n days of marks, it is about sqrt(365 / n). After five years of daily marks, n = 1,824: sqrt(365 / 1,824) = sqrt(0.200) = 0.447.

Step two: the 0.95 bar sits 1.645 standard errors above the luck hurdle, since 95% of a normal distribution lies below 1.645 standard deviations. 1.19 + 1.645 x 0.447 = 1.19 + 0.735 = 1.92.

Step three: a t-statistic of 2 over the hurdle needs 1.19 + 2 x 0.447 = 2.08.

Step four: other horizons. After one year, n = 365, the standard error is 1.0 and the needed Sharpe is 1.19 + 1.645 = 2.84. After two years, about 2.35. After ten, about 1.71. The chart plots the curve.

Step five: compare with what the sleeves earned in testing. Their backtest Sharpes run 0.6 to 0.8, the shaded band. The needed Sharpe never comes down to the band in any horizon a person would wait. The system adds that fat-tailed daily returns widen the error, so plan on about 2.1 or more at five years.

Step six: what the 90-day gate shows. At 90 days, the standard error is about sqrt(365 / 90) = 2.0. A strategy with a true Sharpe of 0.7 could show anything from deep negative to well above 3 in that window. The gate alone proves the rule runs, the sign is right and the drawdown held; the pooled bar carries the weight.

So the honesty of the plan is in its arithmetic. The lab will not hand money to a rule because it had a good quarter. A rule that earns its backtest will not pass, and the plan says so in advance.

## Judging a Sleeve After 90 Days

When a sleeve reaches 90 days of marks, the brief will show its live Sharpe and drawdown. Here is how to read them against the backtest, with made-up but realistic numbers.

### Worked Example: A Sleeve's First Quarter

Suppose the 200-day sleeve shows these after 90 calendar days, about 63 trading days of marks:

- Equity: $1,031, so up 3.1%.
- Treasury bills over the same 90 days earned about 1.0% (a 4.15% yearly rate, the 3-month figure in the 28 November detail view, times 90/365).
- Excess return: 3.1% - 1.0% = 2.1% over 90 days.
- Daily volatility of the sleeve's marks: 0.8%.

Step one: annualize the excess return. 2.1% x 365 / 90 = 8.5% a year.

Step two: annualize the volatility. The system annualizes by the mean gap between marks; with marks on trading days, use about 252 a year: 0.8% x sqrt(252) = 12.7%.

Step three: live Sharpe. 8.5 / 12.7 = 0.67.

Step four: compare with the backtest. The rule's out-of-sample Sharpe was 0.56. The live 0.67 is above it, so it passes the gate's band: no lower than one standard error under the backtest.

Step five: the standard error. At 90 days, about 2.0 on an annual Sharpe, per the system. The true Sharpe behind a live 0.67 could plausibly sit anywhere from below -3 to above 4. The quarter has told you the rule runs, its sign is positive so far, and its drawdown stayed well above -25%. It has told you almost nothing about whether it has an edge.

Step six: what to do. Nothing. The sleeve keeps running. If it had shown a live Sharpe of -1.5, the answer would be the same, since -1.5 sits well inside two standard errors of 0.56. The only things that would end a sleeve early are its kill switches: a 25% drawdown, a 10% loss between marks or stale data.

That discipline is the hardest part of the plan. A good quarter tempts you to put real money in; a bad one tempts you to switch the rule off. Both reactions read noise as signal.

## A Weekly Routine

A plan only works if it runs. A routine that fits around a working week, built from the pieces above:

**Each weekday morning, one minute.** Read the brief's first line. If it says "Nothing to do today," close it. If it lists a tripped kill switch, read the reason and decide whether the data or the rule failed. Clearing a switch takes a command: `python brief.py --clear-kill`, which writes a `kill_clear` event to the ledger, so every clearing leaves a record.

**Once a week, fifteen minutes.** Run `--detail`. Read the regime lines: VIX, the yield curve, credit spreads, the S&P against its 200-day average. Note anything that moved a category, calm to normal or normal to stressed. Read each sleeve's equity and drawdown. Check the Kalshi measurement book: how many favorites won and what the book's equity did.

**Once a month, an hour.** Read one chapter of a Stage 0 or Stage 1 book. Read one crisis card from the atlas and ask which of the eight crisis signals it shows.

**Once a quarter, an afternoon.** Compare each sleeve's live numbers with its backtest using the worked example above. Rebalance real savings back to their target mix if they drifted, which is the only action the routine ever takes with real money. Check the tax-advantaged contribution totals against the year's limits.

**Once a year.** Rerun the strategy tests after a data refresh, as the system's open items ask, and read what changed.

Notice how little of the routine involves trading. That is by design, and it matches every piece of evidence in chapters 8 through 13.

## What the Plan Means for Your Own Money

If the lab's best rules cannot clear the bar, what should a person do with savings? The atlas answers in its personal finance card, and the answer is plain ([personal finance card](../05-education/E-personal.md)):

1. Budget.
2. Build an emergency fund, a cash reserve for unplanned expenses.
3. Pay off high-rate debt.
4. Capture any employer match on retirement contributions.
5. Fill tax-advantaged accounts. In 2026 the 401(k) employee limit is $24,500 and the IRA limit is $7,500, with catch-up amounts of $8,000 and $1,100 for those 50 and older.
6. Hold low-cost index funds.

Every chapter in this book points back to that list. Chapter 8: the emergency fund is what lets you sit through a drawdown without selling. Chapter 9: professional funds as a group fail to beat the market after costs, so own the market at the lowest cost. Chapter 10: the strategies that beat it did so by small margins, before taxes, with deep drawdowns of their own. Chapter 12: you cannot tell a good strategy from a lucky one in less than many years. The index fund is the strategy with a century of evidence behind it and no need to beat a luck hurdle.

The paper sleeves and the measurement book are a learning lab beside that base. They cost nothing, they produce evidence every day, and they teach you how strategies behave in real time: how a trend rule feels in a whipsaw, how carry behaves in a panic. That is worth having. It belongs next to the index fund, never in place of it.

## What to Learn Next

The atlas holds a learning path in two files: a route map from zero to quant in `05-education`, and a reading order of book cards in `12-library` ([route map](../05-education/ROUTE-MAP.md), [reading order](../12-library/READING-ORDER.md)). Both run in stages. Here is how to use them after this textbook.

### Stage 0: Money and Markets

Months 0 to 3. The why before the how. The reading order's first eight books, starting with *The Ascent of Money*, then *Lombard Street*, *A Random Walk Down Wall Street*, *The Intelligent Investor*, *Stocks for the Long Run*, *Fooled by Randomness*, *Against the Gods* and *Thinking, Fast and Slow*. The Yale ECON 252 syllabus runs beside them, and the lab's video corpus holds lectures from that course.

Three of those books map onto chapters you have read. *A Random Walk Down Wall Street* is chapter 9's efficient market case. *Fooled by Randomness* is chapter 12's luck hurdle. *Thinking, Fast and Slow* is Kahneman's account of the behavioral mistakes in chapter 9.

### Stage 1: Base Math and Code

Months 0 to 6, alongside Stage 0. *Python for Data Analysis* and Blitzstein and Hwang's *Introduction to Probability*, which comes with free Harvard Stat 110 lectures. Then *An Introduction to Statistical Learning* and Stefanica's primer on financial engineering math. MIT's 18.S096 and 15.401 courses are free online, and the corpus holds lectures from both.

This stage is where you learn to read the lab's code yourself. Everything in chapters 8 through 13 that came from the lab, every chart and every number, came from Python reading files in `lab/data/raw`.

### Stage 2 and Beyond

Months 6 to 12: finance theory, *Investments* and *Corporate Finance*, Markowitz's *Portfolio Selection*, Hull on options, and the CFA syllabus. Markets and statistics: Harris's *Trading and Exchanges*, Tsay on financial time series.

Months 12 to 24: strategy research. Chan's *Quantitative Trading* and *Machine Trading*, López de Prado's *Advances in Financial Machine Learning*, Pedersen's *Efficiently Inefficient*, Ilmanen's *Expected Returns*, Aronson's *Evidence-Based Technical Analysis*. And risk and sizing: *Fortune's Formula* on Kelly and Thorp, Thorp's own *Beat the Dealer* and *A Man for All Markets*, Taleb's *The Black Swan*, Mandelbrot's *The (Mis)behavior of Markets*, and *When Genius Failed* on LTCM.

Then specialization tracks: derivatives, market microstructure, prediction markets and sports, crypto and real assets. The prediction markets track starts with *The Signal and the Noise* and *Superforecasting* and pairs with the atlas card from chapter 11. Stage 7 runs a book a month on macro and money history, and Stage 8 on the practitioner record: *Market Wizards*, *The Man Who Solved the Market*, *More Money Than God*.

The route map's advice from the corpus applies to the order: learn the statistics before the code. Stationarity, volatility and multiple testing come first, because without them every backtest you write will fool you.

### A Practical Order for One Person

From the atlas's stages and the evidence in this book, a sequence that fits around a full life:

1. Read Stage 0's first four books while the brief runs every morning. Write down, each week, one thing the brief showed that you did not expect.
2. Work through the Python and probability books until you can load a CSV of prices and compute a drawdown yourself, by hand and then in code.
3. Reproduce one chart from this textbook from the raw data. The figure scripts read `lab/data/raw` and `lab/results`, so the inputs are on disk.
4. Read the `lab/RESULTS-100.md` tables row by row and pick one strategy to understand end to end: its paper, its card in `09-strategies/cards`, its function under `lab/strategies/`, its trial file in `results/trials/`.
5. After 90 days of sleeve marks, compare each sleeve's live Sharpe and drawdown with its backtest. You will see the standard error from chapter 12 in your own data.
6. Only then read the Stage 4 strategy books, with a working sense of how strategies fail.

## What to Never Do With Money

Every rule below comes from a result somewhere in the atlas or the lab. Each one costs nothing to follow.

**Never borrow to invest in something that can fall 50%.** LTCM ran $30 of debt per $1 of capital and lost 44% in one month ([LTCM card](../01-money-history/crises/X-1998-ltcm.md)). A 10% fall wipes out half of a 20% equity stake. The lab's system carries no leverage.

**Never put money you need within a few years into stocks.** The US market fell about 84% from 1929 to 1932 and took fifteen years to regain its peak. It fell about 50% from 2007 to 2009. Keep the emergency fund in cash.

**Never bet more than half Kelly, and bet nothing without a proven edge.** On a 55% even-money coin, betting twice the Kelly fraction turned a winning game into a break-even one ([Kelly card](../04-quant/Q-kelly.md)). Kelly with no edge says bet zero, which is why the lab's target weight for any unproven signal is zero.

**Never buy prediction market longshots.** At Pinnacle's close, bets under a 10% chance lost about 23 cents per dollar. The lab's system writes it as a rule: never buy Kalshi longshots ([trading system](../07-system/SYSTEM.md)).

**Never trust a backtest without its trial count, its costs and its out-of-sample period.** The lab's own winner, the bitcoin trend rule, went from pass to fail when the count rose from 44 to 317 ([lab results](../lab/RESULTS-100.md)).

**Never trust a profit figure you cannot audit.** No video in the 164-video corpus shows audited live profit and loss, and unverified figures arrive beside paid communities ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

**Never let an AI model place orders on its own.** No study shows an LLM agent beating a passive benchmark live after costs, and in the Alpha Arena contest four of six models lost money in two weeks ([LLM agents frontier card](../13-frontier/llm-agents-trading.md)). Every live order in the lab's system waits for a human.

**Never keep more at one crypto venue than you could lose overnight.** FTX and Terra are on the crisis list. Professional market makers cap any one venue at 30% of their equity.

**Never time the market on valuation alone.** CAPE predicted lower decade returns from expensive starts and failed as a timing rule: switching out at high CAPE earned 7.7% a year against 9.9% for staying in ([trading system](../07-system/SYSTEM.md)).

**Never trade a lot.** The most active households earned 11.4% a year while the market earned 17.9%. A 10-day bitcoin rule that made 60% a year before costs lost 14% a year at 1% per switch.

**Never sell a loser to avoid admitting it, or keep it for the same reason.** The disposition effect costs taxes and returns ([Odean 1998](../14-papers/cards/odean-1998-are-investors-reluctant-to-realize.md)). Decide on what an asset will do from here.

**Never skip the kill switch.** Write the loss limits before the first trade, outside the strategy, and make restarting need a human.

## Questions Before Any Money Decision

The never-do list covers what to avoid. For anything new, a product, a tip, a strategy or a friend's idea, six questions from chapters 8 through 13 sort most of it:

1. **What is the worst drawdown this has had, and could I hold through it?** If the seller cannot answer, the answer is unknown, and chapter 8 says plan for the worst you can find in its history plus some.
2. **Where does the return come from?** A risk someone must bear, a service such as providing liquidity, or other people's mistakes. Chapter 10 showed the first two last longer than the third.
3. **What does it cost, all in?** Fees, spreads, taxes and the trading the strategy needs. Chapter 10's momentum example lost most of its premium to costs, and chapter 13's fast bitcoin rule lost all of it.
4. **How many other ideas were tried to find this one?** Chapter 12's luck hurdle rises with every trial.
5. **How long is the live record, and is it audited?** Chapter 12 showed a Sharpe of 0.5 needs about 16 years to reach a t of 2.
6. **What happens if the venue, the counterparty or the rule-maker fails?** FTX, the Zelensky suit market and the court fight over Kalshi each carry risks no price chart shows.

If a decision survives all six, it may be worth a small, measured test, sized the way Thorp sized his first hours at the tables. Most will not survive, which is the point of asking.

## Taxes and Venues for a New Jersey Resident

The trading system's venue notes, drawn from the access matrix, are specific to where the founder lives ([trading system](../07-system/SYSTEM.md)). Spot bitcoin trades on Coinbase or Kraken in a taxable account; the IRS treats it as property, and the wash sale rule, which blocks deducting a loss on a quick rebuy, does not apply to it under current treatment as the system records it. Kalshi is available in a taxable account only, with no IRS guidance on how event contracts are taxed and a New Jersey petition pending. Polymarket's international site blocks US users, so its prices feed the dashboard only.

Chapter 11's legal section applies too: the courts are split on whether states can regulate Kalshi's sports contracts, and the answer may come from the Supreme Court. Check the frontier card before any real money goes onto an event contract.

## Keeping the System Honest

The system has open items it lists itself ([trading system](../07-system/SYSTEM.md)):

- CAPE uses Shiller data that ends in September 2024, scaled by today's price, which overstates CAPE while earnings grow.
- The strategy run should be repeated after each data refresh, and an automated test fails if the bitcoin evidence constants drift from the results files.
- Kalshi candlestick and order book data would let the favorite and longshot rows move from indicative to tradable prices.
- Polymarket access for US residents in New Jersey is unconfirmed.

Read those as the to-do list of the system, kept in the open where anyone can check it, and as a model for how to think about any plan: write down what you do not know, and check it on a schedule.

## Key Takeaways

- The daily brief's usual first line is "Nothing to do today," and that is its main protection: no rule has earned a change to what you own.
- Warnings in the brief are weather reports from 39 gauges; 28 thresholds are the lab's own working levels, and no gauge changes a position.
- The five paper sleeves gather evidence. A sleeve needs a live Sharpe near 1.92 after five years of daily marks to pass the pooled bar, against backtest Sharpes of 0.6 to 0.8, so none is expected to reach real money.
- The base plan for real savings is the atlas's personal finance sequence: emergency fund, high-rate debt, employer match, tax-advantaged accounts, low-cost index funds.
- Learn in the atlas's order: money and markets first, then probability and Python, then theory, then strategy research. Statistics before code.
- The never-do list comes from the evidence: no leverage on volatile assets, no longshots, no unaudited profit claims, no AI in the order path, no frequent trading, no strategy without its trial count.

## Go Deeper

- [Trading system](../07-system/SYSTEM.md): the sleeves, kill switches, promotion gates and venues in full.
- [Sample brief](../07-system/SAMPLE-BRIEF.md): the default and detail views from a live run.
- [Reading order](../12-library/READING-ORDER.md): every book card by stage, with free legal copies where they exist.
- [Route map](../05-education/ROUTE-MAP.md): the zero-to-quant path with courses beside the books.
