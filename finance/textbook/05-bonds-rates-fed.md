# Chapter 5: Bonds and the Fed

## Ten Votes to Two

On 28 October 2026, twelve people sat around a long table in Washington and decided the price of money for the United States. They were the voting members of the **Federal Open Market Committee**, or FOMC, the group inside the Federal Reserve that sets interest rate policy.

Six weeks earlier, on 16 September, they had raised their target rate by a quarter point. This time the majority voted to hold it where it was: a range of 3.75% to 4.00%. The vote was 10 to 2. Two members, Lisa Cook and Beth Hammack, wanted to raise it again ([fed-funds-target-range](../16-macro/cards/fed-funds-target-range.md)).

The statement they released that afternoon was short. "Economic activity is expanding at a strong pace." "Inflation remains elevated." "The Committee will deliver price stability" ([fed-funds-target-range](../16-macro/cards/fed-funds-target-range.md)).

Within seconds of the release, traders around the world adjusted the prices of trillions of dollars of bonds, mortgages and loans. Your mortgage rate, the yield on your savings account, the price of the stocks in your retirement fund and the interest the US government pays on its debt all moved in response to what those twelve people decided.

To see why, we need three things: what a bond is, how interest rates set bond prices, and how the Fed reaches into the economy through one overnight rate.

## What a Bond Is

A **bond** is a loan you make by buying a piece of paper. The borrower, called the **issuer**, promises to pay you a fixed amount of interest at set times and to pay back the original sum on a set date.

The pieces have names:

- **Face value** or **par**: the amount repaid at the end. Bond prices are quoted per $1,000 or per $100 of face value.
- **Coupon**: the yearly interest payment, stated as a percentage of face value. A $1,000 bond with a 4% coupon pays $40 a year. The name comes from old paper bonds with tear-off coupons you clipped and mailed in to collect.
- **Maturity**: the date the face value is repaid. Chapter 3 introduced this word for loans.
- **Yield**: the return you earn if you buy the bond at today's price and hold it to maturity. When a bond trades at face value, the yield equals the coupon. When the price moves, the yield moves the other way.

Bonds come in many kinds. **Treasuries** are issued by the US government. **Treasury bills** mature in a year or less; **notes** in two to ten years; **bonds** in twenty or thirty years. **Corporate bonds** are issued by companies and pay more than Treasuries to make up for the risk the company defaults. That extra yield is called the **credit spread** ([bonds](../02-assets/bonds.md)).

Treasuries "are the most liquid market on earth" and are exempt from SEC registration; corporate bonds trade over the counter, meaning dealer to dealer, with wider spreads, and FINRA's TRACE system reports their trades ([bonds](../02-assets/bonds.md)). You can buy Treasuries directly from the government at TreasuryDirect, or through bond ETFs that charge 0.03% to 0.20% a year.

## Bonds Over the Long Run

Chapter 4 gave the headline numbers. US government bonds returned 1.6% a year after inflation from 1900 to 2025, and Treasury bills 0.5% ([LONG-RUN-RETURNS](../01-money-history/LONG-RUN-RETURNS.md)). Across 16 rich countries from 1870 to 2015, bonds averaged 2.50% real with a standard deviation of 10.74%, and bills 0.98% with a standard deviation of 6.01% ([LONG-RUN-RETURNS](../01-money-history/LONG-RUN-RETURNS.md)).

Bonds earn less than stocks because they promise less. A bondholder gets a fixed stream of payments and nothing more if the borrower thrives. In exchange, the bondholder stands ahead of shareholders in the waterfall and gets steadier returns. The UBS Yearbook finds that bonds beat bills in every country with a continuous history except Portugal ([LONG-RUN-RETURNS](../01-money-history/LONG-RUN-RETURNS.md)).

Bonds have one enemy above all: inflation. A bond's payments are fixed in dollars. If prices rise faster than expected, each payment buys less. Chapter 2 showed that inflation reached 14.6% in March 1980 ([X-1971](../01-money-history/crises/X-1971.md)). A bond bought in 1970 with a 7% coupon lost buying power every year of that decade. The atlas trader view on 1971 lists bonds as the losing side of "the long inflation trade" through 1980 ([X-1971](../01-money-history/crises/X-1971.md)).

## Why Bond Prices Fall When Rates Rise

This is the single most important mechanic in the bond market, and the one that sank Silicon Valley Bank in Chapter 3.

