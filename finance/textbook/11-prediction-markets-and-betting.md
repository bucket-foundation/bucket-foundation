# Chapter 11: Prediction Markets and Sports Betting

## The Bettor Who Started With a Model

A mathematician named Bill Benter set out to beat horse racing. He had learned from Ed Thorp's work on blackjack, the work that put the Kelly criterion into practice, and he and a partner started with $150,000. They built a statistical formula for choosing race winners, and Benter identified the factors that could lead to successful race predictions. The model produced a probability for each horse. Where its probability beat the one implied by the betting odds, they bet. By his card's account, refining the software, Benter won $600,000 in 1988 and $3 million in profit the next year ([Benter card](../11-people-firms/benter.md)).

Benter's story is the cleanest example of a principle that runs through this chapter. A betting market is a price on a future event. The price implies a probability. If you can estimate that probability better than the price does, by more than the house takes, you have an edge, and the Kelly criterion tells you how much to bet. If you cannot, the house cut guarantees you lose on average.

Prediction markets and sports betting are the purest markets in finance for learning this lesson, because each bet resolves to a clean yes or no and the arithmetic is simple. They are also markets where, by the numbers the atlas collects, most participants lose.

## What a Prediction Market Is

A prediction market lists contracts that pay $1 if an event happens and $0 if it does not. Will the Fed cut rates in December? Will it rain in Houston tomorrow? Will a team win Sunday's game? The contract trades at some price between 0 and $1, and that price reads as the market's probability. A contract at 70 cents says the market thinks the event has about a 70% chance.

If you buy at 70 cents and the event happens, you get $1: a 30-cent profit on 70 cents, about 43%. If it does not happen, you lose the 70 cents. The atlas asset card states the key fact: contracts pay $1 or $0, so trader returns sum to zero before fees ([prediction markets card](../02-assets/prediction-markets.md)). Every dollar one trader wins, another trader loses. After fees, the traders as a group lose.

Two venues dominate in the atlas. **Kalshi** received a license from the Commodity Futures Trading Commission, the CFTC, in November 2020 as a designated contract market, the first regulated platform to trade directly on event outcomes ([Kalshi card](../11-people-firms/kalshi.md)). **Polymarket** is a crypto-based venue. The CFTC fined it $1.4 million in January 2022 and issued a cease-and-desist order for failing to register. Its card reports that 63% of trades on the platform are sports bets ([Polymarket card](../11-people-firms/polymarket.md)). Robinhood, Coinbase and Webull also list event contracts.

## Why Anyone Thinks These Prices Mean Something

Justin Wolfers and Eric Zitzewitz reviewed prediction markets in 2004. Their finding: market-generated forecasts are fairly accurate and outperform most moderately sophisticated benchmarks. Well-designed contracts can reveal the market's expected probabilities, means and medians, and even its uncertainty about them ([Wolfers and Zitzewitz 2004](../14-papers/cards/wolfers-2004-prediction-markets.md)).

The Kalshi card adds two later data points. Liz Hoffman argued in Semafor that from 2021 to mid-2026 Kalshi showed a high degree of precision on economic and financial markets such as inflation, unemployment and commodity prices. A February 2026 Federal Reserve study found the platform a useful method for measuring macroeconomic expectations ([Kalshi card](../11-people-firms/kalshi.md)). The lab's daily brief uses Kalshi this way: it prints the market's odds on the next Fed decision. On 28 November 2026 those odds read 94% for a 25 basis point hike in December ([sample brief](../07-system/SAMPLE-BRIEF.md)).

Charles Manski added a caution in 2006: a market price need not equal the average belief of the traders ([prediction markets and sports card](../04-quant/13-prediction-markets-sports.md)). Prices reflect who has money and who is willing to bet it, plus fees and risk tastes. A price is a probability with some noise attached.

## How Sportsbooks Work

