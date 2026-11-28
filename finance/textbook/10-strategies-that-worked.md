# Chapter 10: Strategies That Worked

## A Paper That Named a Factor

In 1992 Eugene Fama and Kenneth French published "The Cross-Section of Expected Returns" in the Journal of Finance. They sorted US stocks by two traits: size, the total market value of a company, and book-to-market, the ratio of the company's accounting value to its stock market value. Stocks with high book-to-market are called value stocks: the market prices them cheaply relative to what the books say they own. Stocks with low book-to-market are growth stocks: expensive relative to their books, because investors expect them to grow.

Their finding, as the lab's strategy table summarizes it: size and book-to-market capture the cross-section of average returns, and the relationship between a stock's beta and its return is flat ([lab results](../lab/RESULTS-100.md)). Small stocks and value stocks had earned more than the standard model predicted. The next year they published the three-factor model that bears their names, and by 2015 they had a five-factor version ([factor models card](../04-quant/Q-factors.md)).

The value premium the paper documented, measured as the return of cheap stocks minus expensive ones, became one of the most studied numbers in finance. Fund companies built products on it. Dimensional Fund Advisors, listed on the atlas card for Fama, managed $786 billion by the end of 2024 ([Fama card](../11-people-firms/fama.md)).

Then the value premium went quiet. In the French data the lab holds, the value portfolio fell about 58% from its peak to its low point in September 2020, a drawdown that ran through most of the 2010s. Investors who bought value after reading the 1992 paper waited nearly three decades for a return that, before costs, averaged about 2.1% a year after publication, against 5.3% a year before it.

The rest of the story covers the handful of investing ideas with the best evidence behind them, what they earned in the lab's tests, and the four forces that wear them down once the world knows about them.

## Factor Vocabulary

A **strategy** is a rule for what to buy and sell and when. "Buy the 10% of stocks with the lowest prices relative to earnings and hold them for a year" is a strategy.

A **factor** is a trait that, across many assets, lines up with returns. Value, size and momentum are factors. A factor strategy buys assets with a lot of the trait and, in many designs, sells short assets with little of it.

A **long-short portfolio** owns the high group and sells short the low group in equal dollar amounts. Selling short means borrowing a share, selling it, and buying it back later to return it, which profits if the price falls. A long-short portfolio has little net exposure to the market as a whole, so its return measures the trait alone. The return of such a portfolio goes by the name of the factor premium.

A **premium** is a return that comes from bearing some risk or providing some service. A **mispricing** is a return that comes from other investors making mistakes. Chapter 9 explained why telling the two apart is hard. The distinction matters because premiums can last as long as the risk lasts, while mispricings tend to vanish once enough money trades against them.

The factor models card lists the factors with the most published evidence: market, size, value, profitability, investment and momentum. It adds that hundreds of other factors fail replication ([factor models card](../04-quant/05-factor-models.md)).

## The Famous Factors Over a Century

The lab holds the French data library's long-short factor returns back to 1926. Three of them have the longest records.

![Three famous factors, before costs, with publication years dotted](figures/10-1-factor-curves.png)

**Size, SMB** for small minus big, buys small companies and sells large ones. Rolf Banz published the small-firm effect in 1981, finding that small NYSE firms earned higher risk-adjusted returns from 1936 to 1975 ([lab results](../lab/RESULTS-100.md)). In the French data, SMB earned about 3.6% a year before the end of 1981 with a Sharpe of about 0.31. From 1982 on it earned about 0.1% a year, a Sharpe near zero.

**Value, HML** for high minus low book-to-market. Before the end of 1992 it earned about 5.3% a year with a Sharpe of about 0.41. After, about 2.1% a year with a Sharpe of about 0.19. Its worst drawdown, about 58%, ended in September 2020.

**Momentum, UMD** for up minus down, buys stocks that rose most over the past year, skipping the latest month, and sells the ones that fell most. Jegadeesh and Titman published it in 1993: significant positive returns over 3 to 12 month holding periods in US stocks ([lab results](../lab/RESULTS-100.md)). Before 1994 it earned about 8.8% a year with a Sharpe of about 0.55. After, about 4.5% a year with a Sharpe of about 0.27. Its worst drawdown reached about 78% in the 1930s, and from March to May 2009 it lost about 49% in three months when beaten-down stocks rebounded hard after the financial crisis.

Every one of the three did worse after it was published. Every one had at least one drawdown deep enough that a holder would have doubted the whole idea. And every one of those figures is before trading costs.