Suppose you own a 10-year Treasury that pays a 2% coupon: $20 a year on $1,000 of face value. You bought it at $1,000 when 10-year rates were 2%.

Now rates rise. New 10-year Treasuries pay 4.91%, which is where the 10-year yield stood on 24 November 2026 ([bonds](../02-assets/bonds.md)). A new $1,000 bond pays $49.10 a year.

Someone choosing between your bond and a new one will not pay $1,000 for your $20 a year when $1,000 buys $49.10 a year elsewhere. To sell your bond, you must cut its price until its total return, coupons plus the gain to $1,000 at maturity, matches 4.91% a year. The price that does that is about $774, as the worked example below shows.

Rates and prices move like the two ends of a seesaw. When yields go up, prices of existing bonds go down. When yields go down, prices go up.

## Duration: How Much a Bond Moves

How far the price falls depends on how long the bond has left to run. A bond maturing next month barely moves: you will get your $1,000 back in weeks. A bond maturing in thirty years moves a lot, because you are stuck with the low coupon for three decades.

The measure of this sensitivity is **duration**, roughly the number of years until you get your money back, weighted by when each payment arrives. A bond with a duration of 8 loses about 8% of its price for each one point rise in yields. A bill with a duration of a few months hardly moves.

The atlas recorded the real-world scale. TLT, a fund holding long-term Treasuries with high duration, fell 48.4% from August 2020 to October 2023, as yields rose from near record lows ([X-2023-svb](../01-money-history/crises/X-2023-svb.md)). The safest borrower on Earth, the US government, never missed a payment, and holders of its long bonds still lost half their money on paper.

Safe from default and safe from price swings are two separate kinds of safety. Treasuries carry almost no default risk. Long Treasuries carry plenty of **interest rate risk**.

## Worked Example: Pricing a Bond

Here are the numbers behind the seesaw. The only market input is the 10-year Treasury yield of 4.91% on 24 November 2026 from the [bonds](../02-assets/bonds.md) card. For simplicity, coupons are paid once a year.

A bond's price is the value today of every payment it will make, each discounted at the current yield. Chapter 4 introduced discounting: money later is worth less than money now.

**Step 1. The bond.**
Face value $1,000. Coupon 2%, so $20 a year. Ten years to maturity.

**Step 2. Discount each payment at 4.91%.**
The first $20 arrives in one year: worth $20 ÷ 1.0491 = $19.06 today.
The second arrives in two years: $20 ÷ 1.0491² = $18.17.
And so on for ten coupons, plus the $1,000 at year ten: $1,000 ÷ 1.0491¹⁰ = $619.
Adding all eleven payments gives **$774.**

**Step 3. The loss.**
The bond cost $1,000 when rates were 2%. It is now worth $774. That is a 22.6% loss, with no default and no bad news about the borrower.

**Step 4. A longer bond.**
Run the same math on a 30-year bond with a 2% coupon. At 4.91%, its price is about **$548.** The loss is 45%, twice as large, because duration is longer. That matches the size of TLT's fall in the [X-2023-svb](../01-money-history/crises/X-2023-svb.md) card.

**Step 5. The other direction.**
Take a new 10-year bond with a 4.91% coupon, priced at $1,000. If yields fall one point to 3.91%, its price rises to about **$1,081.** If yields rise one point to 5.91%, it falls to about **$926.** A one-point move in rates shifts a 10-year bond's price by about 7% to 8% either way.

**Step 6. What it means for you.**
If you hold the 2% bond to maturity, you get every coupon and your $1,000 back. The $774 is a loss only if you must sell before then. SVB's tragedy was being forced to sell. A household that buys a bond and holds it to the end faces inflation risk, and only faces price risk if plans change.

## Corporate Bonds and Credit Spreads

A Treasury carries almost no risk of default. A company's bond does. To lend to a company, investors demand the Treasury yield plus extra pay for the chance of not being repaid. That extra pay is the **credit spread**.

Credit ratings sort companies by risk. **Investment grade** bonds come from companies judged likely to repay. **High yield** bonds, also called **junk bonds**, come from riskier companies and pay more. On 24 November 2026, the average spread over Treasuries was 0.98 points for investment grade and 3.72 points for high yield ([credit-spreads-hy-ig](../16-macro/cards/credit-spreads-hy-ig.md)).

