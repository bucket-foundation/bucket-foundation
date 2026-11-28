# Chapter 8: Risk and Return

## The Man Who Kept Ten Years of Pay in a Tulip

In the winter of 1636 a skilled Dutch craftsman could earn a few hundred guilders a year. By February 1637 some single tulip bulbs changed hands for more than ten times that yearly pay, and one variety, the Semper Augustus, sold for 10,000 guilders. Contracts for bulbs still in the ground were resold five times in one season. On 3 February 1637 an auction in Haarlem failed to find buyers. Within a week the market was gone. Buyers refused delivery, the contracts could not be enforced, and the guild later turned them into options with a small fee to walk away ([tulip card](../01-money-history/crises/X-tulip.md)).

Picture a man who bought one of those contracts in January. On paper he was rich. A month later he held a promise nobody would honor. Nothing about the tulip changed in that month. The flower in the ground was the same flower. What changed was the price other people would pay for it, and that price fell by most of its value in days.

Finance studies the gap between what something earns over a long life and how much it can hurt you along the way. Finance calls the first thing return and the second thing risk. The central fact of the field fits in one line: the assets that paid the most over a century are the ones that, at some point, took most of your money away for years. You cannot have the first without sitting through the second. The lab data puts numbers on it, and one tool lowers risk without lowering return: diversification.

## What Return Means

A return is the percentage change in what you own over some stretch of time, counting any cash it paid you along the way. Buy a share at $100, collect a $2 dividend, sell it at $108, and your return is ($108 + $2 - $100) / $100 = 10%.

Two kinds of average describe returns over many years, and they disagree.

The arithmetic mean adds up each year's return and divides by the number of years. If you gain 50% one year and lose 50% the next, the arithmetic mean is zero.

The geometric mean, also called the compound annual growth rate or CAGR, asks what single steady rate would have turned your starting money into your ending money. Gain 50% and then lose 50% and $100 becomes $150 and then $75. You lost a quarter of your money. The geometric mean is about -13% a year.

The geometric mean is the one you live in. Your bank balance compounds; it does not average. The gap between the two means grows with how much the returns swing. That swing has a name.

## What Risk Means

Risk in everyday speech means the chance something bad happens. In finance it gets measured several ways, and the atlas card on risk lists the main ones: volatility, value at risk, expected shortfall, drawdown and the time it takes to get out of a position ([risk card](../04-quant/Q-risk.md)). Two of them matter most for a person managing his own money.

**Volatility** is the standard deviation of returns, a measure of how far a typical year, month or day sits from the average. A savings account has volatility near zero. US stocks have had a yearly volatility of about 18%. A rough reading: in about two years out of three, the stock market lands within 18 points of its average year; in the other year it lands further out.

**Drawdown** is how far your account sits below its own highest point so far. If your portfolio peaked at $100,000 and today it is worth $70,000, you are in a 30% drawdown. The maximum drawdown is the worst such hole over a whole history. Volatility is a statistician's word. Drawdown is the number that keeps you awake, because it measures the loss you saw on a statement and the climb you still have to make.

The climb is worse than the fall. Lose 50% and you need a 100% gain to get back to even. Lose 80% and you need 400%. That asymmetry is why the same average return feels so different in a calm asset and a wild one.

There is a third measure that matters once you start comparing strategies. The **Sharpe ratio** divides the return above a safe asset by the volatility. Earn 10% a year when Treasury bills pay 3%, with 14% volatility, and your Sharpe is (10 - 3) / 14 = 0.5. It answers the question: how much extra return did I get for each unit of swing I sat through? Chapter 12 leans on it hard. For now, a Sharpe near 0.4 to 0.5 is what the whole US stock market has delivered over a century, and anything far above that, sustained for decades, is rare.

## A Century of US Stocks in One Picture

The lab holds the Ken French data library, the standard free source for US market returns going back to July 1926. Add the market's return over bills to the bill rate and you get the total return of the whole US stock market, month by month.

![What $1 became, July 1926 to Sep 2026](figures/08-1-market-growth.png)

One dollar placed in the US stock market in July 1926, with every dividend reinvested and no taxes or fees, grew to about $19,600 by September 2026. The same dollar in Treasury bills, the safest short-term IOU the US government issues, grew to about $26. Over 100 years the market compounded at about 10.4% a year and bills at about 3.3% a year. The market's yearly volatility over the same span was about 18%.

