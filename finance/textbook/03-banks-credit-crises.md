# Chapter 3: Banks and Why Crises Repeat

## Forty-Two Billion Dollars in a Day

On Thursday, 9 March 2023, depositors at Silicon Valley Bank tried to pull out more than $40 billion. The Federal Reserve's later review quotes the figure and adds a detail that tells you how bad it was: "Deposit outflows were over $40 billion on March 9, and management expected $100 billion more" ([X-2023-svb](../01-money-history/crises/X-2023-svb.md)) the next day.

SVB held about $209 billion in assets. Its clients were mostly tech startups and the venture capital firms that funded them. About 94% of its deposits were above the federal insurance limit at the end of 2022 ([X-2023-svb](../01-money-history/crises/X-2023-svb.md)).

The withdrawals did not happen at teller windows. Founders and investors talked in group chats, saw each other moving money, and clicked buttons on their phones. On Friday, 10 March, California regulators closed the bank ([X-2023-svb](../01-money-history/crises/X-2023-svb.md)). Two days later Signature Bank failed. A week after that, Swiss regulators approved the takeover of Credit Suisse, a global bank, by its rival UBS, and wiped out about CHF 16 billion of a type of Credit Suisse bond ([X-2023-svb](../01-money-history/crises/X-2023-svb.md)).

Here is what makes SVB the right place to start. Almost nothing about it was new. Swap the phones for telegraphs and the startups for railroad men, and the same story played out in 1873. Swap them for stockbrokers in top hats and it played out in 1907. Banks are fragile by design, crises repeat across centuries, and the cures are known. Each of those claims has evidence behind it.

## What a Bank Does

Chapter 1 explained that banks create deposits when they lend. The next step is to see the whole bank at once.

A **balance sheet** is a snapshot of what a business owns and what it owes. It has two sides that must balance:

- **Assets** are what the bank owns: loans it has made, bonds it has bought, cash, and reserves held at the central bank.
- **Liabilities** are what the bank owes: mostly customer deposits, plus money it has borrowed.
- **Equity**, also called **capital**, is the gap between them. Assets minus liabilities equals equity. Equity belongs to the bank's shareholders. It is the cushion that absorbs losses before depositors get hurt.

Here is the key feature. A bank's liabilities and its assets have different time horizons.

Deposits are **short-term**. You can withdraw your checking account today. Loans and bonds are **long-term**. A mortgage runs thirty years. A ten-year bond pays back in ten years. Turning short-term money into long-term loans is called **maturity transformation**. **Maturity** is the date a loan or bond is due to be repaid.

Maturity transformation is the reason banks exist. Savers want their money available on demand. Borrowers want long loans to buy houses and build factories. The bank sits in the middle and serves both. It works because, on a normal day, only a few depositors withdraw at once, and new deposits come in to replace them.

It is also the reason banks fail. If many depositors want their money on the same day, the bank cannot call in a thirty-year mortgage. It has to sell assets, at a loss if markets are stressed, or close its doors.

## Leverage: Why Small Losses Kill Banks

Banks run with thin equity. That is the second half of their fragility, after the maturity mismatch.

**Leverage** is the ratio of assets to equity. A household that buys a $500,000 house with $100,000 down has leverage of 5: assets of $500,000 against equity of $100,000. A bank with $108 of assets and $8 of equity has leverage of 108 ÷ 8 = 13.5.

Leverage multiplies gains and losses on equity. If the bank's assets rise 1%, from $108 to $109.08, its equity rises from $8 to $9.08, a gain of 13.5%. If its assets fall 1%, its equity falls 13.5%. If its assets fall 7.4%, to $100, its equity is gone. At that point the bank owes depositors exactly what it owns, and any further loss lands on them.

Stock buyers in 1929 put down about 10% and borrowed the rest ([X-1929](../01-money-history/crises/X-1929.md)). That is leverage of 10. A 10% fall in stocks wiped them out, and the Dow fell 89%. The 2008 dealers funded mortgage bonds with overnight repo, leverage far higher than a household would accept ([M-2008](../01-money-history/eras/M-2008.md)). In every case, leverage turned a fall in asset prices into a wave of failures, and each forced seller pushed prices lower for the next one.