A sportsbook is different from an exchange. On an exchange like Kalshi, you trade with other bettors and the venue charges a fee. At a sportsbook, you bet against the house, which sets the odds and builds its profit into them.

American odds look like -110 or +130. A negative number tells you how much you must bet to win $100. A positive number tells you how much you win on a $100 bet. Both convert to an implied probability, the chance at which the bet breaks even ([sports trading deep dive](../02-assets/deep/sports-trading.md)):

- For negative odds A: implied probability = |A| / (|A| + 100).
- For positive odds A: implied probability = 100 / (A + 100).

The house profit is called the **vig**, short for vigorish, or the **overround**. It shows up as implied probabilities that add to more than 100%.

### Worked Example: The Vig on a Standard Line

The most common bet in American sports is a point spread at -110 on both sides. Each side has an implied probability of

110 / (110 + 100) = 110 / 210 = 0.5238, or 52.38%.

Add the two sides: 52.38% + 52.38% = 104.76%. The extra 4.76 points is the overround.

What does the book keep? If bettors put equal money on both sides, say $110 on each, the book takes in $220. Whichever side wins collects $110 back plus $100 in winnings, $210 total. The book keeps $10 of every $220, or 4.55%. The deep dive gives the formula: the book's hold on balanced action is 1 - 1 / 1.0476 = 4.55%.

What does that cost you? To break even at -110 you must win 52.38% of your bets. A bettor who picks winners exactly half the time, a coin flipper, loses about 4.5 cents of every dollar staked. Over 1,000 bets of $110, that is about $5,000 handed to the house for the privilege of being average.

The industry numbers match. US commercial sportsbooks held 9.4% of $38.15 billion in bets in the third quarter of 2026, or $3.58 billion in revenue, and September's hold was 8.3% ([sports trading card](../02-assets/sports-trading.md)). The hold runs above the 4.55% on a balanced spread because books take more margin on parlays and other complex bets.

### Removing the Vig

To read a fair probability from sportsbook odds, take out the overround. The simplest way divides each side's implied probability by their sum. For a favorite at -150 and an underdog at +130: the implied probabilities are 150 / 250 = 0.600 and 100 / 230 = 0.4348. Their sum is 1.0348. The no-vig probability of the favorite is 0.600 / 1.0348 = 57.98% ([sports trading deep dive](../02-assets/deep/sports-trading.md)). The deep dive warns that this proportional method spreads the margin evenly, while books load more margin onto longshots, so for lopsided prices it overstates the underdog's chance.

## The House Cut in the Lab's Data

The lab holds football odds from football-data.co.uk across 22 European leagues, with prices from several bookmakers. Two of them stand for two kinds of book. Bet365 is a retail book, one that serves the general public. Pinnacle is known as a sharp book, one that accepts large bets from skilled bettors and keeps its margin low, relying on volume and on moving its prices to match the informed money.

![The house cut built into football odds, by season](figures/11-2-overround.png)

Across the seasons where both are recorded, the average overround on the three-way market, home, draw and away, was about 7.2% at Bet365 and about 3.1% at Pinnacle, computed from the lab's files. The retail book charged more than twice as much for the same match.

That gap explains a sentence in the YouTube synthesis: fair value is anchored on sharp books ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). When a sharp book's price moves, it reflects bets from people who have shown they can win. Retail books copy those moves, and pros use sharp-book prices as their estimate of the true probability.

## Closing Line Value

Professional bettors judge themselves by a number called closing line value, CLV. The closing line is the last price before a game starts, after all the informed money has come in. If you bet a team at decimal odds of 2.10 and the market closes at 2.00, you got a better price than the final consensus. CLV is the percent improvement: 2.10 / 2.00 - 1 = 5% ([sports trading deep dive](../02-assets/deep/sports-trading.md)). The idea is that the closing price is the best estimate of the true probability, so a bettor who beats it over many bets has an edge, even if a given week's results are noise.

