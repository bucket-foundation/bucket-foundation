# Chapter 12: Quant Trading Explained

## The Lab's Own Winner

In its first round of tests, the lab ran 44 trading rules through a statistical filter built to catch lucky results. One rule came out on top: hold bitcoin when its daily price sits above its 50-day average, hold cash otherwise. Its Sharpe ratio over the test period was 1.39. After adjusting for the fact that 44 rules had been tried, its score on the filter, the deflated Sharpe ratio, came out at 0.98. The bar was 0.95. It passed. It was the one rule the lab could call evidence of skill ([lab results](../lab/RESULTS-100.md)).

Then the lab kept testing. It built 100 strategies from published papers, logged every variant it ran, and ended with a registry of 317 trials. It reran the same bitcoin rule through the same filter, now told the truth about how many ideas had been tried. The deflated Sharpe fell to 0.75 against the full registry and to 0.18 against the 16 crypto trials alone. The ether version of the rule fell from 0.95 to 0.60. The rule had not changed. Its returns had not changed. Only the true count of how many other things had been tried changed, and that alone moved it from pass to fail.

The trading system now carries that rule as "tracked in the brief, no paper capital," with a confidence of Low and no path to promotion ([trading system](../07-system/SYSTEM.md)).

That story is the whole of quant trading in miniature, and the lab chose to tell it about its own best result before anyone else could. You test ideas on history. Some look great. The more ideas you test, the more of the great-looking ones are luck. Knowing how to tell the difference is the core skill, and most people who sell trading systems skip it.

## What Quant Trading Is

Quantitative trading means making trading decisions with explicit rules, written as code, tested on data. A discretionary trader looks at a chart and decides. A quant writes down the decision rule first, so the computer can apply it to every day in history and report what would have happened.

The YouTube synthesis finds that every bot build that reached a broker shares five layers ([YouTube synthesis](../06-youtube/SYNTHESIS.md)):

- **Data**: prices and other inputs, from free daily bars to paid tick feeds.
- **Signal**: the rule that says buy, sell or hold. Rules such as a 200-day filter or RSI dips; statistical models such as cointegration; machine learning such as random forests.
- **Sizing**: how much to put on. Kelly as a ceiling, half or quarter Kelly in practice, volatility targeting, 1% risk per trade.
- **Execution**: getting the orders filled at a good price.
- **Risk**: hard limits outside the strategy code that can block or cancel orders. The serious builds add monitoring with a kill switch.

The first job comes before any of that touches money: deciding whether the signal is real.

## The Backtest

A backtest replays history with your rule. You feed in the prices up to each day, let the rule decide what it would have held, and record what that holding earned the next day. Add up the days and you get an equity curve, a line showing what $1 would have become, along with a compound growth rate, a volatility, a Sharpe ratio and a maximum drawdown.

A backtest is easy to write and easy to fool. The lab's method table lists the choices it had to make to keep its own backtests clean ([lab results](../lab/RESULTS-100.md)):

- **Signal timing.** Weights set at the close of day t earn the return of day t+1. A rule that uses today's close to decide today's trade has seen the future.
- **Fitted forecasts** train only on data that ended on or before the forecast date.
- **Costs.** Every trade pays: 5 basis points for index ETFs, 10 for Binance crypto, 25 for Coinbase, Kalshi's fee formula plus a cent of spread, and haircuts of 8 to 150 basis points a month for stock strategies by trading frequency.
- **Cash.** Idle money earns the Treasury bill rate, and Sharpe is measured over that rate.
- **Benchmark.** Any rule that switches between one asset and cash is compared with holding the asset over the same dates.

Each of those guards a known way backtests lie.

## The Ways a Backtest Lies

**Look-ahead bias** is using information you would not have had at the time. The obvious form is trading on today's close before the close happens. The subtle forms hide in the data. Company earnings get revised after they are first reported; using the revised number in a backtest uses information from months later. The lab's yield-gap rule lags Shiller's earnings by six months for this reason, and adds a month more because Shiller's prices are monthly averages. A video in the corpus warns that a popular library's hidden Markov model `predict` function peeks at future data, and that the forward algorithm should be used instead. Multi-timeframe indicators can repaint, changing past values once new bars arrive ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

**Survivorship bias** is testing on the assets that survived. If you backtest a stock rule on today's S&P 500 members, you have left out every company that went bankrupt or got dropped from the index. The ones left are winners by construction. Two videos in the corpus name this as a common way backtests inflate.

