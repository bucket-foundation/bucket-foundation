# Chapter 9: How Markets Price Things

## A Company Whose Product Was Its Own Share Price

In January 1720 a share of the South Sea Company in London cost about £128. By March it was £330. By the end of May, £550. In early August it touched £1,000. By the end of September it was back to £150, and by December about £100 ([South Sea card](../01-money-history/crises/X-south-sea.md)).

The company had a charter to trade with South America, but trade was beside the point. Its real business was a swap. Holders of about £31 million of British government debt could trade their bonds for South Sea shares at the market price. The higher the share price, the fewer shares the company had to hand over for each pound of debt, and the more shares were left over for the promoters to sell. The company earned money from its own stock price going up, so it had every reason to push the price up. In June 1720 Parliament passed the Bubble Act, which required a royal charter for any joint-stock company and so shut out rival schemes. The price broke weeks after the August peak.

The card's summary is short: the issuer profited from its own share price, so the price was the product. About 90% of the value vanished between August and December.

How can a market made of thousands of buyers and sellers, many of them rich and educated, put a price of £1,000 on something worth closer to £100? And if markets can be that wrong, why do the best-tested theories in finance say that beating them is close to impossible? Both claims are true, and finance has argued over the tension between them for sixty years.

## What a Price Is

A price is the rate at which one buyer and one seller agreed to trade, right now. That is all it is. Nobody sets the price of a share of Apple. It is the last point where someone willing to sell met someone willing to buy.

Behind every trade sits a guess about the future. A buyer of a stock is buying a claim on profits the company will earn for decades. A buyer of a bond is buying a promise of interest payments. A buyer of a prediction market contract, chapter 11's subject, is buying a dollar that arrives only if some event happens. In each case the fair price today is the value of the future cash, discounted for waiting and for risk.

Discounting means a dollar later is worth less than a dollar now. If you can earn 5% a year risk free, a dollar a year from now is worth about 95 cents today. A dollar ten years out is worth about 61 cents. Add risk, and the discount rate rises: the investor demands more for waiting on an uncertain dollar. Chapter 8 called that extra the risk premium.

Small changes in the discount rate move prices a lot when the cash sits far in the future. A company expected to pay $1 a year forever, discounted at 5%, is worth $1 / 0.05 = $20. At 4% it is worth $25, a 25% jump from a one-point change in what investors demand. At 6% it is worth about $16.67, a 17% fall. Nothing about the company changed. That is one reason stock prices swing more than profits do, and why rising interest rates hit long-dated assets such as growth stocks and long bonds the hardest.

So a market price compresses two guesses into one number: how much cash the asset will produce, and how much people want to be paid for waiting and worrying. Change either guess and the price moves.

## The Efficient Market Idea

In 1965 a young economist named Eugene Fama published his PhD thesis in the Journal of Business under the title "The Behavior of Stock Market Prices." His conclusion: short-term stock price moves are unpredictable and look like a random walk, the path of a drunk who takes each step in a random direction ([Fama card](../11-people-firms/fama.md)).

In 1970 he published "Efficient Capital Markets: A Review of Theory and Empirical Work" in the Journal of Finance. It gave the field the words it still uses. An efficient market is one where prices already reflect the available information. Fama split the idea into strengths by what counts as information:

- **Weak form**: prices reflect all past prices. You cannot profit by studying charts.
- **Semi-strong form**: prices reflect all public information, such as earnings reports and news. You cannot profit by reading the newspaper faster than everyone else.
- **Strong form**: prices reflect all information, including private information. Even insiders cannot profit.

Almost nobody believes the strong form; insider trading is illegal because it works. The weak and semi-strong forms are where the fight happens.

Fama added a point that keeps the debate from ever ending. Market efficiency cannot be rejected without also rejecting a model of what prices should be. Suppose value stocks earn more than growth stocks. Is that a mispricing, a free lunch? Or are value stocks riskier, so their extra return is a fair risk premium? You cannot tell without a model of risk, and every model of risk can be challenged. Economists call this the joint hypothesis problem.

## Why Efficiency Is Plausible

The case for efficiency rests on a simple story about competition. Suppose a stock is cheap: its price is below the value of its future cash. Anyone who notices can buy it and profit. Their buying pushes the price up. The more people notice, the faster the gap closes. In a market with thousands of professional investors, a gap that anyone can see should last minutes.

