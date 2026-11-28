# Chapter 13: AI and Trading Bots

## Alpha Arena

In late 2025 a company called Nof1 ran a contest it named Alpha Arena. It gave six large language models, the kind of AI system behind ChatGPT and Claude, $10,000 each of real money and let them trade crypto perpetual futures on an exchange called Hyperliquid. Perpetual futures are contracts that track a coin's price with leverage and no expiry date. The models made their own decisions, in public, for about two weeks.

The results, as the frontier card records them: Qwen3-Max, a model from Alibaba, returned 22.32% over the two weeks and topped the table. Four of the six models lost money. GPT-5 lost about 63%. Nof1 itself said the early results might reflect luck, and that trading costs dominated profit and loss ([LLM agents frontier card](../13-frontier/llm-agents-trading.md)).

Read those three facts against chapter 12, the chapter on testing. Six trials. Two weeks. A winner with a 22% gain. Chapter 12's arithmetic says a two-week record proves almost nothing: the standard error of an annual Sharpe estimated from two weeks of data is enormous. Six trials of zero-edge strategies will produce a best and a worst by chance alone. And costs ate the rest. The contest was a fair demonstration of something, mostly that the AI models of 2025 were no better at short-term crypto trading than chance, and several were much worse.

AI is the most hyped tool in trading today, and the corpus of 164 videos the lab studied has a lot to say about it. Builders on YouTube report what worked and what broke. Researchers have published tests. The picture they paint is consistent, and it differs from the advertising.

The lab's video corpus is large enough to see patterns across builders. Its synthesis covers 164 trading and finance videos; one later run alone added 81 videos and 66.6 hours, including 43 lectures, 26 practitioner interviews and 12 builder videos. Every claim in it carries a video id and a timestamp, so any line below can be traced to the minute someone said it ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). The corpus has gaps it names itself: no video shows audited live profit and loss, and every profit figure from a builder is self-reported.

## Three Kinds of AI in Trading

The word AI covers several different tools, and they do different jobs.

**Classical machine learning** means statistical models that learn patterns from data: random forests, gradient boosting, clustering, neural networks such as LSTMs that read sequences. Quant firms have used these for decades. Chapter 12 covered how they make overfitting easier and how practitioners use them to filter or size trades from a simpler rule.

**Reinforcement learning** trains an agent by trial and error to maximize a reward, the way a program learns a video game. In trading it shows up mostly in order execution: when to send an order, in what size, to get the best fill ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

**Large language models**, LLMs, read and write text. They can summarize a news story, score whether a headline is good or bad for a stock, write code, or act as an "agent" that calls tools and makes decisions in a loop. This is the kind of AI the 2025 and 2026 hype is about, and the kind this chapter spends most of its time on.

## What the Research Says About LLMs

The atlas cards on LLM agents split the published evidence into two camps ([LLM agents card](../04-quant/14-llm-ai-agents.md), [LLM agents frontier card](../13-frontier/llm-agents-trading.md)).

**Reading the news works, for a while.** Alejandro Lopez-Lira and Yuehua Tang asked in 2023 whether ChatGPT could forecast stock price movements. GPT-4 scored headlines as good or bad news for a stock. On headlines published after the model's training cutoff, so the model could not have seen what happened next, the scores predicted next-day price drift. The card adds the key caveat: returns decline as adoption rises. Once many traders run the same model on the same headlines, the drift gets traded away within the day.

**Trading agents look good on short tests and fade on long ones.** TradingAgents, a 2024 framework, gives separate LLM roles to an analyst, a bull researcher, a bear researcher, a trader and a risk manager, and reports gains on a short backtest window. FinMem, from 2023, gives an agent layered memory. FinAgent, from 2024, reads charts and text together. Then the longer tests arrived. FINSABER, in 2025, ran LLM strategies across two decades and over 100 stock symbols and found their advantages deteriorated. StockBench, also 2025, ran agents in a contamination-free live window and found most LLM agents fail to beat buy and hold, and that a model's skill at answering finance questions did not carry over into trading.

The frontier card's evidence table summarizes six studies and the Alpha Arena contest. The positive results are short windows, news sentiment and infrastructure. The negative results are long windows, broad universes and live trading. The open question at the bottom of the card is the bar any future claim has to clear: no peer-reviewed study shows an LLM agent with audited live returns above a passive benchmark after costs.