The economist Karl Whelan tested how far that idea goes. He studied 3,670 NBA games from the 2022-23 to 2024-25 seasons, about ten books per bet, with quotes at 24, 18, 12, 6 and 1 hours and 10 minutes before tip-off, and sorted bets into ten groups by CLV. About half the bets had positive CLV. Three of the five positive groups still lost money on average. The ninth group averaged 5% CLV and earned only 0.2%. Only the top group made real money, at 11.4%. The NBA moneyline margin is about 4.5%.

The deep dive's reading: CLV must beat the margin before it shows up as profit. A bettor with 3% average CLV betting into a 4.5% hold still loses. Beating the closing line is necessary and nowhere near sufficient.

Tobias Moskowitz found something related across more than 100,000 contracts in the NBA, NFL, MLB and NHL. Prices show momentum and value patterns from the open to the close, the same kinds of patterns stock markets show, at about one fifth the size seen in financial markets, too small to beat costs ([sports trading deep dive](../02-assets/deep/sports-trading.md)). Betting markets are efficient enough that their known patterns are smaller than the vig.

## What Builders Try

The YouTube synthesis records three distinct prediction market edges retail builders have pursued ([YouTube synthesis](../06-youtube/SYNTHESIS.md)):

1. **Late-window scalping.** On 5-minute bitcoin up-or-down contracts, buy the likely winner at 95 cents in the final 35 seconds. The edge per trade is small, and the builder reports that one bad print erases a day.
2. **Cross-venue mean reversion.** The Kalshi and Polymarket prices on the same 15-minute bitcoin event drift apart and snap back. A test rejected a random walk in 93% of 194 series. The settlement rules differ, so the trade carries basis risk near expiry.
3. **Fundamental forecasting.** A builder fed Weather Next 3 forecasts against Kalshi's New York temperature buckets and required a 5-cent edge after fees. The backtest sample was too small to claim an edge.

The pattern across all three: real mechanics, tiny edges and no audited live results. The synthesis notes that its Polymarket and Kalshi coverage is all retail builders, and that the academic counterpart is a 2025 paper by Saguillo and co-authors measuring arbitrage on Polymarket condition sets that should sum to $1.

## The Favorite-Longshot Bias

Now to the oldest known pattern in betting markets. At the racetrack, longshots, the horses with low chances, win at a lower rate than their odds imply. Favorites win at a slightly higher rate. Bettors overpay for longshots and underpay for favorites. Erik Snowberg and Justin Wolfers studied it in 2010 and tested two explanations. One says gamblers love risk and knowingly overpay for the thrill of a big payout. The other says gamblers misjudge small probabilities. Their test, using compound bets such as exactas and trifectas, favored misperception, in line with prospect theory's finding that people overweight small probabilities ([Snowberg and Wolfers 2010](../14-papers/cards/snowberg-2010-explaining-the-favoritelong-shot-bias.md), [prospect theory card](../14-papers/cards/kahneman-1979-prospect-theory-an-analysis-of.md)).

The lab can draw the bias from its own data.

![Prices against outcomes, and the return per dollar](figures/11-1-favorite-longshot.png)

The left panel plots the price of each bet against the share of the time it won. Perfectly calibrated prices sit on the dashed diagonal. The blue line is Pinnacle's closing odds on 83,754 football matches, about 251,000 bets on home, draw and away, read as 1 / odds. It sits almost on the diagonal, a little below it at the low end. Pinnacle's closing price is close to the true probability.

The right panel shows what a $1 bet at each price returned on average. Bets with an implied chance under 10% lost about 23 cents per dollar. Between 10% and 20%, about 7 cents. Between 20% and 30%, about 4 cents. Above 70%, the returns sat near zero, and the 70% to 80% bucket returned about +2 cents. Taking all bets priced at 70% or more against all bets at 30% or less, favorites returned about +1.2% and longshots about -5.7%, a gap of about 7 points with a t-statistic near 8.5. The lab's trading system reports the same effect on its own slice of Pinnacle closing odds as a 5.5 point gap with a t of 3.8 ([trading system](../07-system/SYSTEM.md)).