**Cost blindness** ignores the price of trading. Mean reversion dies on spread. A correct call on the middle price can lose to the spread. A rule that trades daily hands 25% of its profit to costs in one builder's account. Part Time Larry replicated an overnight SPY strategy in the LEAN engine and turned a claimed beat of buy and hold into a loss once Interactive Brokers fees were included ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). Chapter 10 showed momentum's 8.8% gross premium shrinking to about 1% net.

**Overfitting** is tuning a rule to the noise in one history. Pick a 47-day moving average instead of a 50-day one because 47 did best on the test data, and you have learned something about that data's random wiggles and nothing about the future.

**Multiple testing** is overfitting across ideas. You do not tune one rule; you try a hundred rules and report the best. This is the largest problem in the field and the subject of most of this chapter.

## In Sample and Out of Sample

The basic defense is to split history in two. The **in-sample** period is the data you used to find and tune the rule. The **out-of-sample** period is data the rule never saw while you built it. A rule that worked in sample and keeps working out of sample has passed a real test. A rule that only worked in sample was fitted to noise or to a world that changed.

The lab sets its split at the end of the year the strategy's paper was published, and wrote each split date into the code before the first run. Everything before is in sample, where the original authors found the pattern. Everything after is out of sample, where the pattern had to survive on its own and against the money that read the paper ([lab results](../lab/RESULTS-100.md)).

![Most points fall below the line](figures/12-1-is-vs-oos.png)

This chart plots every trial in the lab's registry with valid prices: Sharpe in sample on the horizontal axis, Sharpe out of sample on the vertical. If the in-sample result carried forward, points would sit on the dashed diagonal. Of the 312 plotted trials, about 82% fell below it. The median in-sample Sharpe was about 0.37. The median out-of-sample Sharpe was about 0.05. The cloud of points sits mostly to the right of zero and slumps down toward zero on the vertical axis.

That slump is the single most important picture in quant finance. Things that look good on the data you searched look worse on data you did not.

## The Winner's Curse in Published Research

The lab's equity tests use the Chen-Zimmermann library, a replication of 212 published stock-return predictors with their long-short return series. The lab picked the 40 with the highest in-sample t-statistics to report in its 100-strategy table. That choice is itself a selection on the in-sample result, so the lab measured how much the selection inflated them ([lab results](../lab/RESULTS-100.md)):

| Group | Median Sharpe in sample | Median Sharpe after publication |
|---|---|---|
| The 40 picked for the table | 0.77 | 0.17 |
| All 212, no selection | 0.35 | 0.02 |
| The 172 left out | 0.31 | 0.00 |

All figures are net of costs. The 40 picked for their in-sample strength lost about four-fifths of their Sharpe after publication. Part of that fall is the winner's curse: picking the best in-sample numbers picks the luckiest. Part is real decay from publication, which chapter 10 covered. The full 212, with no selection by the lab, went from 0.35 to 0.02: from a modest edge to nothing. Seven of the 40 and 25 of the 212 kept an out-of-sample t-statistic of 2 or more.

López de Prado, in a talk in the corpus, estimates about 83% of the factors in a 212-factor database are false discoveries ([factor models card](../04-quant/05-factor-models.md)). The lab's numbers do not prove that figure, and they sit close to it.

## The Arithmetic of Luck

Why does testing many ideas produce false winners? Because the Sharpe ratio is an estimate, with error, and the best of many noisy estimates is biased upward.

Start with one rule that has no edge at all. Its true Sharpe is zero. Its measured Sharpe over a backtest will land somewhere around zero: maybe +0.3, maybe -0.2, depending on luck. Now run 317 such rules. Their measured Sharpes spread out like a bell curve around zero. The best of them will sit far out in the right tail by pure chance.

Bailey and López de Prado gave a formula for how far out ([backtest card](../04-quant/Q-backtest.md)). For N independent trials whose Sharpe estimates vary across trials with variance V, the expected best Sharpe under the null of no skill is

SR0 = sqrt(V) x E[max of N standard normals]

and the expected maximum of N standard normals is approximately

(1 - γ) x Φ^-1(1 - 1/N) + γ x Φ^-1(1 - 1/(N e))

where γ is the Euler-Mascheroni constant, 0.5772, Φ^-1 is the inverse of the normal distribution, the function that turns a probability into a number of standard deviations, and e is 2.718.

