# Chapter 6: Real Estate and Mortgage Bonds

## The Book That Marked the Top

In February 2006, a housing economist named David Lereah published a book titled *Are You Missing the Real Estate Boom?* Robert Shiller's atlas profile records the moment and what it came to mean: the book's release signaled "the market top for housing prices" ([shiller](../11-people-firms/shiller.md)).

Five months later, in July 2006, the S&P CoreLogic Case-Shiller US National Home Price Index hit 184.61. It would not see that level again for years. By February 2012 it had fallen to 133.99, down 27.4% ([X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)).

The index Lereah's readers were watching traces back to Shiller. A company tied to Shiller's work produced a repeat-sales index, tracking the price of the same houses each time they sold, to study home pricing trends across the nation ([shiller](../11-people-firms/shiller.md)). The book telling people they were missing the boom came out just as the boom ended.

The fall in house prices did more than hurt homeowners. It broke the financial system. Mortgages had been bundled into bonds, the bonds into more bonds, and those bonds funded with overnight borrowing. When the houses lost value, the whole chain lost value, and the run described in Chapter 3 followed.

To understand how a fall in house prices could do that, we need three pieces: how housing earns a return, how a mortgage works, and how mortgages become bonds.

## Real Estate as an Investment

**Real estate** is land and the buildings on it. It comes in two broad kinds: **residential**, where people live, and **commercial**, such as offices, shops, warehouses and data centers ([real-estate](../02-assets/real-estate.md)).

Real estate earns money in two ways. The atlas card puts it as: "Rent net of costs plus price appreciation, with leverage" ([real-estate](../02-assets/real-estate.md)).

**Rent** is what tenants pay to use the property. If you live in your own home, you pay yourself rent in a sense: you avoid paying a landlord. Economists call that **imputed rent**.

**Appreciation** is the rise in the property's price over time.

**Leverage**, from Chapter 3, is buying with borrowed money. Most people buy homes with a mortgage, so their gains and losses on the money they put in are multiplied.

Real estate also has heavy costs. Buying and selling cost 6% to 10% of the price round trip, counting agent fees, taxes and closing costs. Maintenance runs 1% to 2% of the value each year ([real-estate](../02-assets/real-estate.md)). Selling takes months.

## Housing's Long-Run Return

The Jordà-Schularick-Taylor data, used in Chapters 3 and 4, include housing. Across 16 countries from 1870 to 2015, housing returned an average 7.05% a year after inflation, with a standard deviation of 9.98% ([real-estate](../02-assets/real-estate.md)). The compound rate was 6.61% ([LONG-RUN-RETURNS](../01-money-history/LONG-RUN-RETURNS.md)).

That puts housing next to stocks on return, at 6.89%, with less than half the volatility (Figure 4.2 in Chapter 4). It looks like the best asset in the data set.

The atlas adds a caution: the JST paper "computes rents net of estimated costs, so read its methods before comparing with net-of-tax equity returns" ([LONG-RUN-RETURNS](../01-money-history/LONG-RUN-RETURNS.md)). Most of that 7% comes from rent, the income the house produces. Price gains alone are much smaller. And housing returns are measured from estimated prices and rents, while stock returns come from actual trades every second. A smooth-looking index can hide the fact that you cannot sell a house at the index price on any given day.

Public real estate offers a cleaner comparison. A **REIT**, short for real estate investment trust, is a company that owns property, pays out most of its income as dividends and trades on a stock exchange. The FTSE Nareit All REITs index returned 9.02% a year in nominal terms from the end of 1971 to October 2026 ([deep/real-estate](../02-assets/deep/real-estate.md)). Over the five years to October 2026, it returned only 1.25% a year. And REITs swing like stocks: the index fell 6.08% in September 2026 and rose 4.29% in October, "a measure of the daily mark that direct owners never see" ([deep/real-estate](../02-assets/deep/real-estate.md)).

## The Price of a House Over Time

![US home prices, Case-Shiller national index](figures/ch6-home-prices.png)

*Figure 6.1. The Case-Shiller US National Home Price Index, January 1987 = 100, in dollars of the day and after inflation, from the FRED series CSUSHPINSA and CPIAUCNS in the atlas lab.*