So a high yield bond with the same maturity as a 4.91% Treasury might pay around 8.6%. Whether that is a good deal depends on how many of those companies default and how much bondholders recover when they do.

Spreads move with fear. The atlas notes that they "widen with equity drawdowns and lead defaults" ([credit-spreads-hy-ig](../16-macro/cards/credit-spreads-hy-ig.md)). In a crisis, investors flee risky debt and pile into Treasuries, so corporate bond prices fall even as Treasury prices may rise. In late 2026, the atlas flags a divergence: spreads were tight while measures of stock market fear were high, a mismatch worth watching.

## Who Lends to the US Government

Every Treasury has a buyer. Knowing who they are helps explain why yields move.

Foreigners held $9,241.2 billion of Treasuries in September 2026, about the same as a year earlier. Japan held the most at $1,063.1 billion, down $126 billion on the year. China held $563.9 billion, down $135 billion. The United Kingdom and the Cayman Islands rose, but the atlas cautions that both are custody centers, places where securities are held on behalf of others, so "custody shifts to London, Brussels and Cayman blur who owns what" ([tic-foreign-holdings](../16-macro/cards/tic-foreign-holdings.md)). Foreign governments and central banks held $3,674.7 billion, down almost $200 billion.

The Treasury also chooses how to borrow. Of $32,150.2 billion of marketable debt at the end of October 2026, bills made up $7,381.7 billion, a 23.0% share ([bills-share-tbac](../16-macro/cards/bills-share-tbac.md)). More bills means the government's interest bill tracks the Fed's rate more closely, and it puts more short-term paper into money market funds and, as Chapter 7 shows, into stablecoins. Dollar stablecoin issuers are now bill buyers too: a Bank for International Settlements study found that a $3.5 billion inflow into stablecoins lowers 3-month bill yields by up to 4 basis points within ten days ([stablecoins-tbill-buyers](../16-macro/cards/stablecoins-tbill-buyers.md)).

## A Simple Bond Ladder

How can a household use bonds without taking big interest rate risk? One common method is a **ladder**: split the money across bonds that mature in successive years.

Here is an illustration with round numbers. Put $50,000 into five Treasuries of $10,000 each, maturing in one, two, three, four and five years. Each year, one bond matures and returns $10,000. You either spend it or buy a new 5-year bond at the end of the ladder.

The ladder has two virtues. First, you never need to sell a bond before maturity, so price swings from rate changes stay on paper. The worked example's $774 bond is a loss only if sold early; a ladder makes early sales rare. Second, as rates change, you reinvest a fifth of the money each year at the new rate. When rates rise, as in 2022 to 2026, each new rung earns more. When rates fall, the older, higher-coupon rungs keep paying.

A ladder does not protect against inflation. If prices rise faster than the yields you lock in, the money loses buying power, as every fixed claim did in the 1970s. TIPS, whose yield is quoted after inflation, are the tool for that risk.

## The Yield Curve

Treasuries of different maturities pay different yields. Plot them on a chart, with maturity on the bottom and yield up the side, and you get the **yield curve**.

On 24 November 2026, the curve looked like this ([treasury-yields-curve](../16-macro/cards/treasury-yields-curve.md)):

| Maturity | Yield |
|---|---|
| 3-month bill | 4.36% |
| 2-year note | 4.63% |
| 10-year note | 4.91% |

In most years the curve slopes upward: longer loans pay more. Lenders want extra pay for tying money up longer and bearing more interest rate risk. That extra pay is the **term premium**. The atlas cites the Kim-Wright model's estimate of the 10-year term premium at 0.89% for the week of 20 November 2026 ([term-premium-acm](../16-macro/cards/term-premium-acm.md)).

Sometimes the curve **inverts**: short-term rates rise above long-term ones. That happens when the Fed pushes short rates up and investors expect it to cut them later, in many cases because they expect a recession.

![10-year minus 3-month Treasury yield](figures/ch5-yield-curve.png)

*Figure 5.1. The 10-year Treasury yield minus the 3-month yield, monthly average, 1982 to 2026, from the FRED series T10Y3M in the atlas lab. Orange marks an inverted curve. Grey bands are recessions.*

In Figure 5.1, orange patches come before most grey bands. The New York Fed uses this spread to estimate the chance of a recession twelve months ahead. Its model put that chance at 12.4% for October 2027, based on a spread of 0.51 points in late November 2026 ([yield-curve-recession](../16-macro/cards/yield-curve-recession.md)).