Andrew Lo, in a talk in the corpus, puts it with a picture. Imagine a market whose price moves in a perfect sine wave. Buyers buy at the bottoms and sellers sell at the tops, and their trading removes the cycle. Predictable patterns erode once traded. Lo uses this to define what an efficient market is ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

The strongest evidence for efficiency comes from looking at professionals. If smart, well-paid managers cannot beat the market after fees, then the market must be hard to beat. Fama and Kenneth French studied this in 2010 with US equity mutual funds. Their abstract: the aggregate portfolio of actively managed funds is close to the market portfolio, but the high costs of active management show up intact as lower returns to investors. Bootstrap simulations suggest few funds produce benchmark-adjusted returns big enough to cover their costs ([Fama and French 2010](../14-papers/cards/fama-2010-luck-versus-skill-in-the.md)).

That finding is the reason index funds exist. In 1975 John Bogle introduced the first index mutual fund at Vanguard. Critics called it "Bogle's Folly." The idea came out of University of Chicago research in the 1960s showing that it was difficult or impossible to pick winning stocks over time ([Bogle card](../11-people-firms/bogle.md)). If you cannot beat the market, own all of it at the lowest cost.

## Why Efficiency Is Incomplete

The case against rests on three kinds of evidence: excess volatility, anomalies and bubbles.

**Excess volatility.** Robert Shiller asked a simple question in the early 1980s. If stock prices equal the discounted value of future dividends, how much should prices move? Dividends are smooth. They grow slowly, with the economy. Stock prices jump around far more than dividends do. Shiller's card in the atlas quotes the result of his work with John Campbell: only one-half to one-third of the fluctuations in the stock market are explained by the expected dividends model ([Shiller card](../11-people-firms/shiller.md)). The rest is something else: changing moods, changing discount rates, or both.

**Anomalies.** An anomaly is a pattern in returns that the standard risk models do not explain. Shiller's 2003 review traces the history. The efficient markets theory reached the height of its dominance around the 1970s. Faith in it eroded through a succession of anomalies, many found in the 1980s, plus the evidence of excess volatility ([Shiller 2003](../14-papers/cards/shiller-2003-from-efficient-markets-theory-to.md)). Werner De Bondt and Richard Thaler in 1985 found that portfolios of past losers beat portfolios of past winners over the next several years, consistent with investors overreacting to dramatic news ([De Bondt and Thaler 1985](../14-papers/cards/bondt-1985-does-the-stock-market-overreact.md)). Narasimhan Jegadeesh and Sheridan Titman in 1993 found the opposite over shorter spans: past 3 to 12 month winners kept winning. Chapter 10 covers what happened to these patterns once people traded them.

**Bubbles.** The South Sea Company. Tulips. Dot-com stocks. Each gets a section below.

Shiller's summary of where the field landed is a fair one. After 1990 economists held a more measured view of efficient markets, alongside a blossoming of behavioral finance, the study of how human psychology shapes prices. Fama and Shiller shared the 2013 Nobel prize, the same year, for work that pulls in two directions.

## A Middle Ground: Adaptive Markets

Lo's adaptive markets hypothesis tries to reconcile the two sides. The MIT 15.401 lecture series in the corpus ends its chain of finance theory with it, as the correction to efficient markets ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). Markets behave like ecosystems. Patterns appear, traders find and exploit them, the patterns shrink, the traders move on, conditions change and new patterns appear. Markets are efficient on average and over time, and inefficient in specific places for specific periods.

This picture fits the lab's evidence well. Chapter 10 and chapter 12 show the same story in numbers: strategies that earned money in the decades before anyone wrote them down, then earned much less after.

## Valuation: Measuring Expensive and Cheap

To talk about bubbles you need a way to say a market is expensive. The most common tool for the whole stock market is the cyclically adjusted price to earnings ratio, CAPE, which Shiller popularized.

Start with the ordinary price to earnings ratio, P/E: the price of a share divided by the company's yearly earnings per share. A P/E of 20 means you pay $20 for each $1 of yearly profit. Its inverse, the earnings yield, is 1/20 = 5%: the profit you buy per dollar of price.

Earnings swing with the business cycle. In a recession they collapse and P/E shoots up even if prices fall, which makes cheap markets look expensive. CAPE fixes this by dividing the price by the average of the past ten years of earnings, adjusted for inflation. Ten years covers a full business cycle, so the average is steadier.

![Price over ten years of average earnings, US stocks](figures/09-1-cape-history.png)