The bias is a cost structure. A longshot bet carries the vig plus the bias. A favorite bet carries the vig minus some of the bias. At a sharp book, the two nearly cancel for favorites. That is far from a free lunch: a strategy that bets every Pinnacle favorite earns about zero before the costs of finding the bets.

## The Kalshi Curve

The orange line in the left panel shows Kalshi: 197,782 settled binary contracts with volume of at least 100, from 13 July to 27 September 2026, priced at the last trade a day before close. It bows far below the diagonal in the middle. Contracts last traded at 40 to 50 cents won only about 11% of the time. Contracts at 30 to 40 cents won about 6%.

A real market cannot be that wrong for that long. The lab's limits section diagnoses the problem: YES contracts last traded at 30 to 50 cents won 8% of the time, the mark of stale prints on dead contracts ([lab results](../lab/RESULTS-100.md)). A last trade price is only the price someone paid at some point. If a contract's outcome became clear and nobody traded it again, the old price sits there, looking like a 45% chance on an event that was settled at zero hours before. You could never have bought at that price.

This is why the lab labels its Kalshi strategy rows indicative. The favorite-longshot strategy on Kalshi showed an out-of-sample Sharpe of 91.52 and a compound growth rate of 781.5%. The near-certain harvesting strategy, buying contracts priced 95 to 97 cents a day out, showed a Sharpe of 35.15. Both numbers come from prices nobody could trade, and the lab treats them as an upper bound. The system's summary: Kalshi longshots priced at 30 cents or less returned -72.7% per dollar in last-trade data and favorites +0.7%; those prints can be stale, so the size is an upper bound ([trading system](../07-system/SYSTEM.md)).

What the lab does with it is instructive. It does not trade the 91 Sharpe. It writes a rule, never buy Kalshi longshots, which costs nothing if the bias is smaller than it looks. And it runs a measurement: up to five liquid favorites at 80 to 95 cents, $20 each, bought at the live ask price, closing within 36 hours. The sample brief shows the first five: "No" on rain in Houston, New Orleans, Springfield and Seattle at 88 to 93 cents, and "No" on a Formula 1 pole position at 86 cents ([sample brief](../07-system/SAMPLE-BRIEF.md)). Those are real prices someone would have to pay. A few months of them will show whether the favorite edge survives the move from stale prints to live quotes.

## Fees on Event Contracts

Exchanges charge fees that depend on the price. The deep dive gives both schedules ([prediction markets deep dive](../02-assets/deep/prediction-markets.md)):

- **Kalshi**: fee = ceiling of 0.07 x C x P x (1 - P), rounded up to the next cent, for C contracts at price P in dollars.
- **Polymarket**: taker fee = C x rate x p x (1 - p), with rates of 0.05 for sports, finance, tech, election politics and short BTC markets, 0.01 for other crypto, non-election politics, economics and culture, and zero for geopolitics. Makers, who post orders that wait in the book, pay nothing.

The term p x (1 - p) peaks at 50 cents. For 100 contracts at 50 cents, Kalshi charges 0.07 x 100 x 0.25 = $1.75. Polymarket sports charges $1.25. Polymarket economics charges $0.25. As a share of the money you stake, the fee is the rate times (1 - p): 3.5% at 50 cents on Kalshi and 0.7% at 90 cents. Cheap longshots pay the largest fee share of stake. The fee schedule adds to the longshot bias.

### Worked Example: A Kalshi Favorite With Fees and Kelly

You see a Kalshi contract at 90 cents. You believe the true probability is 93%. Should you buy, and how much?

Step one: the fee per contract. 0.07 x 0.90 x 0.10 = 0.0063, rounded up to $0.01. Your cost per contract is $0.91. For a single contract the rounding makes the fee larger than the formula: it is better to buy in a batch, where the formula applies to the whole order before rounding.