The atlas lists inversions in June 1973, December 1978, November 1980, August 2000, August 2006, June 2019 and November 2022. But it also warns: "The November 2022 inversion lasted into 2025 and the S&P 500 rose through it, so inversion is a regime marker and a poor timer" ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)). The curve says the Fed is tight. It does not say when something breaks, and investors who sold everything at the first inversion missed years of gains.

## The Federal Reserve

Chapter 1 told how the Fed was born in 1913 after the Panic of 1907. Its machinery today looks nothing like the 1913 design.

The Federal Reserve Act charged the Fed with providing "a safer, more flexible, and more stable" monetary system ([M-cb](../01-money-history/eras/M-cb.md)). In practice the FOMC pursues that goal, and its promise to "deliver price stability," mostly through one tool: the price of overnight money ([fed-funds-target-range](../16-macro/cards/fed-funds-target-range.md)).

The **federal funds rate** is the rate banks charge each other for overnight loans of **reserves**. Reserves, from Chapter 3, are deposits that banks hold at the Federal Reserve. Only banks and a few other institutions hold them. They settle payments between banks and are "the base layer of the dollar" ([bank-reserves](../16-macro/cards/bank-reserves.md)). On 18 November 2026, banks held $2,979.7 billion of reserves at the Fed ([bank-reserves](../16-macro/cards/bank-reserves.md)).

The FOMC sets a **target range** for the fed funds rate, a quarter point wide. Since September 2026 that range has been 3.75% to 4.00%; the actual effective rate was 3.88% on 25 November 2026 ([fed-funds-target-range](../16-macro/cards/fed-funds-target-range.md)).

## How the Fed Hits Its Target

Before 2008, the Fed steered the rate by adjusting the supply of reserves every day, buying or selling a small amount of Treasuries. Reserves were scarce, so small changes moved the rate.

Today the system works differently. In January 2019 the FOMC formally adopted what it calls an **ample reserves** framework. Reserves are kept plentiful enough that small changes in supply do not move overnight rates. Instead the Fed sets the rate directly through the interest it pays ([ample-reserves-framework](../16-macro/cards/ample-reserves-framework.md)).

The key tool is **interest on reserve balances**, or IORB: the rate the Fed pays banks on the reserves they hold at the Fed. No bank will lend reserves to another bank for less than it can earn by leaving them at the Fed, so IORB anchors the fed funds rate from inside the target range ([iorb](../16-macro/cards/iorb.md)). IORB was 3.90% from 29 October 2026.

A second tool, the overnight reverse repo facility, sets a floor for money market funds and other non-banks that cannot hold reserves ([iorb](../16-macro/cards/iorb.md)). Together they form a fence around the target range.

When the FOMC raises the target range, it raises IORB and the other administered rates by the same amount. Within hours, the rates banks pay and charge for overnight money rise to match. That change then ripples outward.

## How One Overnight Rate Moves Everything

The Fed sets only the overnight rate, the shortest in the market. How does that reach a 30-year mortgage?

Through expectations. The yield on a 2-year Treasury is roughly the average of where investors expect the overnight rate to be over the next two years, plus a small premium. If the Fed raises rates and signals more to come, 2-year yields jump. On 24 November 2026 the 2-year yield of 4.63% sat 63 basis points above the top of the Fed's range, which means "the curve prices further hikes or a higher-for-longer path" ([fed-funds-target-range](../16-macro/cards/fed-funds-target-range.md)). A **basis point** is one hundredth of a percentage point; 63 basis points is 0.63%.

That gap tells you something about how markets read the Fed. The committee had paused in October. Bond traders, looking at inflation above 4% and a Taylor rule pointing far higher, bet that the pause would not last. When the market and the Fed disagree about the path, the 2-year yield is where the disagreement shows, and every FOMC statement and press conference either narrows or widens it.

The 10-year yield adds a longer view of policy, plus inflation expectations, plus the term premium. Mortgage rates track the 10-year closely, with a spread on top. Corporate borrowing costs track Treasuries plus a credit spread. Stock valuations use these rates as the base of the discount rate, as Chapter 4 showed.

![Fed funds rate and 10-year Treasury yield](figures/ch5-fedfunds-vs-10y.png)

*Figure 5.2. The federal funds rate and the 10-year Treasury yield, monthly, 1954 to 2026, from the FRED series FEDFUNDS and GS10 in the atlas lab. Grey bands are recessions.*