Those numbers come from the lab's copy of the French files, and they sit close to the long-run figures the atlas collects from other sources. Robert Shiller's data shows US stocks returning 6.9% a year after inflation from 1871 to 2023. The UBS Global Investment Returns Yearbook puts US equities at 6.6% a year real from 1900 to 2025, against 1.6% for bonds and 0.5% for bills. Across 16 countries from 1870 to 2015, Jordà, Schularick, Taylor and co-authors find equities returning 6.89% a year real on an arithmetic basis with a standard deviation of 21.94%, against 0.98% for bills with a standard deviation of 6.01% ([long-run returns card](../01-money-history/LONG-RUN-RETURNS.md)).

Read those last two pairs together. In the 16-country data, stocks earned about seven times what bills earned, and they swung about three and a half times as much. Every source agrees on the ordering. Bills are calm and earn little. Bonds swing more and earn more. Stocks swing the most and earn the most. Equities beat bonds, bills and inflation in all 21 Yearbook countries with continuous histories.

So far that sounds like an easy choice. Take the 10% and ignore the noise. The second picture shows what the noise looks like from inside.

## The Century From the Top

![How far below its last high the market sat](figures/08-2-market-drawdown.png)

This chart shows, for every month since 1926, how far the US market sat below its own previous peak. Zero means a new high. Every red dip is time spent underwater.

The deepest hole runs from August 1929 to June 1932. The market fell about 84% from peak to bottom on a total return basis, dividends included. It did not regain its 1929 high until January 1945. A person who put money in at the top waited fifteen years and five months to see it again.

Other holes, measured inside the windows where they happened:

- From late 1999 through September 2002, the market fell about 45%.
- From October 2007 through March 2009, about 50%.
- From January 1973 through September 1974, about 45%.
- In 2022, about 25% from the December 2021 high.

The three worst single months in the French data are September 1931 at -28.7%, March 1938 at -23.9% and October 1987 at -22.6%. About 24% of calendar years since 1926 ended with the market down.

Those are the costs of the 10.4%. They are part of the price. The 1929 card and the 2008 card in the atlas tell the stories behind the two deepest red dips: margin loans and a 6% discount rate in 1929, mortgage bonds funded overnight in 2008 ([crisis patterns](../01-money-history/CRISIS-PATTERNS.md)).

## Why Higher Returns Cost You Sleep

Why should risky assets pay more? The textbook answer runs through a simple thought experiment.

Imagine two investments that each pay $110 a year from now on average. One pays exactly $110 every time. The other pays $160 or $60 with even odds. Most people would pay more today for the sure thing. Losing $50 hurts more than gaining $50 helps, most of all when the loss lands in a year when your job is also at risk. If the sure thing costs $100 today, the risky one has to cost less, say $95, before anyone will take it. Buy the risky one at $95 and your expected return is 110 / 95 - 1, about 15.8%, against 10% on the sure one. The extra 5.8 points is the risk premium: the payment you collect for agreeing to hold something that might disappoint you.

That is the whole logic. Nobody hands out higher returns as a gift. Higher expected returns exist because the asset is unpleasant to own, and its price has fallen until enough people will hold it anyway. If stocks stopped falling 50% every couple of decades, their price would rise until they stopped paying 10% a year.

Two consequences follow.

First, a high return you see advertised is a statement about risk, whether the seller says so or not. A product that promises 15% a year with no bad years should make you suspicious. The famous examples of steady high returns in the atlas carry footnotes. The Medallion fund at Renaissance Technologies reported a 39.1% average net annual return from 1988 to 2018, and it is closed to outsiders. The Renaissance fund open to outside investors lost money in both 2008 and 2009, falling 16% in 2008 ([Simons card](../11-people-firms/simons.md)).

Second, the risk premium is paid on average over long stretches. In any one year it can be negative, and over fifteen years it was. The premium is real only for the person who can sit through the bad stretch without selling.

## Two Ways to Lose: Volatility and Ruin

A second distinction matters as much as the first. There is the risk that your investment goes down and comes back. There is the risk that it goes down and you are forced out before it comes back. The first is volatility. The second is ruin.

Leverage turns the first into the second. Leverage means borrowing to own more than your own money buys. The 2008 lectures in the lab's video corpus put it in one line: a 10% price fall wipes out half of a 20% equity stake ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). Put down $20 of your own, borrow $80, buy $100 of an asset. If it drops to $90, your $20 is now $10. Drop to $80 and you have nothing, even though the asset only fell a fifth.