Bank regulators respond by requiring a minimum amount of capital. More capital means lower leverage and a thicker cushion. The tradeoff is profit: a bank with more equity earns a lower return for its shareholders on the same loans. Every boom brings pressure to thin the cushion, which is Minsky's cycle seen through the balance sheet.

## 1873: Railroads and Bonds

The 1873 panic shows the credit cycle in a pure form. American railroads were built on bond finance. Track built peaked at 7,500 miles in 1872 ([X-1873](../01-money-history/crises/X-1873.md)). Much of the money came from European investors.

In May 1873, the Vienna stock exchange crashed. European capital pulled back, and new railroad bonds could not be sold. On 18 September 1873, Jay Cooke and Company, the bank behind the Northern Pacific railroad's bonds, failed. Its failure set off runs. The New York Stock Exchange closed for ten days. New York bank reserves fell from $50 million to $17 million between September and October ([X-1873](../01-money-history/crises/X-1873.md)).

The damage spread for years: 55 railroads failed by November 1873 and 60 more by September 1874, with about 18,000 business failures from 1873 to 1875. Track built fell to 1,600 miles in 1875 (grade B, [X-1873](../01-money-history/crises/X-1873.md)). The Shiller stock index fell 47.3% from its April 1872 peak to June 1877.

The trader view in the atlas draws the lesson: "Capital-spending booms financed by bonds end when the bond buyers leave" ([X-1873](../01-money-history/crises/X-1873.md)). Stocks peaked 17 months before Cooke failed. The atlas applies the same frame to 2026, where the macro cards flag AI data center builders with refinancing walls between 2026 and 2028 as fitting Minsky's speculative category ([minsky-financial-instability](../16-macro/cards/minsky-financial-instability.md)).

## The Run as an Equilibrium

In 1983, two economists, Douglas Diamond and Philip Dybvig, wrote down a model of this problem. It became one of the most cited papers in banking, with more than 12,000 citations by 2026 ([diamond-1983](../14-papers/cards/diamond-1983-bank-runs-deposit-insurance-and.md)).

Their insight was that a bank has two possible outcomes, and both are stable. In the good outcome, only depositors who need cash withdraw, and the bank works fine. In the bad outcome, everyone withdraws at once, and the bank must sell its assets at fire-sale prices, so the run destroys real value. In their words, the deposit contract has "multiple equilibria, one of which is a bank run" ([diamond-1983](../14-papers/cards/diamond-1983-bank-runs-deposit-insurance-and.md)).

An **equilibrium** is a state where nobody wants to change what they are doing given what everyone else is doing. If you think other depositors will stay, you stay. If you think they will run, you run too, because the first in line gets paid in full and the last gets nothing. The paper calls this the **sequential service constraint**: withdrawals are paid in order of arrival until the bank runs out.

The most unsettling result: runs can happen with nothing wrong at the bank. The atlas summary puts it this way: "Runs follow a shift in expectations; nothing in fundamentals has to change" ([diamond-1983](../14-papers/cards/diamond-1983-bank-runs-deposit-insurance-and.md)). A rumor can do it.

The same paper shows a fix. If the government promises to pay depositors in full, nobody has a reason to run, and the bad equilibrium disappears. The paper concludes "there are circumstances when government provision of deposit insurance can produce superior contracts" ([diamond-1983](../14-papers/cards/diamond-1983-bank-runs-deposit-insurance-and.md)). In the US, the Federal Deposit Insurance Corporation insures bank deposits up to $250,000 per depositor per bank ([cash-tbills](../02-assets/cash-tbills.md)).

Keep that number in mind. SVB's problem was that 94% of its deposits were above it.

## Credit Booms: How the Pressure Builds

Runs are the spark. The fuel builds up over years, and it has a name: credit growth.

The atlas crisis synthesis reads 32 historical crises from Mesopotamia to 2026 and finds that every one starts the same way: "debt rising faster than the income that services it: grain loans against harvests, Medici loans to princes, railroad bonds in 1873, margin loans in 1929, land loans in Japan, subprime in 2007" ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)).

The atlas tested this against the Jordà-Schularick-Taylor database, which covers 18 rich countries from 1870 to 2020 and counts 88 systemic crises. The findings ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)):

- In the year a crisis starts, bank credit to GDP has risen a median 8.7 percentage points over the previous five years, against 3.5 points across all years.
- Real house prices rose a median 15.8% over the five years before a crisis, against 7.4% in all years.
- When five-year credit growth sits in a country's top fifth, the chance of a crisis within two years is 10.9%, against 5.1% otherwise.