Figure 6.1 shows two lines. The blue line is the price in dollars of the day. The orange line divides it by consumer prices, showing what happened to house prices in real terms.

Several things stand out. From the late 1990s to mid-2006, prices climbed far faster than inflation. Then they fell for almost six years. The 27.4% fall in the nominal index ([X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)) is larger still after inflation. From 2012 prices recovered, and they jumped again after 2020. The latest reading in the atlas is 335.75 for September 2026 ([real-estate](../02-assets/real-estate.md)), about 1.8 times the 2006 peak in dollars of the day.

The pattern fits the crisis signals from Chapter 3. Across 18 countries since 1870, real house prices rose a median 15.8% in the five years before a banking crisis, against 7.4% in all years ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)). House prices are where credit booms show up first.

## How a Mortgage Works

A **mortgage** is a loan secured by a house. If the borrower stops paying, the lender can take the house through a legal process called **foreclosure**. The house is the collateral.

The most common US mortgage is the **30-year fixed-rate mortgage**. The borrower pays the same amount every month for 360 months. Each payment covers that month's interest and pays down a little of the principal. In early years most of the payment is interest. In later years most of it is principal. This schedule is called **amortization**.

The **down payment** is the share of the price the buyer pays in cash. The rest is the loan. A buyer who puts 20% down on a $500,000 house borrows $400,000.

Mortgage rates follow longer Treasury yields, which Chapter 5 tied to the Fed's path and inflation expectations. Freddie Mac surveys lenders each week and publishes the average 30-year rate. It peaked at 7.40% on 8 and 15 October 2026 and stood at 7.21% on 25 November 2026 ([mbs](../02-assets/mbs.md)).

![30-year fixed mortgage rate](figures/ch6-mortgage-rate.png)

*Figure 6.2. The Freddie Mac 30-year fixed mortgage rate, weekly, 1971 to 2026, from the FRED series MORTGAGE30US in the atlas lab.*

Figure 6.2 shows the same arc as the Treasury yields in Chapter 5: a climb through the 1970s to a peak in the early 1980s, four decades of decline, and a sharp rise from 2022.

## Worked Example: A $400,000 Mortgage

This example uses the atlas's own calculation from the [deep/real-estate](../02-assets/deep/real-estate.md) card, at the 7.21% rate of 25 November 2026, and extends it.

**Step 1. The payment formula.**
The monthly payment on a fixed-rate loan is P = L × r ÷ (1 minus (1 + r)^(minus n)), where L is the loan, r the monthly rate and n the number of months.
L = $400,000. r = 0.0721 ÷ 12 = 0.006008. n = 360.
P = **$2,717.86** a month ([deep/real-estate](../02-assets/deep/real-estate.md)).

**Step 2. The first payment.**
Interest for the first month: $400,000 × 0.006008 = **$2,403.33.**
Principal paid down: $2,717.86 minus $2,403.33 = **$314.53.**
In month one, 88% of the payment is interest.

**Step 3. After five years.**
Running the schedule forward 60 months leaves a balance of about **$377,360.** After paying $163,000 over five years, the borrower has cut the loan by about $22,600.

**Step 4. Over the full life.**
$2,717.86 × 360 = **$978,430.** The borrower repays $400,000 of principal and about **$578,430** of interest. At 7.21%, interest costs more than the loan itself.

**Step 5. The rate's effect.**
At the 7.40% peak of October 2026, the same loan costs $2,769.52 a month, about $52 more. Over 30 years that is roughly $18,600 more.

**Step 6. The leverage effect.**
Say the buyer put $100,000 down on a $500,000 house. If the house rises 10% to $550,000, the buyer's equity rises from $100,000 to $150,000, a 50% gain, before costs. If the house falls 27.4%, as the national index did from 2006 to 2012, it is worth $363,000, while the loan is still near $395,000. The buyer's $100,000 is gone, and the house is worth less than the debt. A homeowner in that position is said to be **underwater**.

Step 6 is 2008 in miniature, multiplied by millions of households. A buyer who put down 5% instead of 20% has almost no cushion: a fall of a little over 5% puts that buyer underwater, and the 27.4% national decline left such a buyer owing far more than the house was worth.

## Negative Leverage

The atlas deep card adds one more test that applies to anyone buying property to rent out.