![Try enough zero-edge strategies and one looks great](figures/12-2-luck-hurdle.png)

### Worked Example: The Luck Hurdle for 317 Trials

The lab's registry holds N = 317 trials. The variance of annual Sharpe across every trial with valid prices is V = 0.166 ([lab results](../lab/RESULTS-100.md)).

Step one: 1 - 1/N = 1 - 1/317 = 0.99685. The number of standard deviations that leaves 0.315% in the upper tail is about 2.73.

Step two: 1 - 1/(N e) = 1 - 1/(317 x 2.718) = 1 - 1/862 = 0.99884. The standard deviations for that tail: about 3.05.

Step three: combine. (1 - 0.5772) x 2.73 + 0.5772 x 3.05 = 0.4228 x 2.73 + 0.5772 x 3.05 = 1.154 + 1.760 = 2.914.

Step four: scale. sqrt(0.166) = 0.407. 0.407 x 2.914 = 1.19.

So among 317 strategies with no edge at all, the best is expected to show an annual Sharpe of about 1.19. The lab's summary file records 1.186. Compare that with the market's own Sharpe of about 0.45 over a century, and with the best strategies the lab found, around 0.6 to 0.8 out of sample. Luck alone, across 317 tries, beats them.

The chart shows how fast the hurdle rises. With 10 trials, luck's best is about 0.64. With 100, about 1.03. With 1,000, about 1.33. A video in the corpus makes the same point with a different spread: with 1,000 random trials, the expected best Sharpe is about 3 ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

Step five: the deflated Sharpe. The deflated Sharpe ratio asks how likely it is that a strategy's measured Sharpe beats that luck hurdle, given the length of its record and the shape of its returns, including skew and fat tails. A deflated Sharpe of 0.95 means about a 95% chance the true Sharpe is above what luck alone would produce. The bitcoin rule's measured Sharpe of 1.39 was well above the 44-trial hurdle and only modestly above the 317-trial hurdle of 1.19, so its deflated Sharpe fell from 0.98 to 0.75.

## Why Counting Trials Is Hard

The deflated Sharpe needs the true number of trials. That number is almost always undercounted.

The lab's limits section confesses its own undercount ([lab results](../lab/RESULTS-100.md)). Bet sizing changed once, from equal weekly exposure to 1% per bet. Three calculations were repaired after a first run. The minimum data on each side of a split changed from 20% of the sample to three years. None of those changes added an entry to the registry, so the trial count of 317 is a floor. A researcher who tried a rule, looked at the result, adjusted something and tried again has run two trials, whether or not either got written down.

The same section notes how the trial pool shaped the hurdle. The first draft showed the bitcoin rule's pooled deflated Sharpe at 0.30. When the surebet trials left the pool for having untradable prices, the cross-trial variance fell from 0.279 to 0.166 and the luck hurdle from 1.54 to 1.19, and the bitcoin rule's score rose to 0.75. Small choices about which trials count move the result. A lab that reports these swings is doing the job. A trading course that reports only its best backtest has hidden all of them.

The YouTube synthesis gathers the practitioner rules for clean testing. Log every independent trial and use the deflated Sharpe. Chan, Wong, Schultz and Bergstrom each state the same guard set: few parameters, walk-forward testing, checks that small parameter changes do not destroy the result, and Monte Carlo reshuffles. Asness requires theory, out-of-sample time and out-of-sample markets. Harvey, Liu and Zhu ask for a t-statistic above 3 on any new factor ([factor zoo card](../13-frontier/factor-zoo.md)).

## Pooled and Family Tests

The lab runs the deflation test two ways, and the difference explains why its best strategies are labeled the way they are ([lab results](../lab/RESULTS-100.md)).

The **pooled** test uses all 317 trials and one variance. It is blunt. Daily crypto rules, century-long equity sorts and weekly bets all go into one bucket, and a high-variance class such as crypto, with a cross-trial variance of 0.841, raises the bar for low-variance classes. The 235 equity trials dominate the count.

The **family** test runs the same math inside one asset class, with that class's own trial count and variance. It has the opposite fault. A class with few trials has a noisy variance and a low bar. Technical analysis has three trials and a cross-trial variance of 0.013, so its luck hurdle is only 0.10.