**GDP**, gross domestic product, is the total value of goods and services an economy produces in a year. **Credit to GDP** compares a country's bank loans to the size of its economy. When it rises fast, debt is growing faster than the income that has to repay it.

Moritz Schularick and Alan Taylor, two of the database's builders, published the core result in 2012. A one standard deviation rise in five-year real loan growth raises the crisis probability by about 2.8 percentage points against a base rate just under 4% ([schularick-2012](../14-papers/cards/schularick-2012-credit-booms-gone-bust-monetary.md)). **Standard deviation** is a measure of how spread out a set of numbers is; here it means a credit boom of typical large size.

The atlas adds a caution: the signal "doubles the base rate and still misses most years" ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)). Credit booms make crises more likely. They do not tell you when.

## Minsky: Stability Breeds Instability

Why would credit keep growing until it breaks? The economist Hyman Minsky gave an answer that was ignored for decades and then rediscovered in 2008 ([minsky](../11-people-firms/minsky.md)).

Minsky sorted borrowers into three types ([minsky-financial-instability](../16-macro/cards/minsky-financial-instability.md)):

- **Hedge** borrowers "can fulfill all of their contractual payment obligations by their cash flows." Their income covers interest and principal.
- **Speculative** borrowers can pay interest from income but "cannot repay the principle out of income cash flows," so they must keep rolling over their debts with new loans.
- **Ponzi** borrowers have cash flows insufficient for "either the repayment of principle or the interest due," so they must sell assets or borrow more just to pay interest.

**Principal** is the original amount borrowed. **Interest** is the fee for borrowing it.

Minsky's second theorem holds the punch: "over periods of prolonged prosperity, the economy transits from financial relations that make for a stable system to financial relations that make for an unstable system" ([minsky-financial-instability](../16-macro/cards/minsky-financial-instability.md)).

Here is the mechanism in plain words. After a crash, lenders and borrowers are cautious. Most debt is hedge finance. Years pass without disaster. Lenders relax standards. Borrowers take on more debt because asset prices keep rising and refinancing is easy. Hedge finance gives way to speculative, and speculative to Ponzi. The calm itself causes the risk-taking that ends it. As Minsky wrote in 1974, "the financial system swings between robustness and fragility and these swings are an integral part of the process that generates business cycles" ([minsky](../11-people-firms/minsky.md)).

## The Shape of a Crisis

The atlas finds the same signals across centuries. Four of them map directly onto banking ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)):

**Short funding against long or illiquid assets.** "1907 trusts funded stocks with overnight call money. 2008 dealers funded mortgage bonds in repo. SVB funded long Treasuries with uninsured deposits." The speed of the run has risen with technology: "weeks in 1907, one day in 2023." An **illiquid** asset is one that is hard to sell fast without a loss.

**The price of liquidity spikes first.** Short-term borrowing rates jump before asset prices crash. **Liquidity** means the ability to turn something into cash fast at a fair price.

**Policy tightening into a boom.** The New York Fed's discount rate was 6% in August 1929. Fed funds rose to 5.25% in 2006 and from 0.2% to 4.65% between March 2022 and March 2023, ahead of SVB.

**Correlations go to one.** In a panic, everything falls together, and diversification across assets that share a funding source fails. **Correlation** measures how two prices move together. "Going to one" means they all move in lockstep.

![Fed funds rate and recessions](figures/ch3-fed-funds-and-recessions.png)

*Figure 3.1. The federal funds rate, 1954 to 2026, from the FRED series FEDFUNDS in the atlas lab data. Grey bands are recessions as dated by the National Bureau of Economic Research.*

Look at Figure 3.1 with that third signal in mind. Before most grey bands, the blue line climbs. The Fed raises rates to cool a boom, and some time later the economy falls into recession. The pattern is not a law; the Fed sometimes raises rates without a recession following. But the climb-then-grey sequence repeats across seven decades.

## 1907: The Panic That Built the Fed

On 16 October 1907, two speculators, F. Augustus Heinze and Charles Morse, failed in an attempt to corner the stock of United Copper ([X-1907](../01-money-history/crises/X-1907.md)). To **corner** a stock means to buy so much of it that short sellers must buy from you at any price. When the corner failed, the stock collapsed, and depositors grew worried about the banks and trust companies linked to the two men.