The lab holds Shiller's monthly data from 1881 to September 2024. Over that span CAPE has a median of about 16.5. Its lowest reading, about 4.8, came in December 1920. Its highest, 44.2, came in December 1999, at the peak of the dot-com boom. It stood at 32.6 in 1929 and 38.3 in December 2021, second only to 1999 and 2000 ([crisis patterns](../01-money-history/CRISIS-PATTERNS.md), [meme stock card](../01-money-history/crises/X-2021-meme.md)).

### Worked Example: Reading a CAPE

The last Shiller row in the lab, September 2024, has the S&P 500 composite at an average price of about 5,520 and a CAPE of about 35.2.

Step one: the ten-year average real earnings behind that number. Divide the price by CAPE: 5,520 / 35.2 = about 157 index points of average yearly earnings, in today's dollars.

Step two: the cyclically adjusted earnings yield. 1 / 35.2 = 2.84%. For each $100 of S&P 500 bought at that price, you buy about $2.84 of average yearly profit.

Step three: compare with the median. At the historical median CAPE of 16.5, the earnings yield is 1 / 16.5 = 6.06%. The same $100 bought about twice as much profit.

Step four: a rough forecast. If profits grow with the economy and the CAPE drifts back toward its median over ten years, the price has to grow slower than profits to bring the ratio down. To go from 35.2 to 16.5 in ten years, the ratio must fall by a factor of 2.13, which takes about 7.3% a year off the price growth (2.13 to the 1/10 is 1.079). Most of the long-run real return of stocks comes from profit growth plus dividends. Subtract 7% a year for a falling multiple and the result is a low or negative real return. That is the logic behind the lab's live brief, which printed a CAPE of about 46.6 on 28 November 2026, scaled from Shiller's data by today's price, next to an implied ten-year real return of -0.9% a year ([sample brief](../07-system/SAMPLE-BRIEF.md)).

Step five: the caveat. The brief flags its own CAPE as an upper bound, because Shiller's earnings data stops in September 2024 and earnings have grown since. And the forecast assumes the ratio returns to its median. It did not return for most of the 1990s, and it has spent most of the last three decades above it.

## Does Valuation Predict Returns?

The lab can test the idea directly. For every month from 1881 to 2014, take the CAPE at the start and compute the real total return, dividends included, over the next ten years.

![Expensive starts, lower ten-year returns, wide spread](figures/09-2-cape-vs-forward.png)

The relationship is strong by the standards of finance. The correlation between starting CAPE and the next ten years' real return is about -0.51. Split the 1,605 starting months into five equal groups by CAPE:

| Starting CAPE | Average real return a year, next 10 years | Worst | Best |
|---|---|---|---|
| 4.8 to 11.1 | 10.9% | 1.2% | 20.0% |
| 11.1 to 14.4 | 7.2% | -4.2% | 15.4% |
| 14.4 to 17.4 | 6.6% | -4.6% | 16.1% |
| 17.4 to 21.1 | 5.5% | -4.0% | 14.6% |
| 21.1 to 44.2 | 3.2% | -5.9% | 13.1% |

Cheap starts gave about three times the real return of expensive starts. Even the worst decade from a cheap start was positive. The best decade from an expensive start was still 13% a year, which is why people who sold every time CAPE looked high missed some great decades.

This matches the crisis patterns card's fifth signal: valuation sets the size of the fall. CAPE at the peak was 32.6 in 1929, followed by an 81% real fall; 42.9 in 2000, followed by 47% real; 27.3 in 2007, followed by 52%; and only 8.5 in 1980. The card's verdict: high CAPE predicts poor long returns and gives no date. CAPE stayed above 40 for over a year in 1999 and 2000 ([crisis patterns](../01-money-history/CRISIS-PATTERNS.md)).

Here is the important part. The lab tried to turn CAPE into a trading rule and it failed. The trading system records the test: CAPE's out-of-sample R squared, a measure of forecast accuracy where zero means no better than the average, fell from +0.14 to -0.24 once the training data stopped leaking into the test window. A rule that switched to cash when CAPE sat in its top 30% earned 7.7% a year against 9.9% for staying invested ([trading system](../07-system/SYSTEM.md)). The country version, which buys cheap national markets and sells expensive ones, earned an out-of-sample Sharpe of -0.65 in the 100-strategy run ([lab results](../lab/RESULTS-100.md)).

So CAPE tells you something true about the next decade on average, and it fails as a timing tool. In the brief it sits under the regime dashboard as "valuation context only, failed the lab forecast test." Both halves belong in your head at once: expensive markets have tended to deliver lower returns, and nobody has made money betting on when.