The **cap rate**, short for capitalization rate, is a property's yearly net operating income divided by its price. It is the yield a buyer would earn paying all cash. The **mortgage constant** is the yearly payment on a loan divided by the loan amount. At 7.21% on a 30-year loan, it is 12 × $2,717.86 ÷ $400,000 = 8.15% ([deep/real-estate](../02-assets/deep/real-estate.md)).

The rule: "when the cap rate sits below the mortgage constant, debt lowers cash-on-cash yield" ([deep/real-estate](../02-assets/deep/real-estate.md)). Stabilized New York City apartment buildings traded at cap rates of 5% to 5.5% in early 2026 (grade C). A 5.25% cap rate against an 8.15% mortgage constant is **negative leverage**: every borrowed dollar earns less than it costs. The investor is betting entirely on price gains.

Negative leverage was rare during the low-rate years. With mortgage rates above 7%, it is common in late 2026. It is one reason existing-home sales fell to a 3.75 million annual rate in October 2026, the slowest since 2010, with a median price of $416,700, up only 0.4% on the year ([real-estate](../02-assets/real-estate.md)).

## From Mortgages to Bonds

A bank that makes a $400,000 mortgage has tied up $400,000 for 30 years. It could hold the loan, as banks did for most of history. Or it could sell the loan to someone else and use the cash to make a new loan.

Selling loans is the job of **securitization**: pooling many loans together and selling bonds backed by the payments. A **mortgage-backed security**, or MBS, is a bond whose payments come from a pool of mortgages.

The simplest form is a **pass-through**. Each month, homeowners in the pool make their payments. The servicer collects them and passes them through to bondholders in proportion to their share ([pass-through](../02-assets/instruments/mbs/pass-through.md)).

The atlas card gives an illustration. A $1,000,000 pool with a 6.0% pass-through coupon pays $5,000 of interest in month one. If scheduled principal is $1,000 and some borrowers pay off their loans early, prepaying $9,000, the holder receives $15,000 and the pool balance falls to $990,000 ([pass-through](../02-assets/instruments/mbs/pass-through.md)).

The scale is large. Single-family agency MBS outstanding stood at $9.23 trillion at the end of March 2026 ([pass-through](../02-assets/instruments/mbs/pass-through.md)).

## Agency and Private-Label

**Agency MBS** carry a guarantee from one of three government-linked agencies: Ginnie Mae, Fannie Mae or Freddie Mac. The guarantee covers principal and interest, so if homeowners default, the agency pays bondholders. Holders still bear interest rate risk and prepayment risk ([deep/mbs](../02-assets/deep/mbs.md)). Ginnie Mae carries the full faith and credit of the US government. Fannie Mae and Freddie Mac have been in federal conservatorship, meaning government control, since September 2008 ([mbs](../02-assets/mbs.md)).

Of agency MBS at the end of March 2026, 29.1% came from Ginnie Mae, 37.8% from Fannie Mae and 33.1% from Freddie Mac ([pass-through](../02-assets/instruments/mbs/pass-through.md)).

**Private-label MBS** have no agency guarantee. Investment banks pooled loans that did not meet agency standards, including **subprime** loans to borrowers with weak credit. To make these bonds attractive, they sliced the pool into layers called **tranches**. Senior tranches get paid first. Junior tranches absorb losses first. The Financial Crisis Inquiry Commission called this structure a **waterfall** ([deep/mbs](../02-assets/deep/mbs.md)), the same ordering of losses Chapter 3 described for a bank's capital.

The senior tranches could earn a AAA rating even when the underlying loans were weak, on the theory that losses would never reach them. That theory depended on house prices not falling across the whole country at once.

## The Prepayment Puzzle

Mortgage bonds have a quirk that Treasuries do not. American homeowners can pay off their mortgage at any time without penalty, which they do when they sell the house or refinance at a lower rate. Each early payoff returns principal to the bondholder sooner than planned.

The industry measures this with the **CPR**, the conditional prepayment rate: the share of the pool paid off early in a year. The monthly version is the SMM: SMM = 1 minus (1 minus CPR)^(1/12) ([deep/mbs](../02-assets/deep/mbs.md)). A 6% CPR equals an SMM of 0.5143%. A refinancing wave at 20% CPR equals an SMM of 1.8423% a month.