**Trust companies** were lightly regulated banks of the time. They held about 5% of deposits as cash reserves against 25% at national banks, and they lent deposits overnight to stock buyers as **call money**, loans the lender can recall on demand ([X-1907](../01-money-history/crises/X-1907.md)).

On 22 October, the Knickerbocker Trust suspended payments after nearly $8 million of withdrawals. The rate on call money jumped from 9.5% to 70%, and on 24 October it hit 100% ([X-1907](../01-money-history/crises/X-1907.md)). A 100% interest rate means lenders demanded double their money back on an overnight loan. Between August and December, New York trusts lost over 36% of their deposits.

There was no central bank to stop it. Instead, J.P. Morgan, the most powerful private banker in the country, gathered other bankers and organized private rescues ([X-1907](../01-money-history/crises/X-1907.md)). It worked, barely. The Fed's history site calls the panic "the first worldwide financial crisis of the twentieth century."

Congress concluded that the country could not rely on one aging banker to stop panics. The result was the Federal Reserve Act of 1913 ([X-1907](../01-money-history/crises/X-1907.md); [M-cb](../01-money-history/eras/M-cb.md)).

The atlas trader view picks out the tell: "lightly reserved lenders funding equities overnight. Call-money rates were the price of liquidity, and their jump from 9.5% to 100% marked the climax" ([X-1907](../01-money-history/crises/X-1907.md)).

## 1929 to 1933: When the Lender Failed to Lend

The Fed existed by 1929. That did not prevent the worst banking collapse in US history.

The Dow Jones Industrial Average, an index of 30 large US companies, peaked at 381.17 on 3 September 1929. It fell nearly 13% on 28 October and nearly 12% on 29 October, and bottomed at 41.22 on 8 July 1932, 89% below the peak ([X-1929](../01-money-history/crises/X-1929.md)). Investors had bought stocks **on margin**, meaning with borrowed money, at about 10% down ([X-1929](../01-money-history/crises/X-1929.md)). A 10% fall wiped out their whole stake.

The crash alone did not cause the Depression. The banks did. Waves of bank failures from 1930 onward shrank the money supply. From fall 1930 to winter 1933, the money supply fell nearly 30% and prices fell about 30% ([X-1929](../01-money-history/crises/X-1929.md)). Recall from Chapter 1 that most money is bank deposits. When a bank fails, its deposits vanish, and so does that money.

The Fed's response was weak. "The Fed's 1931 and 1932 expansions were too small or reversed," the atlas card says, and the gold standard tied its hands ([X-1929](../01-money-history/crises/X-1929.md)). The Fed's own history site concludes that "the downturn hit bottom in March 1933, when the commercial banking system collapsed."

Ben Bernanke, who would later chair the Fed, built his academic career on this episode. His 1983 paper studied how bank failures themselves, apart from the fall in money, deepened the Depression ([bernanke](../11-people-firms/bernanke.md)). His atlas profile notes that before his work, the dominant view was Milton Friedman's: the Depression was caused by the Fed letting the money supply shrink. Both views point to the same lesson. When banks fail in waves and nobody steps in, a recession becomes a depression.

Irving Fisher, writing in 1933, described the spiral: debts are paid off, deposits shrink, prices fall, net worth falls further, bankruptcies spread, and "the more the debtors pay, the more they owe" ([debt-deflation-fisher](../16-macro/cards/debt-deflation-fisher.md)).

## How Deep Do Stocks Fall?

![US stocks: real fall from the previous high](figures/ch3-real-stock-drawdowns.png)

*Figure 3.2. How far US stocks stood below their previous peak, after inflation, 1871 to 2024. Computed from the real S&P composite price in Robert Shiller's data file in the atlas lab.*

A **drawdown** is the fall from a previous high to a later low. Figure 3.2 plots the real drawdown of the US stock market for every month since 1871. The zero line is a new high; anything below it is a loss from the last peak.

Each orange valley is a crisis or a bear market. The atlas lab measures the big ones:

- **1907:** the S&P composite fell 37.7% nominal and 40.3% real from September 1906 to November 1907 ([X-1907](../01-money-history/crises/X-1907.md)).
- **1929 to 1932:** down 84.8% nominal and 80.6% real from September 1929 to June 1932 ([X-1929](../01-money-history/crises/X-1929.md)).
- **1973 to 1974:** down 43.4% nominal and 53.5% real ([X-1973-oil](../01-money-history/crises/X-1973-oil.md)).
- **2007 to 2009:** the S&P 500 down 57% from October 2007 to March 2009 ([X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)).

The valleys differ in depth and length. The deepest and longest come when banks fail in large numbers: 1929 to 1932 and 2008. Chapter 4 returns to this chart from the investor's side.

## 2008: The Shadow Bank Run

The 2008 crisis is the subject of Chapter 6 from the housing side. Here we look at it as a bank run.

By 2007, much lending no longer ran through traditional banks with insured deposits. It ran through **shadow banks**: investment banks, money market funds and other firms that did bank-like things without bank rules or deposit insurance. They funded long-term mortgage securities with short-term borrowing called **repo** and **commercial paper** ([M-2008](../01-money-history/eras/M-2008.md)).

**Repo**, short for repurchase agreement, is a loan where the borrower sells a security and agrees to buy it back the next day at a slightly higher price. In effect it is an overnight loan backed by collateral. **Collateral** is an asset pledged to secure a loan, which the lender keeps if the borrower fails to pay. **Commercial paper** is short-term IOUs issued by companies.

When house prices fell from 2006, the mortgage securities lost value. Repo lenders demanded more collateral or stopped lending. The atlas card describes the spiral: "Falling house prices cut collateral values, lenders demanded more margin, and fire sales spread losses" ([X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)).

This was a bank run without bank deposits. Bear Stearns was rescued in March 2008 through a sale to JPMorgan Chase with Fed help. Lehman Brothers filed for bankruptcy on 15 September 2008. The next day the Fed supported AIG, the insurance giant ([M-2008](../01-money-history/eras/M-2008.md); [X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)).

The response was enormous. Congress authorized the Troubled Asset Relief Program, **TARP**, at $700 billion on 3 October 2008. Dodd-Frank later cut it to $475 billion; $443.5 billion was disbursed and $443.1 billion recovered by 30 September 2023 ([X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)). The Fed cut its policy rate from 5.25% in September 2007 to between 0 and 0.25% by December 2008 and bought about $1.75 trillion of securities in its first round of **quantitative easing**, or QE, which means a central bank creating money to buy bonds ([X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)).

The damage still ran deep. The recession lasted from December 2007 to June 2009. Unemployment peaked at 10% in October 2009. US household net worth fell from $69 trillion to $55 trillion ([X-2008-gfc](../01-money-history/crises/X-2008-gfc.md)).

The official inquiry, the Financial Crisis Inquiry Commission, opened its conclusions with one sentence: "We conclude this financial crisis was avoidable" ([M-2008](../01-money-history/eras/M-2008.md)).

## Worked Example: Why SVB Failed

Now return to SVB with the tools from this chapter. SVB's assets were mostly long-term bonds bought when interest rates were low, funded by uninsured deposits from a concentrated client base ([X-2023-svb](../01-money-history/crises/X-2023-svb.md)). When rates rose, the bonds lost value.

Why does a bond lose value when rates rise? Chapter 5 explains in full, but here is the short version. A bond pays a fixed amount of interest. If new bonds pay more, nobody will pay full price for your old, lower-paying bond. Its market price falls until its yield matches the new rate. The longer the bond, the bigger the fall.

The atlas gives the scale of that fall: TLT, a fund holding long-term Treasury bonds, fell 48.4% from August 2020 to October 2023 ([X-2023-svb](../01-money-history/crises/X-2023-svb.md)). The atlas calls this "the duration loss banks held."

Let us build a simplified bank to see the mechanics. The balance sheet numbers below are illustrative round figures chosen for easy math; only the 94% uninsured share and the 48.4% TLT fall come from the atlas card.

**Step 1. The bank in 2021.**
Deposits: $100. Equity: $8. Total funding: $108.
Assets: $108 of long-term Treasury bonds.
Uninsured deposits: 94% of $100 = **$94.**

**Step 2. Rates rise.**
Suppose the bank's bonds fall in price by 20%, well under the 48.4% fall in the longest Treasuries.
New bond value: $108 × 0.80 = **$86.40.**