## Bubbles

A bubble is a period when a price rises far above any reasonable value of its future cash, driven by buyers who expect to sell to someone else at a higher price. The atlas has 32 crisis cards and a synthesis of what they share ([crisis patterns](../01-money-history/CRISIS-PATTERNS.md)). Several patterns recur.

**Credit grows faster than income.** Every card from Mesopotamia to 2008 starts with debt rising faster than the income that pays it. The lab tested this on the Jordà, Schularick and Taylor database of 18 countries from 1870 to 2020, which records 88 systemic crises. In the year a crisis starts, the median five-year rise in bank credit to GDP is 8.7 points, against 3.5 points across all years. Real house prices rose a median 15.8% over the five years before a crisis, against 7.4% in all years. When five-year credit growth sits in a country's top fifth, the chance of a crisis within two years is 10.9%, against 5.1% otherwise. The signal doubles the base rate and still misses most years.

**Turnover spikes.** Tulip contracts changed hands five times in a season. Volume is a symptom of buyers who plan to sell within weeks.

**Issuers profit from their own price.** The South Sea Company. Dot-com firms raised equity on revenue growth with little profit. When a company earns more from selling its stock than from selling its product, be careful.

**Policy tightens into the boom.** The New York Fed's discount rate was 6% in August 1929. The Bank of Japan raised rates five times from May 1989 to August 1990. The federal funds rate rose to 6.5% in 2000 and 5.25% in 2006.

The dot-com bust is the cleanest recent case with lab data behind it. CAPE peaked at 44.2 in December 1999. The Nasdaq-100 tracker QQQ peaked on 27 March 2000 and fell 83% to 9 October 2002. The S&P 500 tracker SPY fell 47.5% over nearly the same dates. The Fed had raised rates to 6.5% and the yield curve inverted in August 2000 ([dot-com card](../01-money-history/crises/X-2000-dotcom.md)).

### Why Smart Money Does Not Stop Bubbles

If prices run far above value, why don't rational investors sell short and push them back? Bradford De Long, Andrei Shleifer, Lawrence Summers and Robert Waldmann gave the standard answer in 1990 in "Noise Trader Risk in Financial Markets." Noise traders are investors who trade on beliefs unrelated to value. Their beliefs are unpredictable, which creates risk for anyone betting against them. A rational arbitrageur who shorts an overpriced stock can be right about value and still go broke if the noise traders push the price higher first. That risk deters arbitrageurs from betting aggressively, so prices can stay far from value ([De Long et al. 1990](../14-papers/cards/long-1990-noise-trader-risk-in-financial.md)).

The paper adds a twist. Noise traders can earn higher returns than rational investors, because they bear a large share of the risk they create. Being irrational is not always punished in the short run.

The 2021 meme stock episode shows the danger to the short seller. Retail traders on Reddit bought GameStop, a stock with short interest above its float, meaning more shares had been borrowed and sold short than were available to trade. GME hit $483 intraday on 28 January 2021. It moved up $199.53 from 26 to 27 January and down $153.91 from 27 to 28 January. It fell more than 86% and was below $100 by 3 February ([meme stock card](../01-money-history/crises/X-2021-meme.md)). The shorts who were right about value lost fortunes in the days before they were proved right.

Keynes, in a line Shiller's card quotes, compared the market to a beauty contest where the prize goes to whoever picks the face everyone else picks. In a bubble, the winning question is what others will pay tomorrow.

## Behavioral Mistakes

Behavioral finance studies the predictable ways people misjudge risk and money. Its foundation is prospect theory, published by Daniel Kahneman and Amos Tversky in Econometrica in 1979 ([prospect theory card](../14-papers/cards/kahneman-1979-prospect-theory-an-analysis-of.md)). Kahneman shared the 2002 Nobel prize for it and became known as the grandfather of behavioral economics ([Kahneman card](../11-people-firms/kahneman.md)).

Prospect theory describes how people choose between risky options, as opposed to how a perfectly rational person should. Its main findings, as the abstract and card state them:

- **The certainty effect.** People overweight outcomes that are certain compared with ones that are only probable. This drives risk aversion when choosing between sure gains and risk seeking when choosing between sure losses.
- **The isolation effect.** People ignore parts shared by all options, so the same choice framed two ways gets two answers.
- **Overweighting low probabilities.** The abstract notes it may explain the appeal of both insurance and gambling. Chapter 11 shows it at work in betting odds.
- **Loss aversion.** Losses loom larger than equal gains, which chapter 8's drawdown discussion made concrete.