Step two: expected value per contract. You receive $1 with probability 0.93: expected payout $0.93. Cost $0.91. Expected profit 2 cents per contract, about 2.2% of the money staked.

Step three: the Kelly fraction. The atlas Kelly card gives the prediction market form: f* = (p - c) / (1 - c), for true probability p and price c ([Kelly card](../04-quant/Q-kelly.md)). Using the all-in cost of $0.91:

f* = (0.93 - 0.91) / (1 - 0.91) = 0.02 / 0.09 = 0.22

Full Kelly says put 22% of your bankroll on this one contract.

Step four: shrink it. Your 93% is an estimate. The Kelly sizing card warns that on binary contracts a miscalibration of a few points flips the sign of the edge ([Kelly sizing card](../04-quant/09-kelly-sizing.md)). If the truth is 91%, your edge is zero. If it is 89%, you lose money. The lab's system sizes binary contracts at a quarter of Kelly: 0.25 x 0.22 = 5.5% of bankroll. With a $10,000 bankroll that is $550, about 604 contracts.

Step five: check against the lab's own evidence. The lab measured the favorite edge at about +0.7% per dollar on stale prints. Plug a 0.7% edge into the formula at a 90 cent price: f* is about 0.007 / 0.10, or 7%, and a quarter of that is under 2%. The system notes the favorite edge sizes to near zero, which is why it runs at a fixed $20 per contract as a measurement ([trading system](../07-system/SYSTEM.md)).

The arithmetic shows why prediction market edges are fragile. Your whole edge here is two cents. A one-cent fee or a two-point error in your probability erases it. The quarter-Kelly cut is the cushion.

## Resolution Risk

A prediction market contract pays according to its rules, as read by whoever resolves it. That reader can disagree with you.

In 2025 Polymarket listed a market on whether Ukraine's president Zelensky would wear a suit before July. About $237 million traded on it. Polymarket resolves disputes through UMA, a token-holder voting system. UMA's process first found that an outfit he wore at a NATO event qualified. A challenge by token holders reversed it, and the market resolved No despite wide coverage of the outfit ([prediction markets deep dive](../02-assets/deep/prediction-markets.md)). In another case a single holder reportedly used about 5 million UMA tokens to force a Yes on a market about a mineral deal that did not exist, a claim the deep dive grades as single-source.

The deep dive gives a rule for pricing this: treat resolution as a second probability. A contract at price p, on an event with true probability π, with a chance q that the resolution goes against you anyway, has expected value (1 - q) x π - p. On the 90-cent example above, a 2% chance of a bad resolution turns 0.93 into about 0.91, and the edge is gone.

Cross-venue trades carry a cousin of this risk. A YouTube builder found Kalshi and Polymarket prices on the same 15-minute bitcoin event moving apart and back together, with a half-life of about 1.5 seconds. The two venues' settlement rules differ, so the trade is no true arbitrage in the last five minutes ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). The atlas card's open question puts it in one line: settlement-rule mismatch makes cross-venue spreads basis risk; read both rulebooks before calling it arbitrage ([prediction markets and sports card](../04-quant/13-prediction-markets-sports.md)).

## Legal Risk

Kalshi's contracts sit in the middle of a fight over who regulates them. The CFTC asserts exclusive federal jurisdiction. States say sports contracts are gambling under state law. The frontier card records the split as of 27 November 2026 ([legality card](../13-frontier/prediction-market-legality.md)):

| Court | Date | Holding |
|---|---|---|
| Third Circuit, New Jersey | April 2026 | State law preempted, for Kalshi |
| Ninth Circuit, Nevada | August 2026 | State gambling law applies |
| Sixth Circuit, Ohio and Tennessee | 25 September 2026 | State gambling law applies |
| Second Circuit, New York and Connecticut | 2026 | Kalshi and Coinbase injunctions denied pending appeal |