Long-Term Capital Management ran about $30 of debt for every $1 of capital at the end of 1997. In August 1998, after Russia defaulted, it lost 44% of its value in one month. On 23 September 1998, fourteen firms put in $3.625 billion for 90% of the fund in a rescue the New York Fed brokered ([LTCM card](../01-money-history/crises/X-1998-ltcm.md)). Its trades were bets that price gaps would close. Many of them did close, months later. The fund was gone by then.

Here is the rule that comes out of it. An investment that falls 50% and comes back is survivable if you own it outright. The same investment bought with borrowed money can wipe you out on the way down. Most of the famous financial blowups in the atlas are stories about leverage meeting a normal-sized drawdown.

## Fat Tails

The normal bell curve is the default model for returns in many textbooks. Real returns have fatter tails, meaning extreme days happen at many times the rate the bell curve predicts. Benoit Mandelbrot showed this for cotton prices in 1963, and the atlas risk card grades that finding as primary evidence ([risk card](../04-quant/Q-risk.md)).

How fat? An MIT lecture in the corpus notes that a normal fit gave the 1987 crash a probability of 10 to the minus 71 ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). That number is so small that the crash should never have happened in the life of the universe. It happened on a Monday in October. The same lecture series finds that euro-dollar returns fit a t distribution with 10 degrees of freedom, under which a six standard deviation move has odds near 1 in 10,000 instead of near zero.

For a person, the lesson is practical. When someone tells you a loss is a once-in-a-thousand-years event, assume it is a once-in-a-decade event. Size your holdings so that a decade's worst day does not end you. Banks learned the same lesson in the formal way: the Basel committee moved market risk rules from value at risk, which asks where the bad days start, to expected shortfall at 97.5%, which asks how bad the bad days are on average ([risk card](../04-quant/Q-risk.md)).

## Worked Example: Computing a Drawdown

Here is how to compute a drawdown by hand, with the market's own numbers.

Suppose your account shows these month-end values:

| Month | Value |
|---|---|
| Jan | $100,000 |
| Feb | $108,000 |
| Mar | $112,000 |
| Apr | $95,000 |
| May | $84,000 |
| Jun | $90,000 |
| Jul | $115,000 |

Step one: track the running peak, the highest value seen so far. It goes $100,000, $108,000, $112,000, $112,000, $112,000, $112,000, $115,000.

Step two: for each month, divide the value by the running peak and subtract one.

- April: 95,000 / 112,000 - 1 = -15.2%
- May: 84,000 / 112,000 - 1 = -25.0%
- June: 90,000 / 112,000 - 1 = -19.6%
- July: 115,000 / 115,000 - 1 = 0%, a new high.

The maximum drawdown is -25%, in May. The drawdown lasted from the March peak to the July recovery: four months.

Step three: the climb. From $84,000 you needed $112,000 to get back, a gain of 112 / 84 - 1 = 33.3%. A 25% fall needed a 33% rise.

Now scale it to history. The 1929 to 1932 fall was about 84%. To recover from 16 cents on the dollar to a dollar takes a gain of 1 / 0.16 - 1, or about 525%. At the market's long-run 10% a year, a 525% gain takes about 19 years of average returns. The real recovery took a little over 12 years from the bottom, since the late 1930s and early 1940s ran above average. The chart's long red trough from 1929 to 1945 is that arithmetic, lived.

The same calculation on a $100,000 account at the 2007 peak: a 50% drawdown leaves $50,000, and getting back needs a 100% gain. Ask yourself, before you own anything, whether you would sell at $50,000. If you would, the 10.4% long-run return is a number about other people.

## Diversification: The One Free Thing

Now the good news. There is one way to cut risk without cutting expected return, and it is old enough that the 1990 Nobel prize in economics went partly to the man who formalized it.

In 1952 Harry Markowitz published "Portfolio Selection" in the Journal of Finance. His idea: judge a portfolio by its average return and its variance together, and notice that the variance of a mix is less than the average variance of its parts whenever the parts do not move in lockstep ([portfolio theory card](../04-quant/Q-mpt.md)).