**Step 3. Compare assets to deposits.**
The bank owes depositors $100. Its bonds are worth $86.40 if sold today.
Shortfall: $100 minus $86.40 = **$13.60.**
Equity was $8. The loss of $21.60 on the bonds exceeds it. On a market-value basis, the bank is insolvent. **Insolvent** means liabilities exceed assets.

**Step 4. Why nobody noticed until they did.**
Accounting rules let banks carry bonds they intend to hold to maturity at their purchase price. On paper, the bank still showed $108 of assets. If no one withdrew, the bonds would pay back in full at maturity, and the bank would survive.

**Step 5. The run.**
Depositors with $94 of uninsured money do the math. If the bank has to sell bonds to pay withdrawals, it locks in the loss. The first to withdraw gets 100 cents on the dollar. The last may get much less. This is the Diamond-Dybvig run equilibrium in practice. On 9 March 2023, SVB depositors pulled over $40 billion, about a fifth of the bank's total assets, in one day ([X-2023-svb](../01-money-history/crises/X-2023-svb.md)).

**Step 6. The lesson.**
SVB took no exotic bets. It bought the safest bonds in the world. Its problem was maturity transformation plus uninsured deposits plus a fast rise in rates: "short funding against long assets," signal 2 from the crisis synthesis ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)).

The atlas trader view says the loss "sat in public data: long-bond prices fell by half and bank call reports showed securities and uninsured deposit shares" ([X-2023-svb](../01-money-history/crises/X-2023-svb.md)). A screen on unrealized losses against capital and on uninsured deposits would have flagged SVB in advance.

## Who Loses First

When a bank fails, losses are shared out in a set order. Lawyers call it the **capital structure** and investors call it the **waterfall**. Equity holders lose first, because they own whatever is left after everyone else is paid. Next come holders of the bank's riskier bonds. Senior creditors and depositors come last, and insured depositors are protected by the government.

Credit Suisse in March 2023 broke that expected order. Swiss regulators approved its takeover by UBS on 19 March and announced "a complete write-down of the nominal value of all AT1 debt of Credit Suisse in the amount of around CHF 16 billion" ([X-2023-svb](../01-money-history/crises/X-2023-svb.md)). **AT1 bonds**, short for Additional Tier 1, are bonds that banks issue with fine print allowing regulators to wipe them out in a crisis, so they count toward the bank's cushion. In this case the AT1 holders were wiped out while shareholders received some UBS stock. The atlas card puts it plainly: the merger "wiped AT1 holders ahead of shareholders" ([X-2023-svb](../01-money-history/crises/X-2023-svb.md)).

For an investor the lesson is simple to state. Before buying any claim on a bank, read where it sits in the waterfall and what the fine print allows. A bond that pays more than the bank's deposits do pays more because it stands closer to the front of the loss line.

The same logic returns in Chapter 6, where mortgage securities were cut into slices that took losses in order, and in Chapter 7, where stablecoin holders must ask what stands between them and a loss.

## What Stops a Crisis

If crises repeat, so do the cures. The atlas lists them: "A lender of last resort that commits without limit: Hamilton in 1792, Morgan in 1907, the Fed on 20 Oct 1987, Draghi on 26 Jul 2012, the Fed on 15 and 23 Mar 2020" ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)).

A **lender of last resort** is an institution, normally the central bank, that lends to solvent banks when nobody else will, so that a panic does not force them to sell good assets at fire-sale prices.

The key word is "without limit." A partial backstop invites the market to test it. The atlas notes: "Where the backstop was small or reversed, as in 1931 to 1932, the fall continued. Price bottoms in the lab data cluster within days of these commitments" ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)).

March 2020 shows the modern version. As the pandemic hit, the S&P 500 fell 34% in 23 trading days from 19 February. Even Treasury bonds sold off as dealers' balance sheets clogged. On 15 March the Fed cut rates to between 0 and 0.25% and announced purchases of at least $500 billion of Treasuries and $200 billion of mortgage securities. It then pledged to buy without limit, and stocks bottomed on 23 March ([X-2020-covid](../01-money-history/crises/X-2020-covid.md)).

Deposit insurance is the other cure, from Diamond and Dybvig. For SVB, regulators used both: they guaranteed all deposits, including the uninsured ones, which removed the reason to run at other banks.