The CFTC has sued several states. New York sued Polymarket on 24 September 2026. In July 2026 the New York Attorney General sued Kalshi, seeking a penalty of about $36 billion ([Kalshi card](../11-people-firms/kalshi.md)). The US Senate banned senators and staff from betting on prediction markets in May 2026. More than 20 suits are pending, and the frontier card names what would settle it: a Supreme Court ruling or Congress amending the Commodity Exchange Act.

For a New Jersey resident, the trading system's venue section is specific: Kalshi in a taxable account only, with no IRS guidance on how event contracts are taxed and a New Jersey petition pending; Polymarket's international site blocks US users, so its prices feed the dashboard only ([trading system](../07-system/SYSTEM.md)).

## Who Wins and Who Loses

The Polymarket card reports that 0.1% of accounts take 67% of the profits and more than 70% of users lose money ([Polymarket card](../11-people-firms/polymarket.md)). A video in the corpus claims 94 to 95% of wallets lose and that arbitrage windows on Polymarket shrank from 12.3 seconds in 2024 to 2.7 seconds in early 2026; the synthesis flags both figures as coming with no source ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

The winners the corpus describes share a few habits. Domer, a well-known prediction market trader, swing trades overreactions to news and tests a big position's counterparty before sizing up. He picks niches from about 2,000 markets and attributes his 2024 loss to position size. He says error bars should cut Kelly-style sizing. A trader called Prophet fades the media narrative and holds to resolution; his edge in a Polish election came from local knowledge, and he sized large on a 14-cent mispricing. Both warn that crowds anchor on the last story. Both say thin non-US books limit how much they can bet. A large single account can distort a thin market, as the 2024 "French whale" did on the US election ([YouTube synthesis](../06-youtube/SYNTHESIS.md)).

Three more lessons from the betting videos in the corpus round out the picture. Liquidity caps size before Kelly does: a market with a few thousand dollars on the book cannot absorb the bet a formula recommends, so the realistic stake is set by the order book. The window for a retail edge is short; once a mispricing is visible on a public site, faster money closes it. And AI tools help with analysis while still misjudging prices, so a model's probability needs the same calibration check as a person's ([YouTube synthesis](../06-youtube/SYNTHESIS.md)). One video's title claims a $400,000 profit; the synthesis notes that no line in the transcript confirms the figure, and that every builder profit number in the corpus is self-reported.

The liquidity point ties back to the deep dive's sample. On 27 November 2026 the most active Polymarket markets traded $1 million to $2 million a day, and a Fed rate market quoted a 0.1 cent spread with about $1.96 million of book liquidity. A sample of 200 open Kalshi events had a top market quoting 67 to 71 cents, a 4-cent spread ([prediction markets deep dive](../02-assets/deep/prediction-markets.md)). A 4-cent spread on a 70-cent contract costs about 3% to cross before any fee.

Sportsbooks have one more defense: they limit winners. Several videos in the corpus report it, and the lab's soft-book strategy card notes that Kaunitz, Zhong and Kreiner earned positive returns betting on football until bookmakers limited them ([lab results](../lab/RESULTS-100.md)). A strategy that wins at a retail book has a short life by design.

## What the Lab Tested

The 100-strategy run covered four prediction market and three sports betting strategies with tradable prices ([lab results](../lab/RESULTS-100.md)):

| Strategy | Data | Out-of-sample Sharpe | Verdict |
|---|---|---|---|
| Final-period momentum: buy the side that gained over the past week, three days before the end | Polymarket, 377 high-volume markets | -0.30 | Failed |
| Probability threshold cross: buy YES the first day the price closes above 60 cents | Polymarket, 377 markets | -1.11 | Failed |
| Poisson goal model, betting Bet365 odds at a modeled edge above 10% | European football, 22 leagues | -2.34 | Failed |
| Soft book value: bet the best listed odds when they beat the average-odds probability less 0.05 | European football | 0.69, t 1.9 | Weak |
| Sports arbitrage, surebets | European football | 5.65 | Indicative |
| Kalshi favorites and near-certain harvest | Kalshi last trades | 91.52 and 35.15 | Indicative |