Figure 5.2 shows the two rates moving together over decades, with the 10-year smoother than the overnight rate. The great hill in the middle is the inflation era of Chapter 2: both rates rose through the 1970s and peaked under Volcker in 1981. In June 1981 the fed funds rate stood at 19.10% and the 10-year yield at 13.47% ([X-volcker](../01-money-history/crises/X-volcker.md)). From there, rates fell for four decades. The atlas notes that "13% Treasury yields set up four decades of falling rates" ([X-volcker](../01-money-history/crises/X-volcker.md)), the longest bond bull market in the record. Falling yields meant rising bond prices, year after year.

That long fall ended around 2020. The rise from 2022 is the sharpest since Volcker, and it is why TLT lost almost half its value.

## The Fed's Balance Sheet

The Fed also influences rates by buying and selling bonds in large amounts. Chapter 3 introduced **quantitative easing**, or QE: the Fed creates reserves and uses them to buy Treasuries and mortgage securities. <!-- voice-ignore-next 1 -->
The Bank of England describes QE as intended "to boost the amount of money in the economy directly by purchasing assets, mainly from non-bank financial companies" ([boe-2014-money-creation](../16-macro/cards/boe-2014-money-creation.md)). Buying long bonds pushes their prices up and their yields down, which lowers long-term borrowing costs.

The Fed reports its holdings every Thursday in a release called the **H.4.1**. For the week ending 18 November 2026, its total assets were $6,741.5 billion, including $4,587.1 billion of Treasuries and $1,883.5 billion of agency mortgage-backed securities ([h41-balance-sheet](../16-macro/cards/h41-balance-sheet.md)).

The reverse of QE is **quantitative tightening**, or QT: letting bonds mature without replacing them, which shrinks the balance sheet. The Fed's mortgage holdings fell $186 billion over the year to November 2026 as QT continued ([mbs](../02-assets/mbs.md)). Chapter 6 explains what those mortgage securities are.

The Fed must manage QT with care. If reserves fall too far, short-term funding markets can seize up. That happened in September 2019, and the Fed responded by buying Treasury bills to restore "ample reserve balances" ([ample-reserves-framework](../16-macro/cards/ample-reserves-framework.md)). In October 2026 the Fed again directed bill purchases "to maintain an ample level of reserves" ([h41-balance-sheet](../16-macro/cards/h41-balance-sheet.md)).

## Real Rates and the Neutral Rate

A 4% interest rate means different things when inflation is 1% and when inflation is 5%. What matters for borrowers and savers is the **real interest rate**: the nominal rate minus expected inflation.

The Treasury sells bonds that protect against inflation, called **TIPS** (Treasury Inflation-Protected Securities). Their yield is quoted after inflation, a real yield. On 24 November 2026, the 10-year TIPS yield was 2.79% ([breakevens-tips](../16-macro/cards/breakevens-tips.md)). The gap between the regular 10-year yield and the TIPS yield, called the **breakeven**, shows the inflation rate the market expects. It was 2.12% ([breakevens-tips](../16-macro/cards/breakevens-tips.md)). Markets were pricing long-run inflation near 2.1% while realized CPI ran at 4.1%: in the atlas's reading, "markets price the shock as temporary."

Economists also talk about a **neutral rate**, called **r-star**: "the real short-term interest rate expected to prevail when an economy is at full strength and inflation is stable" ([r-star](../16-macro/cards/r-star.md)). If the real policy rate sits above r-star, policy is slowing the economy. Below it, policy is pushing the economy along.

The New York Fed's Laubach-Williams model estimated r-star at 1.65% in the second quarter of 2026. The real policy rate, fed funds of 3.88% minus core inflation of 3.26%, was 0.62% ([r-star](../16-macro/cards/r-star.md)). By that model, policy in late 2026 sat about a point below neutral: still stimulating the economy, even after the September hike.

## Rules and Judgment

How should the Fed decide where to set rates? Chapter 2 introduced the **Taylor rule**, John Taylor's 1993 formula linking the policy rate to inflation and the output gap ([taylor-rule](../16-macro/cards/taylor-rule.md)). The **output gap** is the percentage by which actual economic output differs from its sustainable level.

The atlas runs the rule on late-2026 data. Core inflation of 3.26% and an output gap of 1.92% give a Taylor rate of 6.85%. Swapping in the New York Fed's r-star and output gap gives 6.14%. Using headline CPI of 4.08% gives 8.07%. The actual range was 3.75% to 4.00% ([taylor-rule](../16-macro/cards/taylor-rule.md)).