## The New Leak: A Model That Read the Future

LLMs add a new kind of look-ahead bias to backtesting. A model trained on text up to 2024 has read news, earnings reports, analyst notes and market commentary through 2024. Ask it in a backtest whether a 2022 headline is good for a stock, and it may already know what the stock did next. It read about it.

Paul Glasserman and Caden Lin studied this in 2023. In-sample LLM sentiment backtests carry look-ahead and distraction bias, and anonymizing the firm names helps ([LLM agents card](../04-quant/14-llm-ai-agents.md)). The backtest overfitting card names it as its open question: LLM backtests add a new leak, since the model may have read the future in pretraining ([overfitting card](../04-quant/11-backtest-overfitting.md)).

That is why Lopez-Lira and Tang tested only post-cutoff headlines, and why StockBench and the frontier card's settlement criteria insist on benchmarks run after the model's training cutoff. Any LLM trading backtest that runs over a period before the model's cutoff should be read as contaminated until proven otherwise.

## What Builders Do With LLMs

The YouTube synthesis records how builders in 2025 and 2026 use these tools in practice. The pattern is uniform: LLMs write the code and stay out of the order path ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

- AI Pathways has Claude write the trading system, while the AI layer only reads Fed statements and nudges the core allocation, because that part cannot be backtested.
- Roman Paolucci wires GPT-4 in as a portfolio commentator with no authority to trade.
- DaviddTech runs parameter searches on a server-side backtester, called from the LLM through MCP, a protocol that lets a model call outside tools, so the model spends no tokens on the search itself.
- A builder of an MCP trading tool says AI trading is a poor fit because of latency: language models take seconds to respond, and markets move in milliseconds.

The reliability reports explain why. Jared Broad reports that raw GPT-4 strategy code ran in a backtest only about 25% of the time; the synthesis flags it as a vendor claim. Ernest Chan says ChatGPT's answers on finance are about half wrong, and that it gave him a wrong rule for annualizing returns. A builder using ChatGPT to replicate a paper got a summary, a diagram and working code, then found the test covered only 2020 to 2024 and that the volatility bands in the chart were invisible until rescaled.

Chan's guidance is the clearest: use generative models for risk and for data scarcity, and keep return prediction to explainable models. A generative model can estimate the shape of the data itself, which lets it flag inputs it has never seen and simulate regime-conditioned scenarios that a backtest cannot supply. Those are risk jobs. Predicting tomorrow's return is the job where its errors cost money directly.

One productivity claim stands out. John Griffin, in a talk in the corpus, says an agentic system reproduces a finance paper and runs an out-of-sample test in two to three hours, against six to eight weeks by hand ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). That claim fits the lab's own history: its 100-strategy run is exactly that kind of work, done with AI assistance at a scale one person could not reach by hand. The speed-up is real for research. It also raises the risk chapter 12 described: faster testing means more trials, and more trials mean a higher bar for any one result.

## The Architecture of a Bot That Survives

Every bot in the corpus that reached a broker shares five layers, and the serious ones add a sixth ([YouTube synthesis](../06-youtube/SYNTHESIS.md)):

| Layer | Job | What builders used |
|---|---|---|
| Data | Prices and inputs | yfinance for free research; Alpaca, Databento or Interactive Brokers for live; Polymarket and Kalshi APIs for event contracts |
| Signal | Buy, sell or hold | 200-day filters, RSI dips, momentum; cointegration; random forests and LSTMs |
| Sizing | How much | Kelly as a ceiling, half or quarter in practice, volatility targeting, 1% risk per trade |
| Execution | Getting filled | Paper accounts first, market-on-open queues, maker orders on prediction markets |
| Risk | Veto power | Circuit breakers outside the strategy code: daily loss halts at 2 to 5%, a peak drawdown stop at 10%, block files a human must delete, idempotent order ids, broker reconciliation |
| Monitoring | Watching | Telegram alerts, dashboards, weekly reviews, quarterly re-selection |

The risk layer is the one that separates a hobby from a business. Its defining trait is that it lives outside the strategy. If the strategy has a bug that wants to buy everything, the risk layer has its own code, written separately, that says no.