The Poisson model is the cautionary tale for anyone who wants to be the next Benter. Dixon and Coles found positive returns against 1990s UK bookmaker odds with this kind of model. The lab's plain version, fitted on the two prior seasons of each league, lost 59.7% a year with a maximum drawdown of 100%. Books in the 2010s were sharper than books in the 1990s, and a simple public model was no match for them.

The surebet row shows how a backtest can mislead. A surebet stakes all three outcomes of a football match at the best odds across many bookmakers when those odds add up to less than 100%, locking in a profit whatever happens. Run on the raw data, the lab found 23,520 such arbitrages and a Sharpe of 6.27. After dropping matches where a best price sat more than 10% above the panel average, as a sign of a stale quote, requiring a 1% edge and keeping only half of it to allow for moved prices, voided bets and stake caps, the Sharpe was 4.57 with a compound growth rate of 0.6% a year. Neither version can prove the quotes were live at the same moment, and bookmakers limit accounts that win. So the row is indicative.

None of the prediction market or sports strategies passed the lab's bar.

## Scoring Your Own Forecasts

If you want to trade event contracts, the first skill to build is calibration: when you say 70%, things should happen about 70% of the time. The prediction markets card derives the two standard scoring rules ([prediction markets and sports card](../04-quant/13-prediction-markets-sports.md)).

The **Brier score** for a forecast q of an event that happened (Y = 1) or not (Y = 0) is (q - Y) squared. Forecast 0.8 and the event happens: (0.8 - 1)^2 = 0.04. It does not happen: 0.64. Lower is better. The expected Brier score splits into an irreducible part, the uncertainty of the event, plus your miscalibration squared. You cannot do better than the event's own randomness, and every point of miscalibration costs you.

The **log score** is -ln(q) if the event happened and -ln(1 - q) if not. The card shows the link to trading: the log score is the wealth growth of a Kelly bettor. A forecaster whose log loss beats the market price earns money betting against it at Kelly size, and one whose log loss is worse loses money. A good hit rate is not enough. You have to be better calibrated than the price, after fees.

That makes a practical first step: before betting, write down your probability on 100 events, then score yourself against the market prices on the same events. If the market wins, it wins with your money too.

## Key Takeaways

- An event contract pays $1 if something happens, and its price reads as a probability. Traders' returns sum to zero before fees, so the group loses after them.
- Sportsbooks build their profit into the odds. At -110 on both sides, the overround is 4.76% and the book keeps 4.55% of balanced action; you must win 52.38% to break even. In the lab's football data, Bet365's overround averaged about 7.2% and Pinnacle's about 3.1%.
- Longshots are overpriced. At Pinnacle's close, bets under a 10% implied chance lost about 23 cents per dollar while favorites above 70% returned about +1.2%. The Kalshi version of the curve looks far larger and rests on stale last-trade prints.
- Kelly for a binary contract is (p - c) / (1 - c). A two-cent edge on a 90-cent contract sizes to 22% at full Kelly and vanishes with a one-cent fee or a two-point error, so bet a quarter of Kelly or less.
- Resolution rules and the legal fight between the CFTC and states add risks that show up in no price chart. Read the rulebook first.
- None of the seven prediction market and sports strategies the lab tested passed its bar. The two with spectacular numbers rest on prices nobody could trade.

## Go Deeper

- [Prediction markets and sports card](../04-quant/13-prediction-markets-sports.md): the papers, the scoring rule derivations and the open question on settlement risk.
- [Prediction markets deep dive](../02-assets/deep/prediction-markets.md): fee schedules, liquidity samples and the resolution disputes.
- [Sports trading deep dive](../02-assets/deep/sports-trading.md): vig math, no-vig probabilities and closing line value.
- [Prediction market legality](../13-frontier/prediction-market-legality.md): the circuit split and what would settle it.