## Value Before the Factor

Value investing existed long before anyone measured it as a factor. Benjamin Graham taught it at Columbia, and Warren Buffett built his approach around Graham's idea of a margin of safety: buy only when the price sits well below a careful estimate of what the business is worth, so that a wrong estimate still leaves you whole ([Buffett card](../11-people-firms/buffett.md)).

Buffett's card records one of his early trades. In 1958 Sanborn stock sold for $45 a share while the company's investment portfolio alone was worth $65 a share. The market valued the business at less than the cash and securities it held. Buffett bought, pushed the board, and to avoid a proxy fight the company offered to buy back shares at fair value, paying partly with its portfolio. 77% of the shares were turned in.

That is value in its plainest form: a price below a value you can count. The Fama-French factor is a statistical version of the same idea, spread across thousands of stocks, using book value as a crude stand-in for what a business is worth. The difference matters. Buffett could read Sanborn's books and act on a gap of $20 a share. The factor buys whatever has a high ratio, including companies whose books overstate what they own. Book value is an accounting number, and a high ratio can mean a bargain or a business in decline.

Graham-style value also needs a strong stomach. Buffett's Berkshire Hathaway suffered a 77% drop in earnings in the third quarter of 2008, and several of his deals showed large losses on paper that year ([Buffett card](../11-people-firms/buffett.md)). Value bought at a margin of safety still falls with the market.

## Momentum Crashes

Momentum is the most puzzling of the three. Value has a plausible risk story: many cheap companies are troubled, and troubled companies fail in recessions. Momentum's story is behavioral. Investors underreact to news at first, so prices drift toward the new value over months. Then they overreact, and the drift overshoots, which De Bondt and Thaler's long-horizon reversal finding fits ([De Bondt and Thaler 1985](../14-papers/cards/bondt-1985-does-the-stock-market-overreact.md)).

Momentum crashes have a pattern. After a long bear market, the past losers are the most beaten-down, riskiest companies. When the market turns, they rebound fastest, and a strategy short the losers gets crushed. That is what happened in spring 2009. The momentum and trend card in the atlas leaves this as an open question: momentum crash timing has no reliable predictor in the corpus ([momentum and trend card](../04-quant/06-momentum-trend.md)).

Momentum shows up across many markets. Clifford Asness, Tobias Moskowitz and Lasse Pedersen reported in 2013 that value and momentum premia appear in eight markets, and that value and momentum are negatively correlated with each other ([lab results](../lab/RESULTS-100.md)). That negative correlation is useful: when value suffers, momentum tends to do well, and the mix swings less than either part.

## Trend Following

Momentum compares assets against each other. Trend following, also called time-series momentum, looks at one asset against its own past: own it when it has been rising, stay out or sell it short when it has been falling. The momentum and trend card lists the core papers: Moskowitz, Ooi and Pedersen's 2012 time-series momentum, and Hurst, Ooi and Pedersen's 2017 "A Century of Evidence on Trend-Following Investing" ([momentum and trend card](../04-quant/06-momentum-trend.md)).

The simplest trend rule for a stock index uses a moving average: the average price over the last N periods. When today's price sits above the moving average, the trend is up and you hold the index. When it sits below, you hold cash.

![A simple trend rule: similar growth, shallower holes](figures/10-2-trend-rule.png)

The chart applies a ten-month version to the US market from 1927 in the French data, charging 5 basis points (0.05%) for each switch and paying the Treasury bill rate on cash. It switched about 1.5 times a year. It compounded at about 9.7% a year against 10.3% for holding the market. Its worst drawdown was about 43% against about 84%. Its Sharpe was about 0.55 against 0.45.

That is the pattern trend following shows again and again in the atlas: slightly lower or similar long-run growth, with much smaller holes. The crisis patterns card lists the ten-month rule among its systematic rules supported by history: it was out of the market for most of 1929 to 1932, 2000 to 2002 and 2008 ([crisis patterns](../01-money-history/CRISIS-PATTERNS.md)). The same card names its weak spot: whipsaw in V-shaped crashes such as 1987, 2020 and 2025, when the market fell fast and recovered fast, and the rule sold near the bottom and bought back higher.

The lab's 100-strategy run tested two daily versions on the US equity index, with the split date at the end of 1992, the year Brock, Lakonishok and LeBaron published their study of moving average rules on the Dow from 1897 to 1986 ([lab results](../lab/RESULTS-100.md)):