Prepayments work against the bondholder both ways. When rates fall, homeowners refinance, so the bondholder gets money back just when new bonds pay less. When rates rise, nobody refinances, so the bondholder is stuck with low-coupon loans for longer. The atlas puts the late-2026 situation plainly: with the 30-year rate at 7.21%, "most outstanding loans carry lower coupons and have no refinance incentive, so speeds sit near turnover and duration extends" ([deep/mbs](../02-assets/deep/mbs.md)). **Turnover** here means home sales, the main source of payoffs when refinancing stops.

This trait is called **negative convexity**: the bond gains less when rates fall and loses more when rates rise than a plain bond would. Investors demand extra yield to carry it, even on bonds an agency guarantees.

## 2008: How the Chain Broke

The Financial Crisis Inquiry Commission, which Congress created to investigate the crisis, reached its central finding in one sentence: "We conclude this financial crisis was avoidable" ([M-2008](../01-money-history/eras/M-2008.md)).

It traced the pipeline. Speculators, mortgage brokers, lenders and the firms that built MBS, CDOs and synthetic CDOs "each held too little skin in the game and expected to pass risk to the next buyer" ([deep/mbs](../02-assets/deep/mbs.md)). A **CDO**, collateralized debt obligation, pooled tranches of MBS and sliced them again. A **CDO squared** did the same to CDOs. A **synthetic CDO** held no mortgages at all; it was a set of bets on mortgage securities, built from credit default swaps.

A **credit default swap**, or CDS, is a contract where one party pays a regular fee and the other promises to cover losses if a bond defaults. It works like insurance on a bond. AIG, the insurance company, sold large amounts of this protection on mortgage securities. Synthetic CDOs "allowed multiple bets on the same bonds, which multiplied losses" ([deep/mbs](../02-assets/deep/mbs.md)).

The Commission named the main cause: "collapsing mortgage-lending standards and the mortgage securitization pipeline lit and spread the flame of contagion and crisis." And it named a key failure: "the failures of credit rating agencies were essential cogs in the wheel of financial destruction" ([M-2008](../01-money-history/eras/M-2008.md)).

Then came the funding run of Chapter 3. Dealers had funded mortgage bonds in repo. Falling house prices cut the value of that collateral. Lenders demanded more margin. Fire sales spread losses ([X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)). Bear Stearns was rescued in March 2008. Fannie and Freddie went into conservatorship. Lehman failed in September, with no rescue. AIG was rescued the next day. The Commission found that this inconsistency added to the panic ([deep/mbs](../02-assets/deep/mbs.md)).

The atlas trader view on 2008 makes a point about timing: "House prices topped 15 months before stocks and the curve inverted 14 months before them" ([X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)). The housing index was the early warning, for anyone reading it.

## Household Debt and the Long Recovery

Why did a fall in house prices cause such a long recession? Economists Atif Mian and Amir Sufi argued in *House of Debt* that the Great Recession and the Great Depression
<!-- voice-ignore-next 1 -->
"were caused by a large run-up in household debt followed by a significantly large drop in household spending" ([mian-2014](../14-papers/cards/mian-2014-house-of-debt-how-they.md)).

Their logic links back to Step 6 of the worked example. A household whose home falls 27% may lose all its equity. It cuts spending to rebuild savings or to keep up with the mortgage. When millions of households do that at once, stores, factories and builders lose customers, and they cut jobs. The debt that financed the boom drags on the economy long after the crash.

The long-run record shows how central mortgages have become. Jordà, Schularick and Taylor found that "the share of mortgages on banks' balance sheets doubled in the course of the twentieth century, driven by a sharp rise of mortgage lending to households" ([jorda-2016](../14-papers/cards/jorda-2016-the-great-mortgaging-housing-finance.md)). Banks used to lend mostly to businesses. Now they lend mostly against houses. That makes house prices and bank health two sides of one coin.

## Japan's Land Bubble

The US was not the first rich country to learn that house and land prices can fall a long way. Japan's bubble of the late 1980s is the classic case.

After 1987, the Bank of Japan held its discount rate at 2.5%, the lowest in its history to that date ([X-japan-1990](../01-money-history/crises/X-japan-1990.md)). Banks lent against land, rising land prices supported more lending, and the same loop drove stocks. The Nikkei stock index peaked at ¥38,915 in the last trading session of 1989.