**Correlation** is the measure of lockstep. It runs from +1, two things that always move together, through 0, no relation, to -1, two things that always move opposite. If you own two assets with the same expected return and the same volatility, and their correlation is below +1, the mix has the same expected return and less volatility than either alone. Bad months in one get partly offset by ordinary months in the other.

The lab can show this with the French data on ten US industry portfolios: consumer goods, durables, manufacturing, energy, technology, telecom, retail, health, utilities and everything else.

![Each added industry cuts the swings, then the cuts shrink](figures/08-3-diversification.png)

From 1963 to 2026, holding one industry at random gave an average yearly volatility of about 18.3%. Two industries in equal amounts: 16.4%. Four: 15.3%. All ten: 14.6%. The expected return of the mix is the average of the parts, so the cut in volatility came free.

The curve flattens fast. Most of the benefit arrives with the first few holdings, and the last few add little. The reason: US industries have an average pairwise correlation of about 0.60 in this data. They share the same economy, the same interest rates and the same mood. Diversifying inside one stock market removes the risk specific to one industry or one firm. It cannot remove the risk of the market itself.

A finance lecture in the corpus states the same point for single stocks: about 50 stocks diversify away the risk specific to each company, which is why that risk earns no premium in the standard model ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). The atlas card on factor models derives the formal version: in the capital asset pricing model of William Sharpe, only an asset's covariance with the whole market is priced. Idiosyncratic variance, the part you could have diversified away, earns nothing ([factor models card](../04-quant/Q-factors.md)). Holding one stock means taking risk you are not paid for.

## Diversification Fails When You Need It

The atlas adds a warning that the textbook version leaves out. Correlations rise in crises. The risk and drawdown card states it as its open question: diversification measured in calm data overstates protection ([risk and drawdown card](../04-quant/10-risk-drawdown.md)).

The French industries show the effect. Their average correlation over the whole period is about 0.60. From September 2008 through February 2009 it was about 0.71. The months when you most wanted something to zig while the rest zagged were the months when everything fell together.

The crisis patterns card gives the wider version as its seventh signal: correlations go to one. In March 2020, stocks, long Treasuries, gold and bitcoin all fell together, and only cash hedged. Through 2022 and again in April 2025, stocks and Treasuries fell together. LTCM's spreads, in the words of the Fed's account, "in almost every case, they diverged" ([crisis patterns](../01-money-history/CRISIS-PATTERNS.md)). Assets that share a funding source, the same borrowed money behind them, move as one when that money is pulled.

So diversification is real and useful, and it is weaker in a panic. Plan for the panic version.

## Diversifying Across Kinds of Assets and Strategies

The deeper fix is to own things whose returns come from different sources. Stocks pay for bearing business risk. Government bonds pay for lending to a state. Cash pays the short rate. Real estate pays rent. A portfolio that holds several of these has more independent sources of return than ten stocks have.

Ray Dalio's self-reported rule, from a talk in the corpus: fifteen good uncorrelated return streams of similar expected return cut risk about 80% and lift return to risk about fivefold ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). That is a claim from one manager, unaudited, and the word uncorrelated carries most of the weight. Finding fifteen streams that stay uncorrelated in a crisis is the hard part. Trend, commodity and fixed-income quants in the corpus describe diversification across uncorrelated strategies and many markets as the free lunch of the business. Ernest Chan's fund runs seven or eight intraday strategies and one model per futures contract, and he reports two of them carried it for four years.

The lab's own record shows a 60/40 portfolio, 60% stocks and 40% bonds, rebalanced every three months, with a Sharpe of 0.74 in the earlier trial set ([lab results](../lab/RESULTS-100.md)). That is above the roughly 0.5 the stock market alone has shown over a century in the French data. The mix did not earn more than stocks. It earned somewhat less with much less swing, so its return per unit of swing came out higher.

## Kelly: How Much to Bet When You Have an Edge

Diversification tells you to spread money across many sources. A second question remains: how much of your total wealth should go into risky things at all? Finance has a mathematically precise answer for one case, and it is worth knowing because it explains why even skilled people lose everything.

In 1956 John Kelly, a researcher at Bell Labs, published "A New Interpretation of Information Rate." He asked what fraction of your bankroll you should bet on each round of a repeated favorable bet if you want your wealth to grow as fast as possible over the long run. The answer, now called the Kelly criterion, maximizes the expected logarithm of wealth ([Kelly card](../04-quant/Q-kelly.md)).