The professionals describe the same structure. Jane Street describes independent risk checks written by different teams, event alerts and a rule that it does not trade without monitoring. Optiver treats safety as getting out first and diagnosing second. The synthesis draws the conclusion: both support a risk layer that can block orders in any AI trading bot ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

Jane Street's "fill too good" alert is worth stealing. It caught stale market data when no system health alert fired: trades were going through at prices that were too favorable, because the prices the system was trading against were old. Any bot that reports unexpectedly high profit should trigger the same question.

## What Builders Reported Working

The synthesis lists what the builders found worked, with the caveat that every profit number in the corpus is self-reported and no video shows audited live results ([YouTube synthesis](../06-youtube/SYNTHESIS.md)):

- **A locked out-of-sample test, run once.** Train on 2022 to 2024, lock 2025 onward, test once. Of 44 sleeve ideas, 7 passed.
- **Testing the backtester.** Plant a known 1% edge, feed pure noise, and confirm a look-ahead guard trips before trusting any result.
- **Incubation.** Hold strategies on live data for months before risking capital. DaviddTech reports about 400 of 2,000 survive, unverified.
- **Diversified, uncorrelated books.** Chan's fund runs seven or eight intraday strategies and one model per futures contract.
- **Volatility for sizing.** Returns are hard to predict and volatility is predictable, so set position size from forecast volatility.
- **Fee modeling.** Part Time Larry's replication of an overnight SPY strategy turned a claimed beat of buy and hold into a loss once broker fees were included.

Every item on the list is about discipline. None of them is a clever signal, and none needs an AI to carry out. The builders who lasted were the ones who distrusted their own results.

## What Builders Reported Failing

The failure list is longer ([YouTube synthesis](../06-youtube/SYNTHESIS.md)):

- **Costs and spread.** Mean reversion dies on the spread. A correct call on the middle price can still lose to it. A daily-turnover rule handed 25% of profit to costs.
- **Overfit optimization.** An unconstrained parameter search picked a degenerate result. Chan's optimized parameter did worse out of sample than a random one. A stock-screening rule's Sharpe fell from 0.8 to 0.4 when one threshold moved by one point.
- **Multiple testing.** With 1,000 random trials, the expected best Sharpe is about 3.
- **The live gap.** Humbled Trader's bot ran "meh" next to its backtest.
- **Look-ahead and survivorship.** Today's S&P 500 list inflates results. Library functions peek at future data. Indicators repaint.
- **Naive market making.** Stoikov's own test of his market making model on bitcoin lost money.
- **Leverage contagion.** Funds deleveraging together in August 2007 pushed prices against each other.
- **Operational bugs.** A missing token allowance on Polymarket blocked trades. Knight Capital lost money in minutes from a bad deploy. Exchange rate limits blocked quote updates.
- **Alpha decay.** Chan's Sharpe-3 currency model decayed within two years.

And two warnings about AI trading videos in particular. The synthesis finds that they show setup rather than results: no fills or profit and loss appear in a copy-trading tutorial or a Markov model demo. And unverified performance figures come with promotion: a 45% compound annual growth rate quoted beside a paid community, and a free prompt that leads to a paid community. A 94% win rate in one video is read as a warning, because its exits refused to realize losses: a bot that never sells a loser at a loss will show a high win rate right up until the one loss that ends it.

## A Bot Rule in the Lab's Data

The lab's bitcoin trend rule is the kind of rule a bot would run: hold bitcoin when the daily close sits above its 50-day average, hold cash otherwise. It needs one price feed and one comparison a day. The lab's Coinbase data runs from 2016 to November 2026.

![Bitcoin trend rule: the drawdowns tell the story](figures/13-1-btc-trend.png)

Over February 2016 to November 2026, holding bitcoin compounded at about 60% a year, with a worst drawdown of about 84% at the December 2018 low. The 50-day rule, charged 25 basis points per switch and earning Treasury bill interest in cash, compounded at about 75% a year with a worst drawdown of about 60%, computed from the lab's files.

That looks like a winner, and chapter 12 explained why the lab does not trust it. The full-period numbers are in sample: the 50-day length was one of several tried. Over the lab's 2020 split the rule's out-of-sample Sharpe was 0.80 against 0.45 for holding, with a t under 2, and its deflated Sharpe against the full trial registry is 0.75, under the 0.95 bar ([trading system](../07-system/SYSTEM.md)). The drawdown panel shows the other side. Even the trend rule spent long stretches 40% to 60% below its peak. A bot owner would have had to watch it do that without switching it off.