Several specific mistakes follow from these, and the atlas holds the evidence for each.

### Holding Losers, Selling Winners

Terrance Odean studied 10,000 accounts at a large discount broker and tested the disposition effect: the tendency to hold losing investments too long and sell winning ones too soon. His finding: investors showed a strong preference for selling winners over losers. The behavior was not explained by rebalancing or by trading costs, and it was not justified by what the stocks did next. For taxable accounts it lowered after-tax returns, since selling losers creates tax deductions and selling winners creates tax bills ([Odean 1998](../14-papers/cards/odean-1998-are-investors-reluctant-to-realize.md)).

The disposition effect comes from treating each holding as its own little account. Selling a loser means admitting a loss, which hurts. Selling a winner locks in a gain, which feels good. The market does not care what you paid.

### Overconfidence and Trading Too Much

Barber and Odean followed 66,465 households from 1991 to 1996. The average household turned over 75% of its portfolio a year. The households that traded most earned 11.4% a year when the market earned 17.9% ([Barber and Odean 2000](../14-papers/cards/barber-2000-trading-is-hazardous-to-your.md)). They attribute the excess trading to overconfidence.

In a second paper they split investors by gender, since psychology research finds men more overconfident than women in finance. Men traded 45% more than women. Trading cut men's net returns by 2.65 points a year and women's by 1.72 ([Barber and Odean 2001](../14-papers/cards/barber-2001-boys-will-be-boys-gender.md)).

### Overreaction and Extrapolation

De Bondt and Thaler found that people overreact to unexpected and dramatic news, in violation of Bayes' rule, the formula for updating beliefs on new evidence. Past loser portfolios earned large January returns as late as five years after they were formed ([De Bondt and Thaler 1985](../14-papers/cards/bondt-1985-does-the-stock-market-overreact.md)).

Shiller blames extrapolation psychology for the 2000s housing boom in a lecture in the corpus: buyers saw prices rising and assumed they would keep rising ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). In 2006 lenders' own models understated the downside.

### Buying High and Selling Low

The Yale finance lecture in the corpus shows the result of these mistakes added together. Dollar-weighted returns, which count the money investors had in a fund when, trailed the funds' own reported returns in all 17 equity fund categories. Top internet funds returned 1.5% a year. Their investors, who poured in near the top and pulled out after the fall, lost 72% ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

### Seeing Patterns in Noise

An MIT lecture in the corpus simulates random walks with a trend and finds they look like real price charts, complete with head and shoulders patterns that chart readers trade on. Visual pattern finding needs a random-walk null test, a check of the rate at which pure chance makes the same shape ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). The human brain is a pattern detector built for a world where patterns meant something. In markets most of them mean nothing.

## Worked Example: The Cost of the Disposition Effect

Here is the tax side of the disposition effect, with simple numbers.

You hold two stocks in a taxable account, each worth $10,000 today. Stock A cost $6,000, a $4,000 gain. Stock B cost $14,000, a $4,000 loss. You need $10,000 in cash, so you will sell one. Assume a 20% tax on long-term gains, and that both stocks have the same expected return from here, as Odean found on average.

Sell A, the winner: you realize a $4,000 gain and owe 20% x $4,000 = $800 in tax. You keep B, still down $4,000.

Sell B, the loser: you realize a $4,000 loss. In the US, realized losses offset realized gains elsewhere, and up to a limit can offset ordinary income. At the same 20% rate, the loss is worth up to 20% x $4,000 = $800 in tax saved. You keep A.

The difference between the two choices is $800 + $800 = $1,600, or 16% of the cash you needed, for a decision that changes nothing about your expected future return. The disposition effect pushes people toward the $800 bill instead of the $800 saving. Odean found tax-motivated selling of losers clustered in December, when people remember taxes. The rest of the year, feelings win.

## Who Keeps Prices Honest

Efficiency is the outcome of work somebody does. Three groups do most of it, and knowing them explains where prices are tight and where they are loose.

**Market makers** stand ready to buy and sell at all times and earn the gap between their buying and selling prices, called the spread. Sanford Grossman and Merton Miller modeled this in 1988: liquidity is the supply and demand of immediacy. A seller who wants out now pays the market maker to take the risk of holding the position until a final buyer shows up ([Grossman and Miller 1988](../14-papers/cards/grossman-1988-liquidity-and-market-structure.md)). Where market makers compete hard, as in large US stocks, spreads are a penny and prices move on news within seconds. Where they are few, spreads are wide and stale prices sit around.