| Rule | Out-of-sample Sharpe | Buy and hold, same dates | Out-of-sample t | Max drawdown | Lab verdict |
|---|---|---|---|---|---|
| Price above its 200-day average | 0.56 | 0.52 | 3.2 | -34% | Held, family test only |
| 50-day average above 200-day average | 0.63 | 0.52 | 3.6 | -62% | Held, family test only |

Both beat buy and hold after their publication date, by 0.04 and 0.11 in Sharpe. Those are small margins, and chapter 12 explains why the lab still refuses to call them proven. They are two of the five rules the lab now runs as paper sleeves.

The broader trend test did worse. The "Century of Trend Following" replication, which the lab ran on US stocks from 1926, the 10-year Treasury from 1962 and five currencies from the 1970s, against the 67 markets of the original paper, earned a full-sample Sharpe of 0.50 and an out-of-sample Sharpe of -0.12 after its 2017 split. A Donchian channel breakout rule on 12 ETFs had an out-of-sample Sharpe of 0.04. A trend follower in the corpus says the strategy weakened as adoption rose ([momentum and trend card](../04-quant/06-momentum-trend.md)).

## Carry

Carry is the return you earn from holding an asset if its price does not change. For a currency, it is the interest rate gap: borrow in a currency with low rates, lend in one with high rates, and collect the difference. If exchange rates held still, that would be free money. They do not hold still. High-rate currencies tend to be the ones that crash in a crisis, when investors flee to safety.

The lab tested the currency carry trade on ten currencies, five developed and five emerging, from 1995. The rule: own the three with the highest central bank policy rates against the US dollar, short the three with the lowest. Lustig, Roussanov and Verdelhan, who published it in 2011, argue carry pays for exposure to a global risk factor ([lab results](../lab/RESULTS-100.md)).

The result: a full-sample Sharpe of 0.63, an out-of-sample Sharpe of 0.73 after 2011 with a t of 2.8, a compound growth rate of 5.5% a year, and a maximum drawdown of 24%. It held. It is one of the five paper sleeves. Its family deflation test came in at 0.94, just under the 0.95 bar.

Bond carry did worse. Owning Treasuries with the highest yield per unit of duration, from Koijen, Moskowitz, Pedersen and Vrugt's 2018 paper, had an out-of-sample Sharpe of -0.57 after its split. Currency momentum and currency value both failed out of sample.

## Valuation Timing

The Fed model compares the stock market's earnings yield, earnings divided by price, with the 10-year Treasury yield. When stocks yield more than bonds, own stocks. When bonds yield more, own bonds. The lab built it on Shiller's monthly data from 1871, with earnings lagged six months and the signal lagged one more month so the rule only uses information it would have had.

Out of sample after 1997: a Sharpe of 0.79 against 0.71 for the S&P, a t of 4.1. Full sample: a compound growth rate of 8.9% a year and a maximum drawdown of 82% ([lab results](../lab/RESULTS-100.md)). It held, it passed the test inside its own asset class, and it is a paper sleeve. The 82% drawdown is the warning. A rule that switches between stocks and bonds can still sit in stocks through a 1929.

The country version of valuation timing, buying cheap national markets and selling expensive ones, failed with an out-of-sample Sharpe of -0.65. Chapter 9 covered why CAPE timing failed in the lab.

## Mean Reversion and Selling Insurance

Mean reversion is the opposite bet to momentum and trend: prices that moved too far will come back. The mean reversion card describes two horizons, a short-term reversal over days and a long-horizon reversal over years, and a standard way to trade it: measure how far a price sits from its average in standard deviations, called a z-score, enter when the gap is large, and exit when it closes ([mean reversion card](../04-quant/07-mean-reversion.md)).

The card adds a warning in one line: the payoff resembles short volatility. A mean reversion trader collects many small wins as prices snap back, and takes a large loss when a price keeps going. A fund manager in the corpus describes it the same way: steady returns until a crisis gap, upside capped at the mean, downside open. He pairs it with a trend tail hedge and uses only distant catastrophe stops ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). Another builder in the corpus found mean reversion dies on the spread, the gap between buying and selling prices, since its many small wins are about the size of the spread.

The lab tested several reversal rules on stock index ETFs ([lab results](../lab/RESULTS-100.md)):