The trading system's live brief on 28 November 2026 shows the rule in action: bitcoin closed at $59,858 against a 50-day average of $74,160, 19.3% below, so the rule read OFF and the sleeve held cash ([sample brief](../07-system/SAMPLE-BRIEF.md)).

## Worked Example: How Costs Kill a Fast Bot

Bots make fast trading easy, and fast trading is where costs bite. Run the same bitcoin rule with three lookback lengths and three cost levels.

![Fast rules pay the most in costs](figures/13-2-cost-drag.png)

The lab's data gives these numbers, computed over 2016 to 2026:

| Rule | Switches a year | Growth a year at 0 cost | At 25 bps a switch | At 100 bps a switch |
|---|---|---|---|---|
| 10-day average | 62 | 60% | 37% | -14% |
| 50-day average | 18 | 84% | 75% | 53% |
| 200-day average | 7 | 61% | 59% | 51% |

Here is the arithmetic for the 10-day rule.

Step one: switches. A 10-day average sits close to the price and crosses it many times. The rule changed position about 62 times a year.

Step two: cost per switch. At 25 basis points, 0.25%, each switch costs 0.25% of the position.

Step three: yearly drag. 62 x 0.25% = 15.5% of capital a year, before compounding. The rule's growth fell from 60% to 37%, a loss of 23 points, larger than the simple product because costs compound and land on the days the rule is in the market.

Step four: at 100 basis points, 1% a switch, the drag is 62 x 1% = 62% a year. The rule's growth went from +60% to -14%. A rule that made money every year on paper loses money in an account with retail crypto costs.

Step five: the slow rule. The 200-day rule switched 7 times a year: 7 x 1% = 7% drag at the highest cost. Its growth fell from 61% to 51%. It kept most of its return because it barely traded.

The 25 basis point column is the lab's own Coinbase cost assumption. A bot that runs a 10-day rule on Coinbase gives up more than a third of its return to fees. A bot that trades every hour gives up all of it. The synthesis records the same finding from a builder: a daily-turnover rule handed 25% of profit to costs. And Wintermute, a professional crypto market maker, says more than 80% of its 2019 trading profit went to exchange fees ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

## Machine Learning That Held Up

Classical machine learning has a longer record than LLMs, and a few uses in the corpus held up better than the rest ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

**Volatility forecasting.** Returns are hard to predict. Volatility, the size of moves, clusters: calm days follow calm days and wild days follow wild days. Models such as GARCH, which forecast tomorrow's volatility from recent volatility, work well enough that several builders use them to set leverage. Range-based estimators that use the day's open, high, low and close reach an efficiency of 7.4 to 8.4 against 1 for close-to-close returns, an MIT lecture reports, meaning they need far fewer days of data for the same accuracy.

**Regime detection.** Hidden Markov models label the market as being in one of a few states, such as calm and trending or volatile and falling, and a strategy can change its behavior by state. The warning from the corpus: the common library function peeks at future data, so use the forward algorithm, which only looks backward.

**Order-book prediction.** One researcher found that a single LSTM model pooled across many stocks' order-book data beat models built for each stock alone, and held up more than a year out of sample. That is a professional result on expensive data, far from a retail tool.

**Covariance cleaning.** López de Prado's denoising and clustering methods cut estimation error in portfolio weights by 47% to 94% in Monte Carlo tests, depending on the portfolio. This is a risk tool: it makes diversification estimates more stable.

The common thread: the uses that held up predict risk, structure or execution. Direct return prediction is where the corpus records the most failures. Chan sums up his experience: he uses machine learning to filter and size a base strategy and reports no pure machine learning alpha success.

## Prediction Market Bots

Prediction markets have drawn many bot builders, since their APIs are open and their contracts are simple. The synthesis records three designs and their problems ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). A late-window scalper buys 5-minute bitcoin contracts at 95 cents in the final 35 seconds; one bad print erases a day of profit. A cross-venue bot trades the gap between Kalshi and Polymarket prices on the same 15-minute event, which closes with a half-life of about 1.5 seconds; the venues settle on different rules, so the last five minutes carry basis risk. A weather bot compares a forecasting model against Kalshi temperature buckets with a 5-cent minimum edge; its sample was too small to claim anything.