The Bank of Japan then raised rates five times, from 2.5% to 6% between May 1989 and August 1990. The Nikkei fell by about half in 1990. Land took longer. Japan's Ministry of Finance history notes that land prices "did not fall for a while even when the Nikkei Stock Average started to decline" ([X-japan-1990](../01-money-history/crises/X-japan-1990.md)). When they did fall, the bad loans stayed on bank books for a decade. The JST database dates Japan's systemic banking crisis from 1997, eight years after the stock peak. The atlas records that the 1989 Nikkei high was not surpassed until February 2024 (grade C).

The lessons carry over to any housing market. Cheap money and bank lending against property feed each other, and the central bank's tightening ends the boom within months: the first hike came seven months before the top. Property also falls slower than stocks, which gives owners time to sell, and lets banks hide losses for years if regulators allow it.

## Rent or Buy

The most common real estate decision is personal: should you rent or buy your home? The mortgage math above answers it with arithmetic.

Buying costs more than the mortgage payment. Using the atlas's ranges, add maintenance of 1% to 2% of value a year, and transaction costs of 6% to 10% of the price spread over the years you stay ([real-estate](../02-assets/real-estate.md)). Add property taxes and insurance, which vary by place.

Renting costs the rent. The money you would have put into a down payment stays invested elsewhere.

Here is a rough comparison with round numbers, using the worked example's $500,000 house and 7.21% mortgage. The monthly payment is $2,717.86. Of the first payment, $2,403.33 is interest, a pure cost, and $314.53 is principal, which is savings you keep. Maintenance at 1.5% of $500,000 adds $625 a month. Before taxes and insurance, the unrecoverable cost of owning in year one is about $2,403 plus $625, or $3,028 a month. The $100,000 down payment could also have earned interest; at the 4.18% bill rate ([cash-tbills](../02-assets/cash-tbills.md)), that forgone income is about $348 a month. So the cost of owning runs near $3,376 a month, against which the owner gains whatever the house appreciates.

If a comparable house rents for $2,800 a month, renting costs less each month, and buying pays off only if prices rise enough over the years you stay. If it rents for $3,800, buying wins even with flat prices. This is the calculation that rising mortgage rates changed in 2022 to 2026. At 7.21%, interest alone on a $400,000 loan costs more than rent on many homes, which helps explain why existing-home sales fell to their slowest pace since 2010 ([real-estate](../02-assets/real-estate.md)).

Two non-financial points shift the answer. Owning fixes your housing cost for 30 years with a fixed-rate loan, which protects against rent increases and inflation. And owning ties you to one place, which costs flexibility if your work moves.

## Commercial Property in 2026

Commercial real estate follows the same math with bigger numbers and different tenants. The atlas notes that "office remains distressed; data center real estate is the growth segment" in 2026 ([real-estate](../02-assets/real-estate.md)).

The CBRE cap rate survey for the first half of 2026 found headline cap rates flat, with neighborhood retail compressing most and infill apartments the most bearish subtype (grade B). Suburban Class A office in Chicago traded at cap rates of 10% to 12.5% (grade C) ([deep/real-estate](../02-assets/deep/real-estate.md)). A cap rate that high means buyers will pay only eight to ten years of income for a building, a sign they expect income to fall as tenants leave.

The office problem and the data center boom both trace to how people work and compute. For a long-run investor, the lesson is the one from REITs: property values follow the income the property can produce, and that income can shift in a few years.

## Slicing Cash Flows

Private-label tranches sliced credit risk. Agency mortgage bonds slice something else: timing.

A **collateralized mortgage obligation**, or CMO, takes a pool of agency pass-throughs and splits its cash flows into tranches with different maturities ([cmo-sequential](../02-assets/instruments/mbs/cmo-sequential.md)). In the simplest version, called **sequential pay**, all principal goes to the first tranche until it is paid off, then to the second, and so on. The atlas example: $300 million of collateral split into three $100 million tranches. If the pool returns $20 million of principal in a month, tranche A receives all of it and B and C receive interest only.

Ginnie Mae describes the economic purpose as "cash flow prioritization; collateral credit is unchanged" ([cmo-sequential](../02-assets/instruments/mbs/cmo-sequential.md)). An investor who wants short, predictable cash takes tranche A. One who wants long exposure takes C. In March 2026, Ginnie Mae issued $23.06 billion of these structures in 11 deals.