That gap between the rule and the actual rate explains the two dissents in October. The atlas notes that "a large rule gap feeds the hawkish dissents of Oct 2026 and keeps 2-year yields above the range" ([taylor-rule](../16-macro/cards/taylor-rule.md)). A **hawk** is a policymaker who leans toward higher rates to fight inflation. A **dove** leans toward lower rates to support jobs.

Why would the majority stay below the rule? The atlas names two reasons: a lower neutral rate than Taylor assumed, or a view that inflation comes from a **supply shock**, a jump in costs such as energy, which rate hikes cannot fix without causing a recession ([taylor-rule](../16-macro/cards/taylor-rule.md)). Bernanke's line from the 1973 oil shock applies: "monetary policy cannot offset the recessionary and inflationary effects of increased oil prices at the same time" ([X-1973-oil](../01-money-history/crises/X-1973-oil.md)).

Households are less patient. The University of Michigan survey found households expected 4.7% inflation over the next year in October 2026, while consumer sentiment stood at 48.0. The atlas calls that combination "a stagflation reading that FOMC hawks cite" ([inflation-expectations](../16-macro/cards/inflation-expectations.md)). **Stagflation** is high inflation combined with weak growth, the condition of the 1970s.

## The 2022 Rate Shock

For four decades after Volcker, bond investors had the wind at their backs. Rates fell, bond prices rose, and bonds cushioned stock market falls. Many investors came to see a mix of stocks and bonds as balanced: when one fell, the other rose.

2022 broke that pattern. Inflation, which had been low for years, surged after the pandemic. The Fed responded with a string of hikes, a quarter point or more at a time, meeting after meeting. The fed funds rate went from 0.20% in March 2022 to 4.65% in March 2023 ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)).

Every bond in the market had to reprice. The worked example above shows the math: a 2% coupon is worth far less when new bonds pay 4% or 5%. Long Treasuries fell by almost half from their 2020 peak ([X-2023-svb](../01-money-history/crises/X-2023-svb.md)). And because higher rates also raise the discount rate on company profits, stocks fell at the same time.

The atlas crisis synthesis records the result under "correlations go to one": "In April 2025 and through 2022, stocks and Treasuries fell together" ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)). The bond cushion failed when the shock was inflation itself. In March 2020, during a growth scare, cash was the only hedge that held ([X-2020-covid](../01-money-history/crises/X-2020-covid.md)).

The 2022 shock also explains the casualties of the following year. The atlas ties the Fed's rise from 0.2% to 4.65% to both the 2022 crypto failures and SVB: "Rising rates in 2022 drained the leverage first" ([X-2022-crypto](../01-money-history/crises/X-2022-crypto.md)). Banks holding long bonds, funds using borrowed money and crypto lenders paying high yields all depended on cheap money. When money stopped being cheap, the weakest broke first. That is signal 4 from Chapter 3, policy tightening into a boom, playing out in real time.

The lesson for an investor: bonds protect a portfolio against recessions and deflation scares. They do not protect against inflation. For that risk, the tools are short maturities, TIPS and real assets.

## Credibility: The Fed's Real Anchor

Chapter 2 ended with a point that returns here. Under gold, the limit on money came from metal. Under fiat, it comes from the central bank's will and from whether people believe in it.

Markets measure that belief every day. The **5-year, 5-year forward inflation rate**, written 5y5y, is the inflation rate the bond market expects for the five years that begin five years from now. It strips out the current shock and asks: does the market think the Fed will get inflation back to target eventually? On 25 November 2026 it stood at 2.11% ([breakevens-tips](../16-macro/cards/breakevens-tips.md)).

That number is the Fed's report card. With CPI running at 4.08% ([cpi](../16-macro/cards/cpi.md)), bond investors still expect inflation near 2% in the long run. They trust the Fed to bring it back. The atlas names the warning sign: "A 5y5y break above its recent range is the market's signal that the Fed is losing the anchor" ([breakevens-tips](../16-macro/cards/breakevens-tips.md)).

If that anchor slipped, the consequences would cascade. Long-term yields would rise to compensate for expected inflation. Bond prices would fall. Mortgage rates would climb. The Fed would face the Volcker choice: accept higher inflation, or raise rates enough to cause a recession. The 1970s show what happens when the anchor is lost and the 1980s show the price of getting it back.