The family hurdles show how much the asset class matters. Sports betting trials, with a cross-trial variance of 3.982, have a luck hurdle of 2.10: wild returns produce wild false winners. Crypto's 16 trials give a hurdle of 1.65. Equities, with 235 trials and a variance of 0.087, give 0.83. ETFs and macro, with 35 trials, give 0.34. A Sharpe of 1.0 means a lot in a calm family and little in a wild one, which is why a bitcoin rule with a Sharpe of 1.39 still fails its own family test.

The lab's advice: read the two together. Its three best rules, the Fed model and the two moving average rules, pass family deflation at 1.00 and pooled deflation at 0.00. They beat luck inside a small, calm family and fail the blunt test.

## What the 100-Strategy Test Found

Here is the result in plain words. The lab took 100 published trading strategies across stocks, ETFs, futures, bonds, credit, currencies, commodities, crypto, prediction markets and sports betting. It replicated each one on data it holds, charged realistic costs and split each at its publication year ([lab results](../lab/RESULTS-100.md)).

**Zero of 100 passed the full bar.** The bar, called Survived, needs all four of these:

1. An out-of-sample Sharpe above zero with a t-statistic of 2 or more.
2. An out-of-sample Sharpe above buy and hold, where a benchmark applies.
3. Prices a retail account can trade.
4. Positions the lab built itself from data it holds.

Plus a pooled deflated Sharpe of 0.95 or more.

![The 44 lab-built rules, plus the scored outsiders](figures/12-3-verdicts.png)

The 100 split into three groups:

**44 built from prices the lab holds.** Of those, 3 held out of sample and passed deflation inside their own asset class: the Fed model and the two moving average rules. 1 held with neither deflation passed: currency carry. 18 lost money after their split date. 13 made money and trailed buy and hold. 9 stayed positive with an out-of-sample t under 2.

**52 replay published return series**: the 40 Chen-Zimmermann stock signals and 12 Ken French sorts, less a cost haircut. The lab never built those portfolios from stock-level data, and 5 need paid analyst or option data. They are scored and cannot count. One, the option smile slope from Yan 2011, cleared the pooled statistics with a deflated Sharpe of 0.99 and an out-of-sample Sharpe of 1.00. The lab holds no option data and never built the signal, so it counts for nothing. Six more held out of sample with weaker deflation.

**4 rest on prices that cannot be shown tradable**: the two Kalshi rows, football surebets and a spot commodity momentum proxy.

The scorecard by family tells the same story. Median in-sample Sharpe across all 100: 0.49. Median out-of-sample: 0.11. Equities fell from a median of 0.63 to 0.06. Rates went from 0.30 to -0.16. Crypto went from 0.09 to 0.07. Technical analysis held up best, from 0.77 to 0.56, and that is where two of the four held rules live.

The trading system turns this into policy. The lab now runs the four held rules plus the bitcoin trend rule as paper sleeves with $1,000 of pretend money each, to gather live evidence. Chapter 14 explains why none of them is expected to graduate to real money.

## Testing the Tester

A backtester is code, and code has bugs. A bug that leaks future data into the past makes every strategy look better. The lab guards against this with 225 automated tests ([lab results](../lab/RESULTS-100.md)). The key one reruns 60 hand-built strategies, five Chen-Zimmermann series and the 44 earlier trials with the data cut off at three dates each. Weights up to the cut, and returns before it, must match the full run to nine decimal places. If a strategy's past decisions change when the future is deleted, it was using the future. Three deliberately planted leaks must fail the same check, to prove the check works.

A builder in the corpus describes the same practice: plant a known 1% edge, feed pure noise, and confirm a look-ahead guard trips before trusting any result ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). Jane Street's "fill too good" alert catches the live version of the problem: when a trade does unexpectedly well, the alert asks whether the market data was stale. The same check suits a backtest that reports unexpectedly high profit. When a result looks too good, assume a bug until you find otherwise.

## Statistical Error in a Sharpe Ratio

One more piece of arithmetic explains why years of data prove less than they seem to.

A Sharpe ratio estimated from data has a standard error, a measure of how far the estimate is likely to sit from the truth. For roughly normal returns, the standard error of an annual Sharpe estimated from T years of data is about 1 / sqrt(T). The trading system uses the Lo 2002 version, sqrt((1 + SR^2 / 2) / n) per period ([trading system](../07-system/SYSTEM.md)).

### Worked Example: How Long to Prove a Sharpe of 0.5

Suppose a strategy has a true Sharpe of 0.5, about the stock market's own. How long a record before its t-statistic reaches 2, the traditional bar?