## Why Crises Keep Coming Back

If we know the cures, why do crises recur?

Part of the answer is Minsky. Stability encourages risk. Every rescue teaches lenders that the next one will come too, which encourages more risk. Economists call this **moral hazard**: when someone is protected from the cost of a risk, they take more of it.

Part of the answer is that crises change shape. The 1907 run hit trust companies, which sat outside the banking rules of the time. The 2008 run hit shadow banks, which sat outside the banking rules of their time. In 2022 the run hit crypto platforms and stablecoins, which sat outside the rules of theirs ([X-2022-crypto](../01-money-history/crises/X-2022-crypto.md)). Each generation of regulation protects the last generation's banks, and the risk moves to whatever new form of lending has grown up outside the fence.

And part of the answer is that the cost of a crisis is large and slow to heal. Schularick and Taylor find that after a post-1945 crisis, real GDP sits 7.9% below its non-crisis trend over the following five years, and real investment 25.7% below ([schularick-2012](../14-papers/cards/schularick-2012-credit-booms-gone-bust-monetary.md)). Modern policy has cushioned the damage. Before 1945 broad money fell 13.9% after a crisis; after 1945 it fell 7.7%, and the price level no longer falls. The crises still come, but central banks have learned to stop the money supply from collapsing the way it did in 1930.

## What This Means for You

You will not run a bank. But you hold deposits, you may own bank stocks, and your job depends on an economy that banks feed with credit. A few practical points follow from the history.

Keep deposits within the insurance limit. The FDIC covers $250,000 per depositor per bank ([cash-tbills](../02-assets/cash-tbills.md)). SVB showed that the uninsured portion is what runs.

Watch credit growth. When debt grows much faster than income for years, as measured by credit to GDP, crisis odds roughly double ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)). That is a reason to hold less leverage yourself, and more cash, after long booms.

Expect assets to fall together in a panic. In March 2020, the atlas lab found that stocks, long Treasuries, gold and bitcoin all fell together, and "only cash hedged" ([X-2020-covid](../01-money-history/crises/X-2020-covid.md)). Diversification works over years; in the worst week it can fail.

Watch the lender of last resort. Bottoms tend to come within days of an unlimited commitment by the central bank.

And read the funding, the way the atlas trader views do in every crisis card. Ask of any institution that holds your money: how fast can its funders leave, and how fast can it turn its assets into cash at a fair price? If the first answer is "in a day" and the second is "in years," you are looking at the setup for a run, whatever the institution calls itself.

## Key Takeaways

1. Banks fund long-term loans with short-term deposits. That makes them useful and makes them fragile: if enough depositors withdraw at once, a sound bank can fail ([diamond-1983](../14-papers/cards/diamond-1983-bank-runs-deposit-insurance-and.md)).
2. Crises start with credit growing faster than income. When five-year credit growth is in a country's top fifth, crisis odds within two years rise from 5.1% to 10.9% ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)).
3. Long calm breeds risk: Minsky's hedge borrowers turn speculative and then Ponzi as prosperity lasts ([minsky-financial-instability](../16-macro/cards/minsky-financial-instability.md)).
4. 1907, 1929, 2008 and SVB share one mechanism, short funding against long or illiquid assets. Only the speed changed: weeks in 1907, one day in 2023 ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)).
5. The cure is a lender of last resort that commits without limit, plus deposit insurance. Partial backstops, as in 1931 to 1932, fail ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md); [X-1929](../01-money-history/crises/X-1929.md)).
6. After post-1945 crises, output stays about 8% below trend for five years ([schularick-2012](../14-papers/cards/schularick-2012-credit-booms-gone-bust-monetary.md)).

## Go Deeper

- [Crisis Patterns](../01-money-history/CRISIS-PATTERNS.md): the eight signals the atlas finds across 32 crises, and the rules they support.
- [X-2023-svb: Silicon Valley Bank](../01-money-history/crises/X-2023-svb.md): the Fed review figures and the public data that flagged the bank.
- [Diamond and Dybvig 1983](../14-papers/cards/diamond-1983-bank-runs-deposit-insurance-and.md): the bank run model, with a deep-read summary of the math.
- [This Time Is Different](../12-library/books/this-time-is-different.md): Reinhart and Rogoff's history of eight centuries of financial crises.