The idea of slicing is neutral. Applied to timing on guaranteed loans, it sorts the same safe cash flow for different buyers. Applied to credit on subprime loans, rated by agencies with too little skin in the game, it hid risk until house prices fell everywhere at once.

## The Fed in the Mortgage Market

After 2008, the Fed became one of the largest holders of agency MBS. Its first round of QE bought about $1.75 trillion of securities, much of it MBS ([X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)). In March 2020 it announced at least $200 billion of agency MBS purchases in a single statement ([X-2020-covid](../01-money-history/crises/X-2020-covid.md)).

Buying MBS pushes mortgage rates down. It lowered the cost of buying a home for over a decade.

The Fed is now letting those holdings run off. It held $1.883 trillion of agency MBS on 18 November 2026, down $186 billion in a year ([mbs](../02-assets/mbs.md)). It reinvests the principal it receives into Treasury bills ([h41-balance-sheet](../16-macro/cards/h41-balance-sheet.md)). With the largest buyer stepping back, private investors must absorb more mortgage bonds, which puts upward pressure on mortgage rates.

## Building New Homes

House prices depend on supply as well as credit. If builders add homes faster than households form, prices cool. If they add too few, prices climb.

The Census Bureau counts new homes started each month and permits issued for future building. In October 2026, starts ran at an annual pace of 1,309,000 units and permits at 1,297,000 ([housing-starts-permits](../16-macro/cards/housing-starts-permits.md)). Permits come first, since a builder needs one before breaking ground, so economists watch them as an early signal. The atlas notes that "housing turns early in cycles; permits feed the leading indexes and homebuilder equities."

High mortgage rates hit housing from both sides. Buyers can afford less house at 7.21% than at lower rates. And existing owners, holding old mortgages at lower rates, are reluctant to sell, because moving means giving up their cheap loan. The atlas notes this "low turnover locks prepayments" in the mortgage bond market ([mbs](../02-assets/mbs.md)). It also keeps homes off the market, which props up prices even as sales fall. That is the late-2026 picture: sales at a 16-year low and prices still slightly up on the year ([real-estate](../02-assets/real-estate.md)).

## The Market Where Mortgages Trade

Most agency mortgage bonds trade before the specific loans even exist. The **TBA market**, short for "to be announced," lets lenders sell future pools forward. Buyer and seller agree on the price, coupon, agency and settlement month. The seller names the specific pools on a notification date shortly before settlement, set each month by the industry group SIFMA ([deep/mbs](../02-assets/deep/mbs.md)). In January 2026, for one class of securities, notification fell on 12 January and settlement on 14 January.

The TBA market matters to homebuyers. When you lock a mortgage rate, your lender can hedge by selling a TBA for the coming month. That lets lenders offer a fixed rate weeks before closing. The agency TBA market "trades daily," while private-label MBS trade thinly ([mbs](../02-assets/mbs.md)). The 30-year fixed mortgage rests on this liquid market and on the agency guarantee behind it.

## What Changed After 2008

The crisis left new rules behind. Fannie Mae and Freddie Mac have stayed in conservatorship since September 2008 ([mbs](../02-assets/mbs.md)). The Dodd-Frank Act added **risk retention** rules for private-label securities: the firms that package loans must keep a slice of the risk ([mbs](../02-assets/mbs.md)). That answers the FCIC finding that each link in the chain "held too little skin in the game" ([deep/mbs](../02-assets/deep/mbs.md)).

The bailout cost less than its headline. TARP was authorized at $700 billion, later cut to $475 billion. By 30 September 2023, $443.5 billion had been disbursed and $443.1 billion recovered ([X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)). The deeper cost was the recession: household net worth fell from $69 trillion to $55 trillion and unemployment reached 10% ([X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)).

Rules fix the last crisis. Chapter 3's lesson applies here too: risk moves to whatever corner the rules do not cover.

## Owning Real Estate in Practice

The atlas card lists the routes: an owner-occupied home, rental property, public REITs, crowdfunding platforms and Opportunity Zone funds ([real-estate](../02-assets/real-estate.md)). Each carries a different mix of control, cost and liquidity.