The t-statistic is the Sharpe divided by its standard error: t = SR x sqrt(T).

Set t = 2 and SR = 0.5: 2 = 0.5 x sqrt(T), so sqrt(T) = 4 and T = 16 years.

Sixteen years of live results to show, at the most basic level, that a stock-market-quality strategy is not luck. For a Sharpe of 1.0, T = 4 years. For 0.3, T = 44 years. And that is before any adjustment for multiple testing, which raises the bar further. López de Prado shows in the corpus that the Sharpe estimator's error can reach 400 to 500 percent in variance when returns are autocorrelated and fat-tailed ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

This is why the lab's 90-day paper gate shows only that a rule runs, the sign is right and the drawdown held. At 90 calendar days of daily marks, the standard error of an annual Sharpe is about 2.0 ([trading system](../07-system/SYSTEM.md)). A strategy with a true Sharpe of 0.7 could show anything from -3 to +4 over that span.

## Inside One Held Rule

The rules that held are worth reading closely, because their details show what a careful replication involves and how thin the margin is.

Take the 50/200-day moving average crossover. The rule comes from Brock, Lakonishok and LeBaron's 1992 study in the Journal of Finance, which found buy signals on the Dow from 1897 to 1986 followed by higher returns than sell signals ([lab results](../lab/RESULTS-100.md)). The lab's version: hold the US equity index when its 50-day average sits above its 200-day average, hold Treasury bills otherwise, pay 5 basis points per unit traded. The data starts in March 1927. The split is the end of 1992, the paper's year.

Full sample: a compound growth rate of 8.8% a year, volatility of 12.6%, a Sharpe of 0.49, a maximum drawdown of 62%, about half a round trip a year. In sample, before 1993: a Sharpe of 0.42. Out of sample, after: 0.63, against 0.52 for holding the market over the same dates, with a t-statistic of 3.6. Pooled deflated Sharpe 0.00. Family deflated Sharpe 1.00.

Read that line by line. The rule did better after publication than before, the opposite of the usual decay. It beat holding the market by 0.11 in Sharpe. Its t-statistic of 3.6 clears the traditional bar of 2. Inside the technical analysis family, three trials with low variance, it beats luck by a wide margin. Against the 317-trial pool, its Sharpe of 0.63 is far below the 1.19 luck hurdle, and it fails.

Which test is right? Both measure something. The family test says that among moving average rules on one index, this one is unlikely to be pure chance. The pooled test says that a researcher who tried 317 things and found this one has not shown it beats what luck would hand him. The rule also carried a 62% drawdown somewhere in its history, a fall most people would abandon. The lab's answer is to run it on paper and gather evidence, which is the most anyone can say with confidence.

## Other Kinds of Quant Trading

The strategies in the 100-strategy run are mostly slow: monthly or daily rebalancing, held for weeks or months. Two other kinds of quant trading appear in the atlas, and both are harder for an individual.

**Statistical arbitrage** trades pairs or baskets of related assets whose prices tend to move together, buying the one that fell behind and selling the one that ran ahead. The lab tested a bitcoin and ether pairs version, entering when the 60-day z-score of their price ratio hit 2 and exiting at 0. It lost 8.6% a year with an out-of-sample Sharpe of -0.28 ([lab results](../lab/RESULTS-100.md)). Pairs profits in US stocks collapsed after prices moved from fractions to decimals, which shrank the gaps pairs traders lived on ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

**Market making** posts both a bid and an ask and earns the spread, as chapter 9 described. It depends on speed, fees and avoiding traders who know more. The synthesis records that Stoikov's own test of the Avellaneda-Stoikov market making model on bitcoin lost money, and a variant crashed mid-day. Wintermute, a crypto market maker, says more than 80% of its 2019 trading profit went to exchange fees. Adverse selection, being picked off by better-informed traders when your quotes go stale, recurs in every account.

Both kinds also carry operational risk that a slow strategy mostly avoids. Knight Capital lost money in minutes from a bad software deploy; the corpus gives two figures, about $40 million in 35 minutes in one talk and about half a billion dollars in 45 minutes in another. Mizuho's one-yen order cost 27 billion yen. The synthesis's summary: operational mistakes lose money faster than model error ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

## Machine Learning in the Loop