| Rule | Out-of-sample Sharpe | Buy and hold | Verdict |
|---|---|---|---|
| Two-day RSI oversold, SPY | 0.55 | 0.76 | Trailed SPY |
| Internal bar strength, SPY and QQQ | 0.48 | 0.68 | Trailed SPY |
| Country index mean reversion | -0.24 | none | Failed |
| Short index volatility | 0.45, t 1.9 | none | Weak |

The two short-term rules made money and still trailed holding the index, after costs. The internal bar strength rule turned over its portfolio about 36 times a year.

The short volatility row deserves a closer look. Selling options on the stock index is selling insurance: you collect a premium every month, and you pay out when the market crashes. Peter Carr and Liuren Wu found strongly negative variance risk premia in index options in 2008, meaning option buyers overpay on average. The lab built a synthetic one-month version, selling variance half a volatility point under the VIX, the market's quoted price of expected volatility. Its out-of-sample Sharpe was 0.45 with a t of 1.9, a compound growth rate of 2.1% a year and a maximum drawdown of 23%. A lecture in the corpus warns that a strategy can show a high Sharpe by selling the upper tail and doubling the lower tail with options, and says to check tail exposure before trusting a backtested Sharpe ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). Insurance sellers look brilliant until the hurricane.

## Mixing Strategies

Chapter 8 showed that diversification cuts risk at no cost in expected return. The same holds across strategies. Value and momentum are negatively correlated with each other, which is why Asness, Moskowitz and Pedersen studied them together. Trend tends to make money in crashes, when carry and short volatility lose. A mix of strategies that fail at different times can carry a higher Sharpe than any one of them.

The lab's simplest mix is the 60/40 portfolio: 60% stocks, 40% bonds, rebalanced every three months, which scored a Sharpe of 0.74 in the earlier trial set ([lab results](../lab/RESULTS-100.md)). That sits above any single equity factor's out-of-sample Sharpe in the run. Risk parity, which sizes each asset so it contributes equal risk, did not beat 60/40 in the lab's test and was excluded from the trading system ([trading system](../07-system/SYSTEM.md)).

The lab's paper book applies the same idea at small scale: five sleeves built on different signals, trend in stocks, trend in bitcoin, valuation timing between stocks and bonds, and currency carry. Their failures should come at different times. Whether they do is what the paper marks will show.

## How to Read a Strategy Claim

Every chapter in this book will meet strategy claims, in papers, on YouTube and in ads. A short checklist from the evidence above:

1. When was the idea published, and how did it do after that date? A result that ends the year the paper came out tells you about the past.
2. Is the return gross or net of trading costs? Ask for the turnover. Anything that trades monthly or faster needs a cost estimate before its return means anything.
3. What was the worst drawdown, and how long did it last? A 98% drawdown makes the average irrelevant.
4. How many other ideas did the author test before finding this one? Chapter 12 shows how much that number matters.
5. Does it beat holding the asset over the same dates? Several rules in the lab made money and still trailed buy and hold.
6. Is there a reason it should keep working, such as a risk someone has to bear, that does not depend on nobody else noticing?

A strategy that passes all six is rare. The lab found four among 44 it could build, and even those passed with small margins.

## The Factor Zoo

After Fama and French, hundreds of researchers went looking for more factors. The frontier card on the factor zoo records where that led ([factor zoo card](../13-frontier/factor-zoo.md)).

Campbell Harvey, Yan Liu and Heqing Zhu surveyed hundreds of published factors and argued that once you account for all the testing that produced them, a new factor needs a t-statistic above 3.0 to be believed. A t-statistic measures how many standard errors a result sits from zero; 2 is the traditional bar for a result unlikely to be chance.

Kewei Hou, Chen Xue and Lu Zhang replicated 452 anomalies with methods that reduce the weight of tiny stocks. 65% failed a t-hurdle of 1.96. 96% of the anomalies based on trading frictions failed. 82% failed the multiple-testing hurdle of 2.78.

On the other side, Theis Jensen, Bryan Kelly and Lasse Pedersen built a Bayesian model of replication in 2023 and found most factors replicate, cluster into 13 themes and work out of sample across 93 countries.

Marcos López de Prado, in a talk in the corpus, estimates that about 83% of factors in a database of 212 are false discoveries ([factor models card](../04-quant/05-factor-models.md)). Those 212 are the same Chen-Zimmermann set the lab tested. Chapter 12 shows what the lab found: their median Sharpe went from 0.35 in sample to 0.02 after publication, net of costs.

## Worked Example: What Costs Do to Momentum

Here is why a strategy that earned money on paper can lose money in a real account.