**Your own home** is one large asset in one place. Its return includes the rent you do not pay. It is leveraged, illiquid and concentrated in one place, so it pays to keep other savings in assets that do not move with the local housing market.

**Rental property** adds rent income and work. The deep card covers two tax and lending rules that shape it. Under section 1031 of the tax code, an investor can sell one investment property and buy another without paying tax on the gain, if the replacement is identified within 45 days and received within 180 days ([deep/real-estate](../02-assets/deep/real-estate.md)). Under FHA rules, a buyer of a two- to four-unit property can use an owner-occupant loan if at least one borrower moves in within 60 days and plans to stay a year, a strategy called **house hacking** ([deep/real-estate](../02-assets/deep/real-estate.md)).

**REITs** give exposure to property with daily liquidity and no landlord duties, at the cost of stock-like swings.

**Agency MBS funds**, such as MBB and VMBS, charge about 0.04% a year and give you the mortgage lender's side of the trade ([mbs](../02-assets/mbs.md)).

## Four Questions Before You Buy

The mortgage math, the leverage example and the crisis record reduce to a short checklist for any property decision, whether a first home, a rental or a REIT bought through a brokerage account.

**What does it earn?** For a rental, compute the cap rate: net yearly income after all costs, divided by the price. For your own home, compare the full cost of owning, interest plus maintenance plus taxes plus the return your down payment could have earned elsewhere, to the rent on a similar place.

**What does the debt cost?** Compute the mortgage constant: twelve monthly payments divided by the loan. If the cap rate sits below it, every borrowed dollar loses money each year, and the investment depends on price gains ([deep/real-estate](../02-assets/deep/real-estate.md)).

**How much can prices fall before you are underwater?** With 20% down, a fall of about 20% wipes out your equity. The national index fell 27.4% from 2006 to 2012 ([X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)), and local markets fell further. Ask whether you could keep paying, and keep living there, through a fall of that size.

**Where are we in the credit cycle?** Real house prices rise a median 15.8% in the five years before banking crises ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)). Fast credit growth, loosening lending standards and books telling you that you are missing the boom are signs to buy less house and hold more cash. High rates, low sales and negative leverage, the late-2026 picture, are signs that prices face pressure and that patient buyers have time.

None of these questions needs a forecast. They need the price, the rent, the rate and your own budget, the same inputs Lereah's readers had in 2006.

## Key Takeaways

1. Real estate earns rent plus price gains, magnified by leverage. Housing returned 7.05% a year after inflation across 16 countries from 1870 to 2015, mostly from rent ([real-estate](../02-assets/real-estate.md); [LONG-RUN-RETURNS](../01-money-history/LONG-RUN-RETURNS.md)).
2. A $400,000 30-year mortgage at 7.21% costs $2,717.86 a month and about $578,000 in interest over its life ([deep/real-estate](../02-assets/deep/real-estate.md)).
3. Leverage cuts both ways: with 20% down, a 27.4% fall, the size of the 2006 to 2012 drop, wipes out the owner's equity ([X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)).
4. MBS pool mortgages into bonds. Agency MBS carry a guarantee, $9.23 trillion of them; private-label MBS sliced risk into tranches rated on the hope that national prices would not fall ([pass-through](../02-assets/instruments/mbs/pass-through.md); [deep/mbs](../02-assets/deep/mbs.md)).
5. The 2008 crisis ran from loose lending through securitization, ratings and repo funding; the FCIC called it avoidable ([M-2008](../01-money-history/eras/M-2008.md)).
6. House prices rise a median 15.8% in the five years before banking crises, and they topped 15 months before stocks in 2006 ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md); [X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)).

## Go Deeper

- [Real Estate Deep Dive](../02-assets/deep/real-estate.md): cap rates, the mortgage math, 1031 exchanges, FHA rules and REIT returns since 1971.
- [Mortgage-Backed Securities Deep Dive](../02-assets/deep/mbs.md): prepayment formulas, the TBA market and the FCIC record of 2008.
- [X-2008-gfc: Global Financial Crisis](../01-money-history/crises/X-2008-gfc.md): the dates, the bailout figures and the lab data on house prices and stocks.
- [The Big Short](../12-library/books/the-big-short.md): Michael Lewis's account of the investors who bet against the mortgage market.