The operational lessons repeat. One builder's Polymarket bot failed because of a missing token allowance, a permission the wallet had to grant before the exchange could move its funds. Quarter Kelly is the sizing rule in the corpus for these bets. An unsourced claim in one video puts the Polymarket arbitrage window at 2.7 seconds in early 2026, down from 12.3 seconds in 2024. If that is close, a retail bot running on a home connection is competing for crumbs against faster machines. Chapter 11 covers the market side.

The lab's own prediction market bot, the measurement book, is deliberately boring: up to five favorites a day, $20 each, at the live ask, with every position written to a ledger and every trade on paper ([trading system](../07-system/SYSTEM.md)).

## A Safe Path for Building One

The consensus in the corpus gives a path for anyone who wants to build a bot without losing money learning ([YouTube synthesis](../06-youtube/SYNTHESIS.md)):

1. **Start with a rule you can state in one sentence**, such as the 200-day average rule, and backtest it with costs, a locked out-of-sample period and a buy-and-hold comparison.
2. **Test the backtester.** Plant a known edge and confirm the code finds it. Feed it noise and confirm it finds nothing. Cut the data at a date and confirm past decisions do not change.
3. **Paper trade for at least a month.** Builders in the corpus start on an Alpaca paper account or Interactive Brokers' TWS software on port 7497. Compare paper fills with the backtest's assumed fills.
4. **Write the risk layer before the first live order.** Daily loss limit, drawdown limit, stale-data check, a file a human must delete to restart.
5. **Go live small.** One percent of capital at risk per trade, or a fixed small amount. The lab caps its first live stage at $1,000.
6. **Monitor against expectations.** A Telegram message or dashboard each day showing what the bot did and what the backtest says it should have done.
7. **Use the LLM for steps 1 through 6**, writing and checking code, and keep it out of the order itself.

Each step is cheap. Skipping any one of them is how the failures in the list above happened.

## Kill Switches

A kill switch is code that shuts a strategy down when something goes wrong. The corpus treats it as mandatory. Daily loss halts at 2 to 5%. A peak drawdown stop at 10%. Block files that need a human to delete before the bot can trade again, so a bug cannot restart itself ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

The reason is speed. A human can make one bad trade. A bot can make ten thousand. Knight Capital's loss from a bad deploy, reported in the corpus at about $40 million in 35 minutes in one talk and about half a billion dollars in 45 minutes in another, came from software sending orders nobody intended. Mizuho's one-yen order cost 27 billion yen. The synthesis concludes that operational mistakes lose money faster than model error.

The lab's system has three layers of switches ([trading system](../07-system/SYSTEM.md)):

- Each paper sleeve shuts down and moves to cash on a 25% drawdown from its peak, a 10% loss between two marks, or signal data more than 5 days old. The other sleeves keep running.
- The prediction market book stops on a 5% daily loss, a 25% drawdown, a bitcoin price more than 2 days old, a missing price or an unpriced position.
- A tripped switch writes an event to the ledger and prints the reason in every brief until a human clears it with a command.

The design follows the corpus. The live version is meant to run as a separate process outside the strategy code, with broker reconciliation. And no code path submits a live order: every live trade is a recommendation that waits for a human's approval.

## Venue Risk for Crypto Bots

Most retail bots trade crypto, because crypto exchanges run around the clock and their APIs are open. That brings a risk a stock bot does not carry: the exchange itself. The crisis cards record FTX and Terra promising instant redemption against illiquid or circular assets ([crisis patterns](../01-money-history/CRISIS-PATTERNS.md)). A bot with a real edge still loses everything if the venue holding its money fails.

The professionals price this in. A crypto fund manager in the corpus treats exchange risk as a hurdle rate: a strategy earning 20% a year needs five years of assets at the venue to cover the capital at risk there. Wintermute caps its equity at 30% on any one exchange or wallet. GSR screens venues on controls and integrity and notes that the SOC 2 audit, a standard check of a firm's security controls, is rare among them. GSR also says capital parked on spot venues is costly ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