For a bet that pays b dollars per dollar staked if you win, with win probability p and loss probability q = 1 - p, the Kelly fraction is

f* = (b p - q) / b

Ed Thorp, a mathematician, learned of Kelly's paper, used it to size blackjack bets in Reno, Lake Tahoe and Las Vegas, and later ran it in markets. He reported in May 1998 that his personal investments returned about 20% a year averaged over 28.5 years ([Thorp card](../11-people-firms/thorp.md)).

### Worked Example: A Kelly Bet

You find a coin that lands heads 55% of the time, and someone offers even money: win $1 for every $1 you stake on heads. So b = 1, p = 0.55, q = 0.45.

f* = (1 x 0.55 - 0.45) / 1 = 0.10

Bet 10% of your bankroll each flip. With $10,000, the first bet is $1,000. Win and you have $11,000 and bet $1,100 next. Lose and you have $9,000 and bet $900.

What does that growth look like? The card gives the long-run growth per bet: G = p ln(1 + b f) + q ln(1 - f). At f = 0.10:

G = 0.55 x ln(1.10) + 0.45 x ln(0.90) = 0.55 x 0.0953 + 0.45 x (-0.1054) = 0.0524 - 0.0474 = 0.0050

About half a percent of growth per flip, compounding. Over 1,000 flips that is e to the 5, about 148 times your money on the typical path.

Now overbet. At f = 0.20:

G = 0.55 x ln(1.20) + 0.45 x ln(0.80) = 0.55 x 0.1823 + 0.45 x (-0.2231) = 0.1003 - 0.1004 = about zero

Doubling the bet size wiped out all the growth. Your edge did not change. Your bet size alone took a winning game to a break-even one. Push to f = 0.30 and G turns negative: you go broke on the typical path while holding a coin that favors you.

That is the clearest case of why higher returns cost you sleep. Betting more raises the swings faster than it raises the gains, and past a point the swings eat the gains. Thorp, in a talk in the corpus, cites Kelly overbetting behind the losses of 1987, LTCM and 2008 ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

### Why Practitioners Bet Half or Less

The formula needs your true edge. In real markets you only have an estimate, and estimates are wrong. The Kelly sizing card states it: estimation error and fat tails make full Kelly too aggressive, so practitioners run half Kelly or less and treat Kelly as a ceiling ([Kelly sizing card](../04-quant/09-kelly-sizing.md)). Chan says in the corpus that half Kelly is still too high. A builder sizing prediction market bets uses a quarter. A lecture on portfolio construction adds that Kelly dominates in long-run wealth but runs a higher short-run risk of ruin, and the speaker would not suggest it to a retiree.

Half Kelly gives up about a quarter of the growth rate and cuts the volatility in half. If your edge estimate is twice too high, half Kelly on the wrong estimate is full Kelly on the right one, which is still survivable. Full Kelly on an estimate twice too high is the f = 0.20 case above: all risk, no growth.

The lab's trading system uses quarter Kelly with a hard cap. For a continuous strategy its weight is 0.25 x Sharpe / volatility. For the bitcoin trend signal that gave 0.25 x 0.80 / 0.48 = 0.42, then capped at 20% of the book ([trading system](../07-system/SYSTEM.md)). And because that signal failed the lab's statistical bar, the system gives it zero real weight. Kelly with no proven edge says bet nothing.

## Risk That Has No Reward

Some risks pay a premium. Others pay nothing, or worse. Knowing the difference is most of practical risk management.

**Market risk** pays. Over a century, stocks paid about 7 points a year over bills for it in the French data.

**Single-company risk** does not pay. You can diversify it away, so the market does not reward you for keeping it.

**Leverage risk** pays nothing extra by itself. It scales the return and the risk together, and it adds the chance of ruin.

**Liquidity risk**, the risk you cannot sell when you need to, sometimes pays a premium and sometimes just traps you.

**Fraud and custody risk** never pays. FTX and Terra promised instant redemption against assets that turned out illiquid or circular ([crisis patterns](../01-money-history/CRISIS-PATTERNS.md)). A crypto market maker in the corpus treats exchange risk as a hurdle: a 20% a year strategy needs five years of assets at the venue just to cover the capital at risk there ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

**Concentration in one idea**, the tulip, the dot-com stock, the single coin, carries all the risk of the asset and none of the offset diversification gives.

## How Investors Behave Around Risk