Machine learning makes overfitting easier. A model with thousands of parameters can memorize the noise of any history. The practitioner consensus in the corpus is to add machine learning after a rules-based edge exists, as a filter or for sizing. Chan uses it to filter and size a base strategy and reports no pure machine learning alpha success. López de Prado's meta-labeling does the same: a first rule picks the direction, and a model decides whether to take each trade and how big ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

The validation tools are stricter too. The backtest overfitting card lists purged and embargoed cross-validation, which removes data near each test period so labels that overlap in time cannot leak, and combinatorially purged cross-validation, which tests many train and test splits instead of one ([overfitting card](../04-quant/11-backtest-overfitting.md)). One historical path, López de Prado argues, overstates evidence.

One positive report stands out: a single deep learning model pooled across many stocks' order-book data beat per-stock models and held up more than a year out of sample. Another: Marchenko-Pastur denoising, a method from random matrix theory, cut estimation error in a covariance matrix by 90 to 94 percent in one test. Both are reports from talks, unaudited. Chapter 13 covers language models.

## The Gap Between Backtest and Live

Even a clean backtest is a forecast. Live trading adds slippage, outages, fills at worse prices than the model assumed, and a market that has moved on since the test data ended. The corpus is full of reports of the gap ([YouTube synthesis](../06-youtube/SYNTHESIS.md)):

- Humbled Trader's bot ran "meh" next to its TradingView backtest.
- Chan says nearly every one of his early models failed live.
- DaviddTech reports that about 400 of 2,000 strategies survive incubation, months on live data before capital; the synthesis marks it unverified.
- An agent factory builder incubates strategies forward before trading because, he says, 99 percent fail live.
- A fund manager treats the backtest as a final check and a tool to compare execution assumptions, and reconciles it against live trading every period.

Ed Thorp's habit, from a talk in the corpus, is the right frame for reading live results: judge a drawdown against a known mechanism and against the range luck can produce ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). A strategy with a backtest Sharpe of 0.7 can lose money for two straight years by chance. Abandoning it then may be a mistake, and keeping it may be one too. The only defense is to decide in advance what result would make you stop, write it down, and size small enough that waiting is affordable. The lab writes those limits into code: a 25% drawdown or a 10% loss between marks shuts a sleeve down, whatever its backtest said.

## The Consensus Build Order

The YouTube synthesis gathers the order the serious builders agree on ([YouTube synthesis](../06-youtube/SYNTHESIS.md)):

1. Learn the statistics before the code: stationarity, volatility, multiple testing.
2. Clean data with bid and ask prices, survivorship-free universes and point-in-time fields.
3. Simple rules, costs included, one locked out-of-sample test. One builder locked 2025 onward, tested once, and saw 7 of 44 sleeve ideas pass.
4. Count trials and deflate the Sharpe.
5. Paper trade for at least a month, then size small.
6. Hard risk limits outside the strategy, half Kelly or less.
7. Add machine learning as a filter or for sizing after a rules edge exists.
8. Run several uncorrelated strategies and cut the ones that decay.

The lab follows steps 1 through 6 and has stopped at 5: paper trading, with no real money, because no strategy has cleared step 4 on the pooled bar.

## Key Takeaways

- A backtest replays history with a rule. It lies through look-ahead, survivorship, ignored costs, overfitting and, above all, testing many ideas and keeping the best.
- Out of sample is the test that matters. Across 312 of the lab's trials, the median Sharpe fell from about 0.37 in sample to about 0.05 after the split, and about 82% of trials did worse after.
- Luck has a measurable size. Among 317 zero-edge trials, the best is expected to show a Sharpe of about 1.19, higher than any strategy the lab built.
- The 100-strategy test found zero survivors. Four lab-built rules held out of sample, three of them passing only inside their own asset class, each beating buy and hold by a small margin.
- Proving a Sharpe of 0.5 takes about 16 years of record at the basic t of 2. Short track records prove almost nothing.
- Count every trial, test the tester with planted leaks, and treat a result that looks too good as a bug until proven otherwise.

## Go Deeper

- [Backtest card](../04-quant/Q-backtest.md): the deflated Sharpe ratio, derived step by step.
- [Backtest overfitting card](../04-quant/11-backtest-overfitting.md): the papers on overfitting probability and purged cross-validation.
- [Lab results](../lab/RESULTS-100.md): all 100 strategies, the method table, the deflation tables and the limits.
- [Factor zoo](../13-frontier/factor-zoo.md): the published debate on how many factors are real.