For an individual the rule follows: keep only the money a bot needs at the exchange, withdraw profits on a schedule, and treat the balance on any one venue as money you could lose overnight. The lab's trading system holds spot bitcoin on Coinbase or Kraken and carries no leverage ([trading system](../07-system/SYSTEM.md)).

## Speed Is the Professionals' Game

Many bot videos imply that automation gives an edge because a computer reacts faster than a person. Against other retail traders, it does. Against the market, it does not. Professional market makers measure their systems in microseconds, in labs built to match production, and still report that their own intuition about speed misleads them. One firm's own high-frequency profit and loss turned out to predict hour-ahead crypto returns, and it traded that information into its funding costs ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). A home bot on a rented server is far slower than any of them.

An LLM in the loop is slower still. The MCP tool builder's verdict, that latency makes AI trading a poor fit, applies to any strategy where being first matters. A retail bot's realistic edge, if it has one, lies in patience and discipline: holding a slow rule through drawdowns a person would abandon, sizing by formula instead of mood, and never skipping the risk checks. Those are things a computer does better than a person at any speed.

## Where AI Helps an Individual

Strip away the hype and AI offers an individual investor four useful jobs, each supported by the corpus.

**Writing code.** LLMs write backtests, data loaders and dashboards fast. Every 2025 and 2026 build in the corpus used one as the programmer. The code needs testing, since the vendor claim is that raw strategy code ran only a quarter of the time, and the tests themselves are code an LLM can help write.

**Reading and summarizing.** Fed statements, earnings call transcripts, research papers. The AI Pathways build lets the model read Fed statements and nudge an allocation by a small amount, within limits set by rules.

**Replicating research.** Griffin's claim of two to three hours to reproduce a paper, against weeks, describes a real gain. The lab's 100-strategy test and its trial registry are examples.

**Monitoring and explaining.** Paolucci's GPT-4 portfolio commentator has no authority to trade and explains what the portfolio is doing in plain language. The lab's daily brief does a version of this: it writes about 17 short lines a reader outside quant finance can follow.

Where AI does not help, on the current evidence, is picking trades. No study in the atlas shows audited live returns from an LLM agent above a passive benchmark after costs.

## Questions to Ask About Any AI Trading Product

The evidence above turns into a short list:

1. Are the returns live and audited, or a backtest? Every profit number in the corpus is self-reported.
2. If a backtest, does it run after the model's training cutoff? Before that, the model may have read the future.
3. How long is the record? Two weeks proves nothing. Chapter 12 showed a Sharpe of 0.5 needs about 16 years to reach a t of 2.
4. How many strategies, prompts or models were tried before this one was shown? Alpha Arena had six; the winner of six is expected to look good.
5. What are the costs, and how many trades does it make a year? A 10-day bitcoin rule loses money at 1% a switch.
6. Where is the risk layer, and who wrote it? If the AI can override its own limits, there are no limits.
7. What is being sold? A 45% growth claim next to a paid community is a sales pitch.

## Key Takeaways

- In the Alpha Arena contest, four of six AI models lost money trading crypto over two weeks; the organizer said costs dominated and the winner's 22% may have been luck.
- Published research splits: LLM news scoring predicted next-day returns on post-cutoff headlines and faded with adoption; trading agents look good on short windows and fail on long, broad and live tests. No study shows audited live returns above a passive benchmark after costs.
- LLMs add a new backtest leak: a model trained through a date may have read what happened. Trust only tests run after the cutoff.
- Builders use LLMs to write code, read text and comment, and keep them out of the order path. A separate risk layer with kill switches is the line between a hobby and a business.
- Costs decide whether a bot makes money. A 10-day bitcoin rule that grew 60% a year before costs lost 14% a year at 1% per switch; a 200-day rule kept most of its return.
- What the builders who lasted did was distrust their results: locked tests, planted-edge checks, months of incubation and small sizes.

## Go Deeper

- [YouTube synthesis](../06-youtube/SYNTHESIS.md): the full lists of what 164 videos report working and failing, with timestamps.
- [LLM agents card](../04-quant/14-llm-ai-agents.md): the papers on LLM sentiment, agent frameworks and long-window tests.
- [LLM agents frontier card](../13-frontier/llm-agents-trading.md): the case for and against, and what would settle it.
- [Trading system](../07-system/SYSTEM.md): the lab's kill switches, risk limits and the rule that no code submits a live order.