**Arbitrageurs** buy one thing and sell a nearly identical thing when their prices drift apart. Their trades pull related prices together. LTCM was an arbitrage fund. Its fate shows the limit: arbitrage works until the gap widens before it closes and the arbitrageur runs out of money ([LTCM card](../01-money-history/crises/X-1998-ltcm.md)).

**Research shops** hunt for patterns and trade them until they stop paying. Jim Simons described his firm's practice in an interview in the corpus: all the scientists met weekly so every new predictive signal was tested by others, and no group kept a private system ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). Renaissance's Medallion fund reported over $100 billion in trading profits from 1988 ([Simons card](../11-people-firms/simons.md)). That kind of operation is why public patterns shrink: the moment a pattern exists in the data, firms with hundreds of researchers are looking for it.

The result is a market efficient in proportion to the money and talent pointed at it. Large US stocks sit at one end. Small, illiquid, new or legally gray markets sit at the other. Chapter 11 shows prediction markets and sports books, which sit closer to the loose end and still price most events well.

## When the Pattern Flips

One more piece of evidence shows why efficiency is a moving target. Larry Harris, in a lecture in the corpus, describes a simple S&P 500 rule that returned 27.6% a year from 1941 to 1999. After 2000 it lost nearly all its value. The reason: daily index returns moved from momentum, where up days followed up days, to mean reversion, where up days followed down days ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

Sixty years of a working pattern is longer than most careers. It still ended, and nothing on the chart warned of the end. A trader who learned the rule in 1990 had every reason to trust it. That is the adaptive markets view in one example: the pattern existed, people found it, trading on it changed the market, and the pattern turned around.

The general lesson for reading any claim about a market pattern: ask when the data ends, how many people know about it, and whether the pattern has a reason to persist that does not depend on other people failing to notice it. A pattern that pays for bearing a risk others avoid can last. A pattern that pays only because nobody has noticed it tends to stop once somebody does.

## What Efficiency Means for You

Put the evidence together and a practical view emerges.

Prices are hard to beat with public information. Professional funds as a group fail to beat the market after costs. Most published patterns shrink after they are published. The lab's 100-strategy run, covered in chapter 12, found zero strategies that passed its full bar on data it could trade.

Prices are sometimes far from value. CAPE predicts the next decade on average. Bubbles happen, and the atlas lists their recurring signs. Noise traders can push prices around for a long time.

Both are true because being right about value and making money from it are two different jobs. The second job needs timing, staying power and low costs, and those are where most people fail. The GameStop shorts and LTCM were right about value and lost anyway.

For a person managing his own money, the behavioral evidence is the most useful. The market may or may not be efficient. Your own behavior around the market is inefficient in documented, predictable ways. Trading less, holding a diversified fund, selling losers for the tax deduction and avoiding the urge to buy what just went up are moves that have positive expected value for almost everyone.

## Key Takeaways

- A price is the last trade between a buyer and seller. It bundles a guess about future cash with a demand for payment to wait and bear risk.
- The efficient market idea says prices already reflect available information. Fama's evidence that most funds fail to beat the market after costs is the reason index funds exist.
- Prices swing more than dividends justify, and anomalies and bubbles show prices can sit far from value. Smart money cannot always correct this because betting against crowds is risky.
- CAPE, price over ten years of average real earnings, predicted the next decade on average: about 10.9% a year real from the cheapest fifth of starts against 3.2% from the most expensive. As a timing rule it failed the lab's out-of-sample test.
- People hold losers and sell winners, trade too much and extrapolate trends. The households that traded most earned 11.4% a year while the market earned 17.9%.
- Bubbles share signs: credit outgrowing income, high turnover, issuers who profit from their own price and policy tightening into the boom. None of them gives a date.

## Go Deeper

- [Crisis patterns](../01-money-history/CRISIS-PATTERNS.md): the eight recurring signals across 32 crises, with lab tests.
- [Fama card](../11-people-firms/fama.md) and [Shiller card](../11-people-firms/shiller.md): the two sides of the 2013 Nobel.
- [Noise trader risk](../14-papers/cards/long-1990-noise-trader-risk-in-financial.md): why arbitrage cannot always fix a mispriced market.
- [Trading is hazardous to your wealth](../14-papers/cards/barber-2000-trading-is-hazardous-to-your.md): the household evidence on overtrading.