## The Government as Borrower

The largest borrower in the bond market is the US government. It borrows because it spends more than it collects in taxes. The gap is the **deficit**.

In fiscal year 2026, which ran from October 2025 to September 2026, federal receipts were $5,403.3 billion and outlays $7,395.9 billion. The deficit was $1,992.6 billion, $217 billion more than the year before ([federal-deficit](../16-macro/cards/federal-deficit.md)).

Deficits add up to debt. Total public debt was $40,793.3 billion on 24 November 2026, of which $32,953.1 billion was held by the public ([interest-costs](../16-macro/cards/interest-costs.md)). The average interest rate on all that debt was 3.58%, below the current 10-year yield of 4.91%. So each time old, low-coupon debt matures and is replaced, the government's interest bill rises. Federal interest payments ran at $1,328.8 billion a year in the third quarter of 2026 ([interest-costs](../16-macro/cards/interest-costs.md)).

That loop matters for every bond investor. More borrowing means more bonds for the market to absorb. If buyers demand more yield to absorb them, the term premium rises and long rates climb even when the Fed holds still.

## What This Means for You

**Your savings.** Cash and bills earn close to the Fed's rate. On 24 November 2026 the 3-month bill yielded 4.18% ([cash-tbills](../02-assets/cash-tbills.md)). With CPI near 4.1%, that is a real return near zero, in line with the 0.5% long-run average for bills.

**Your bonds.** Match the bond's maturity to when you need the money. Short bonds barely move with rates. Long bonds can lose a quarter or half of their value in a rate shock, as Figure 5.2 and TLT showed. Held to maturity, a Treasury pays back in full.

**Your borrowing.** Mortgage and loan rates follow the 10-year yield and the Fed's path. Chapter 6 covers the mortgage side.

**Your stocks.** Higher real rates raise the discount rate on future profits and pull down valuations, the $100-to-$83 example in Chapter 4.

**The Fed's calendar.** The next meeting after the October 2026 decision was set for 8 and 9 December 2026 ([fed-funds-target-range](../16-macro/cards/fed-funds-target-range.md)). CPI reports, released monthly at 8:30 a.m. Eastern, move 2-year yields because they feed the FOMC's next move ([cpi](../16-macro/cards/cpi.md)).

## Key Takeaways

1. A bond is a loan with fixed payments. US government bonds returned 1.6% a year after inflation from 1900 to 2025, and bills 0.5% ([LONG-RUN-RETURNS](../01-money-history/LONG-RUN-RETURNS.md)).
2. When rates rise, existing bond prices fall, and longer bonds fall more. A 10-year 2% bond repriced at a 4.91% yield is worth about $774 per $1,000; long Treasuries fell 48.4% from 2020 to 2023 ([bonds](../02-assets/bonds.md); [X-2023-svb](../01-money-history/crises/X-2023-svb.md)).
3. The Fed sets one overnight rate, now 3.75% to 4.00%, and steers it by paying interest on reserves; expectations carry that rate out to every other borrowing cost ([fed-funds-target-range](../16-macro/cards/fed-funds-target-range.md); [iorb](../16-macro/cards/iorb.md)).
4. An inverted yield curve marks tight policy and has preceded most recessions since 1973, but it is a poor timer: the 2022 inversion lasted into 2025 while stocks rose ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)).
5. In late 2026, the Taylor rule called for 6.1% to 8.1% against an actual range near 4%, the gap behind two hawkish dissents ([taylor-rule](../16-macro/cards/taylor-rule.md)).
6. The government ran a $1.99 trillion deficit in fiscal 2026 and pays $1.33 trillion a year in interest, which adds supply that long-term bond buyers must absorb ([federal-deficit](../16-macro/cards/federal-deficit.md); [interest-costs](../16-macro/cards/interest-costs.md)).

## Go Deeper

- [Fed Funds Target Range](../16-macro/cards/fed-funds-target-range.md): the October 2026 decision, the vote and how the range is steered.
- [Treasury Yields and Curve](../16-macro/cards/treasury-yields-curve.md): current yields across maturities, updated from FRED.
- [Taylor Rule](../16-macro/cards/taylor-rule.md): the 1993 formula and the atlas's live calculation.
- [Government and Corporate Bonds](../02-assets/bonds.md): the atlas asset card with returns, access routes and fees.