The return the market earns and the return investors earn are two numbers. A Yale lecture in the corpus shows dollar-weighted investor returns trailing the funds' own returns in all 17 equity fund categories studied. Top internet funds returned 1.5% a year while their investors, who bought late and sold after the fall, lost 72% ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

Brad Barber and Terrance Odean studied 66,465 households at a discount broker from 1991 to 1996. The households that traded most earned 11.4% a year while the market returned 17.9% ([Barber and Odean 2000](../14-papers/cards/barber-2000-trading-is-hazardous-to-your.md)). Their summary line was that trading is hazardous to your wealth. Chapter 9 picks up why people behave this way.

The link to risk: the drawdown chart is what makes people trade badly. A 50% fall is the moment most people sell, and selling at the bottom turns a temporary drawdown into a permanent loss. The best risk control most people can buy is a portfolio calm enough that they never feel the urge.

## Matching Risk to Your Life

Time horizon changes how much risk makes sense. Money you need in a year should not sit in stocks, because a 25% fall in a year is ordinary and you would have to sell into it. Money you will not touch for twenty years can ride through a 50% drawdown and, on the century's record, come out ahead. The 1929 investor needed fifteen years and five months. Most drawdowns since then healed faster, but you cannot know which one you are in.

The atlas personal finance card gives the base sequence most planners follow: budget, build an emergency fund, pay off high-rate debt, capture any employer match, fill tax-advantaged accounts, hold low-cost index funds ([personal finance card](../05-education/E-personal.md)). The emergency fund comes first for a reason that this chapter makes concrete. It is the cash that lets you sit through a drawdown without selling. Without it, a job loss in a bear market forces you to sell stocks at the bottom. With it, the drawdown stays on paper.

A simple way to set your own stock share: decide the largest drawdown on your whole portfolio you could watch without selling. If the answer is 20%, and stocks can fall 50%, then stocks can be about 40% of your money, with the rest in bonds and cash that tend to fall less. Bonds fell with stocks in 2022, so treat that as a starting point and keep cash for the part you cannot afford to lose.

## What the Lab's Paper Book Does About Risk

The lab's trading system turns these ideas into rules ([trading system](../07-system/SYSTEM.md)). Each paper strategy, called a sleeve, starts with $1,000 of pretend money. A sleeve whose drawdown from its peak reaches 25% is shut down and moved to cash. A loss of 10% between two daily marks does the same. On the prediction market book, a daily loss of 5% trips a kill switch for everything. There is no leverage: idle cash earns the Treasury bill rate.

Those limits come from the risk ideas above. The drawdown limit caps the climb back: from -25% you need +33%. The daily loss limit guards against the fat-tailed day. No leverage removes the path from volatility to ruin. Chapter 14 shows how to read them in the daily brief.

## Key Takeaways

- Return is what an asset earns over time; risk is how much it can hurt you along the way. Over a century, US stocks compounded at about 10.4% a year against 3.3% for bills, with yearly volatility near 18%.
- Higher expected returns exist because the asset is unpleasant to hold. The premium is a payment for sitting through drawdowns, and the deepest US drawdown, about 84% from 1929 to 1932, took fifteen years to heal.
- Drawdown is the number to plan around. A 25% loss needs a 33% gain to recover, a 50% loss needs 100%, and leverage can turn an ordinary drawdown into ruin.
- Diversification cuts risk at no cost in expected return. Ten US industries instead of one cut yearly volatility from about 18.3% to 14.6%, and most of the cut comes from the first few holdings.
- Correlations rise in crises, so diversification measured in calm years overstates protection. Cash was the only hedge in March 2020.
- Kelly sizing shows that betting too much on a real edge destroys growth. On a 55% even-money coin, 10% bets grow wealth and 20% bets break even; practitioners bet half Kelly or less.

## Go Deeper

- [Risk card](../04-quant/Q-risk.md) and [risk and drawdown card](../04-quant/10-risk-drawdown.md): the measures of loss and the open question on crisis correlations.
- [Kelly card](../04-quant/Q-kelly.md): the full derivation of the Kelly fraction and its prediction market form.
- [Portfolio theory card](../04-quant/Q-mpt.md): Markowitz's frontier and the tangency portfolio, with the math.
- [Long-run returns card](../01-money-history/LONG-RUN-RETURNS.md): the century-scale datasets behind the return figures above.