Start with the French momentum factor before publication: about 8.8% a year, gross, as a long-short portfolio. Momentum trades a lot, because last year's winners change every month. The lab's cost model, on the scale of Novy-Marx and Velikov 2016, charges momentum strategies 65 basis points a month, the highest tier except short-term reversal ([lab results](../lab/RESULTS-100.md)).

Step one: annual cost. 0.65% a month x 12 = 7.8% a year.

Step two: net return before publication. 8.8% - 7.8% = 1.0% a year.

Step three: net return after publication. 4.5% - 7.8% = -3.3% a year.

Step four: what the lab measured. Its replication of Jegadeesh and Titman's cross-sectional momentum, net of that haircut, had a full-sample compound growth rate of 1.3% a year, a Sharpe of 0.22, a maximum drawdown of 98%, an in-sample Sharpe of 0.32 and an out-of-sample Sharpe of 0.03 with a t of 0.2.

So a factor that earned 8.8% a year on paper became a strategy that made almost nothing after costs, with a 98% drawdown along the way. A large fund with low costs might keep more of the premium. A retail account trading hundreds of small stocks every month keeps none. The value factor trades about once a year, costs 8 basis points a month in the lab's model, about 1% a year, and keeps more of its gross return. That is why low-turnover premiums matter more for individuals than high-turnover ones.

The lab's limits section adds a further warning: 184 of the 212 Chen-Zimmermann portfolios are equal weighted, so their returns lean on microcaps that cost more to trade than the haircut assumes.

## What the Lab Found Across the Classic Strategies

The 100-strategy run in `lab/RESULTS-100.md` tested the classic factor strategies net of costs, splitting each at its publication year ([lab results](../lab/RESULTS-100.md)). A selection:

| Strategy | Paper | Out-of-sample Sharpe | Verdict |
|---|---|---|---|
| Value, book to market | Fama and French 1992 | 0.10 | Weak |
| Small-cap premium | Banz 1981 | -0.13 | Failed |
| Cross-sectional momentum | Jegadeesh and Titman 1993 | 0.03 | Weak |
| Quality minus junk | Asness, Frazzini, Pedersen 2018 | 0.04 | Weak |
| Betting against beta | Frazzini and Pedersen 2014 | -0.24 | Failed |
| Low idiosyncratic volatility | Ang and co-authors 2006 | -0.24 | Failed |
| Value and momentum everywhere | Asness, Moskowitz, Pedersen 2013 | 0.01 | Weak |
| Sector momentum rotation | Faber 2010, via Kakushadze and Serur | 0.82 against 0.87 | Trailed the market |
| Currency carry | Lustig and co-authors 2011 | 0.73 | Held |
| Fed model | Quantpedia | 0.79 against 0.71 | Held |
| 50/200-day crossover | Brock and co-authors 1992 | 0.63 against 0.52 | Held |
| Price above 200-day average | Brock and co-authors 1992 | 0.56 against 0.52 | Held |

The equity factor rows are published return series less a cost haircut; the lab did not build them from stock-level data, so they cannot count as held either way. The four held rows the lab built itself. The trading system's summary: every equity factor failed after its publication year ([trading system](../07-system/SYSTEM.md)).

The calendar effects did no better. The January effect, the turn of the month, Sell in May, the pre-holiday effect and the January barometer all trailed buy and hold out of sample or were too weak to count. Each one is a pattern that was in the data and was published, and each one now sits under the buy-and-hold line.

## Why Strategies Stop Working

The atlas and the lab point to four forces.

**Publication.** David McLean and Jeffrey Pontiff studied 97 published predictors of stock returns. Returns were 26% lower out of sample, in data the original authors did not use, and 58% lower after publication. They read the 26% as an upper bound on data mining and the remaining 32% as the effect of investors trading on what they read. Declines were larger for predictors with higher in-sample returns, and after publication the predictor portfolios moved more closely with each other ([McLean and Pontiff 2016](../14-papers/cards/mclean-2016-does-academic-research-destroy-stock.md)). Read: once a pattern is in the Journal of Finance, money arrives and the pattern shrinks.

**Data mining.** Some patterns were never real. Test enough ideas on one history and some look good by chance. A lecture in the corpus puts it plainly: among 100 random characteristics, 5% look significant by chance. Asness, in another, says testing 10,000 ideas at a 1-in-1,000 chance finds about 10 false winners, and asks for theory, out-of-sample time and out-of-sample markets before believing any of them ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). Chapter 12 is about this force.

**Crowding and costs.** As money piles into a strategy, its trades move prices against it, and its holdings become the same as everyone else's. Chan says his own Sharpe-3 currency model decayed within two years. Pairs trading profits collapsed after US stock prices moved from fractions to decimals, which shrank the spreads pairs traders lived on. Funds deleveraging together in August 2007 pushed prices against each other ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

**Regime change.** The world changes under the strategy. Harris's S&P rule returned 27.6% a year from 1941 to 1999 and lost nearly all its value after 2000, when daily returns flipped from momentum to mean reversion. Mean reversion strategies, the atlas notes, earn steady returns until a regime break such as 2008 turns them into a losing trend book ([mean reversion card](../04-quant/07-mean-reversion.md)).

## What Lasts

Some patterns have survived longer than others, and they share traits.

They pay for a risk most people avoid. Trend following loses in choppy markets and wins in crashes. Carry earns steady income and loses in panics. The equity market itself pays for 50% drawdowns. These premiums persist because the risk is still there for anyone who takes the trade.

They trade slowly. Strategies that rebalance a few times a year keep more of their gross return after costs, and they are less attractive to fast funds that would crowd them.

They work across many markets. A pattern found in US stocks, then in European stocks, then in bonds and currencies, is less likely to be a fluke of one data set. The trend follower in the corpus says 20 signals in 20 years is too few and 100 to 150 markets are needed ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

They require patience. Clients tolerate about three years of underperformance, a fund manager in the corpus says, so the long stretches a backtest shows as a dip on a chart are stretches real investors abandon. The value drawdown that ended in 2020 lasted more than a decade.

Professional quants weigh factors the same way. Ernest Chan says in a talk in the corpus that he does not trade factors at all, citing their low Sharpe and long drawdowns, and that rank and sign methods beat unstable regressions for the factor work he does run ([factor models card](../04-quant/05-factor-models.md)). A trader with a short horizon and leverage cannot wait out a decade-long value drawdown. A pension fund with a fifty-year horizon can. The same premium is a good bet for one and a bad bet for the other, which is one more reason to ask whose horizon a strategy claim assumes.

Even these come with a caveat from the lab: the best it found beat buy and hold by a Sharpe margin of 0.04 to 0.11. Small edges, real or not, are what the evidence supports. Anyone selling a big one is selling something else.

## Why Not Just Buy the Index

Weigh the factor evidence against the option of owning the whole market. A broad index fund owns the market factor, the only premium with a century of evidence and no publication date to decay past. It trades almost never, so costs are tiny. It never trails its own benchmark by much, since it is the benchmark. Its drawdowns are deep, as chapter 8 showed, and that is the price of the premium.

Every strategy above tries to improve on that. Most of them, net of costs and after publication, did not. A few did by small margins with their own deep drawdowns. For most people the index fund is the baseline every other idea has to beat, after costs, taxes and the years of doubt along the way. The lab treats it the same way: every timing rule in the 100-strategy run is scored against buy and hold over the same dates.

## Key Takeaways

- A factor is a trait that lines up with returns, such as cheapness, size or recent performance. The French data shows value, size and momentum all earned less after publication: value fell from 5.3% to 2.1% a year, size from 3.6% to about zero, momentum from 8.8% to 4.5%, all before costs.
- Costs decide which premiums an individual can keep. Momentum's 7.8% a year of trading cost in the lab's model turns an 8.8% gross premium into roughly nothing.
- Trend rules gave similar growth with shallower drawdowns over a century: the ten-month rule cut the worst fall from about 84% to about 43%. The lab's two daily trend rules beat buy and hold after 1992 by 0.04 and 0.11 in Sharpe.
- The four rules the lab built that held out of sample are the Fed model, two moving average rules and currency carry. Every equity factor replayed from published series failed or was weak after its publication year.
- Strategies decay through publication, data mining, crowding and regime change. McLean and Pontiff measured returns 58% lower after publication.
- What lasts pays for a real risk, trades slowly, works across markets and needs years of patience.

## Go Deeper

- [Factor models card](../04-quant/Q-factors.md): CAPM and APT derived, with the core factor papers.
- [Factor zoo](../13-frontier/factor-zoo.md): the case that most factors are false and the case that most replicate.
- [Momentum and trend card](../04-quant/06-momentum-trend.md): the time-series and cross-sectional papers and the open question on crashes.
- [Lab results](../lab/RESULTS-100.md): every strategy above with its full statistics and cost model.
