# Chapter 7: Crypto and the Next Ledger

## Ninety Seconds From Bogotá

Pablo lives in Bogotá. His mother needs medicine, and she lives in another country. In the old system, Pablo would walk into a money transfer shop or a bank, pay a fee, fill out a form and wait days for the money to arrive. Sending money across borders that way costs 3% to 7% and takes days ([Your Money Is Broken](https://www.gianyrox.com/book/your-money-is-broken/)).

Instead, Pablo sends his mother the money in ninety seconds for under two dollars. He uses a **stablecoin**, a digital token designed to hold a value of one US dollar, moved over a blockchain.

Pablo is not a trader and has never looked at a price chart. He wants his mother to get the money today, in full, and he wants to keep the fee for his own family. Pablo is the first character in *Your Money Is Broken*, the founder's own book on stablecoins and the digital dollar. The book follows four people in four cities. Mercy in Harare protects a women's savings club from fifty-six percent inflation by parking the pot in a digital dollar. Femi in Lagos closes a hundred-thousand-dollar supplier deal from the back of a parked car. As the book puts it: "None of them are speculating. None of them care about price charts. They are using stablecoins because the alternatives have already failed them" ([Your Money Is Broken](https://www.gianyrox.com/book/your-money-is-broken/)).

This chapter brings the whole book's story to the present. Chapter 1 showed money as a ledger of promises. Chapter 2 showed what happens when the promise behind a currency is cut. Chapter 3 showed how promises to pay on demand can fail all at once. Crypto and stablecoins are new answers to the oldest questions in money: who keeps the ledger, what backs the promise, and what happens in a run.

## The Ledger Problem

Recall the checklist from Chapter 1. Every money has a ledger, and someone has to keep it. Mesopotamian temples kept clay tablets. Banks keep account databases. Central banks keep the reserve accounts that banks settle with.

Each of these ledgers has a trusted keeper. That keeper can make mistakes, freeze accounts, charge fees, go bankrupt or be pressured by a government. When you send money across a border, the payment passes through a chain of these keepers, each with its own ledger, fees and hours. The book explains why cross-border payments are slow: money hops between banks that keep separate books and must reconcile them ([Your Money Is Broken](https://www.gianyrox.com/book/your-money-is-broken/)).

Could a ledger exist with no single keeper, one that strangers could trust without trusting each other?

## Bitcoin

On 31 October 2008, in the middle of the financial crisis, someone using the name **Satoshi Nakamoto** published a short paper proposing exactly that. The atlas grades the publication date C, since it does not appear in the PDF itself ([M-crypto](../01-money-history/eras/M-crypto.md)). The paper's abstract describes "a purely peer-to-peer version of electronic cash" that "would allow online payments" to be sent directly between parties, secured by "hash-based proof-of-work" ([M-crypto](../01-money-history/eras/M-crypto.md)).

**Peer-to-peer** means person to person, with no bank or payment company in the middle.

The network started on 3 January 2009, when the first block, called the **genesis block**, was created at 18:15:05 UTC with one transaction ([M-crypto](../01-money-history/eras/M-crypto.md)). Nobody knows who Satoshi is. The name was active from October 2008 to April 2011 and stopped contributing to development in December 2010. Satoshi is estimated to own between 750,000 and 1,100,000 bitcoin, untouched ([satoshi](../11-people-firms/satoshi.md)).

## How the Bitcoin Ledger Works

Bitcoin's ledger is a **blockchain**: a list of transactions grouped into blocks, each block linked to the one before by a cryptographic fingerprint. Change any old transaction and every fingerprint after it breaks, so tampering is obvious.

Thousands of computers around the world each keep a full copy. To add a new block, computers called **miners** compete to solve a hard numerical puzzle by trial and error. This is **proof-of-work**: the puzzle takes real electricity and computing power to solve, but anyone can check a solution instantly. The winner adds the block and earns newly created bitcoin as a reward. Bitcoin uses an algorithm called SHA-256 for this puzzle ([btc](../02-assets/instruments/crypto/btc.md)).

Proof-of-work makes rewriting history expensive. To change a past transaction, an attacker would have to redo the work for that block and every block since, faster than the rest of the network combined.

The supply is fixed by the software. No more than 21,000,000 bitcoin will ever exist. About 20,117,925 were in circulation in November 2026 ([btc](../02-assets/instruments/crypto/btc.md)).

Run Bitcoin through the Chapter 1 checklist:

- **Issuer:** no one. New coins come from mining on a fixed schedule.
- **Backing:** none. Bitcoin is "a bearer digital asset with no issuer" ([M-crypto](../01-money-history/eras/M-crypto.md)). A **bearer asset** belongs to whoever holds it, like cash.
- **Limit on issue:** the 21 million cap, written in code.
- **In a crisis:** no lender of last resort.
- **Ledger keeper:** everyone running the software.

The fixed supply is a direct answer to Chapter 2. Rome cut its silver. The US cut its gold link. No one can do either to Bitcoin without persuading most of the network to change its rules. Some observers have linked the genesis block's date to Executive Order 6102 and the gold recall of 1933, the subject of Chapter 2, though the atlas records this only as a theory ([satoshi](../11-people-firms/satoshi.md)).

## Bitcoin as an Investment

Bitcoin's price is set by buyers and sellers. It has no earnings, rent or coupons, so its value rests entirely on what others will pay. Its return comes from "price change from adoption and liquidity" ([crypto](../02-assets/crypto.md)).

![Bitcoin price in dollars, log scale](figures/ch7-bitcoin-price.png)

*Figure 7.1. Bitcoin's price in dollars, daily closes from Coinbase, on a log scale, from the atlas lab data.*

The ride has been wild. Based on Coinbase daily closes, bitcoin's annualized volatility was 72% from January 2015 to November 2026 ([crypto](../02-assets/crypto.md)). Compare that with 21.94% for stocks in Chapter 4. Its drawdowns:

- **83.8%** from 16 December 2017 to 15 December 2018.
- **76.7%** from 8 November 2021 to 21 November 2022.
- **51%** below its 5 October 2025 close of $124,720 by 26 November 2026 ([crypto](../02-assets/crypto.md)).

On 26 November 2026, bitcoin traded at $60,665.63 on FRED's Coinbase series; ether, the token of the Ethereum network, at $1,700.57 ([crypto](../02-assets/crypto.md)). In the month before 18 November, bitcoin fell from $81,443 to $64,146, while spot bitcoin ETFs saw $1.6 billion of net outflows over 20 sessions ([crypto](../02-assets/crypto.md)).

Since January 2024, US investors can hold bitcoin through spot ETFs, approved on 10 January 2024 (grade C on the date, [M-crypto](../01-money-history/eras/M-crypto.md)), at fees of about 0.20% to 0.25% a year ([crypto](../02-assets/crypto.md)).

Bitcoin trades all day, every day, and it does not stand apart from the rest of finance. In March 2020, the atlas lab found bitcoin fell 37.2% on a single day, 12 March, alongside stocks, bonds and gold ([X-2020-covid](../01-money-history/crises/X-2020-covid.md)). In 2022, its drawdown "began when the Fed turned, months before either failure" of Terra and FTX ([X-2022-crypto](../01-money-history/crises/X-2022-crypto.md)). It behaves like a high-risk asset that depends on cheap money.

## Keys and Custody

Owning crypto works differently from owning a bank balance. On a blockchain, an account is controlled by a **private key**, a long secret number. Whoever has the key can move the coins. There is no customer service line and no way to reverse a payment sent by mistake.

That gives holders two choices. **Self-custody** means keeping your own key in a wallet app or a hardware device. Nobody can freeze your coins, and nobody can rescue you if you lose the key. **Custodial** holding means letting an exchange or an ETF hold the key for you. You gain convenience and lose direct control. The atlas lists all three routes for bitcoin: spot ETFs since January 2024, exchanges and self-custody wallets ([crypto](../02-assets/crypto.md)).

FTX showed the danger of the custodial route. Customers thought the exchange held their coins. It had lent them to its own trading affiliate ([X-2022-crypto](../01-money-history/crises/X-2022-crypto.md)). This is the bank problem from Chapter 3 with no deposit insurance and no regulator watching the books. Crypto users sum up that lesson in a short rule: if you do not hold the keys, you hold a promise from whoever does.

Self-custody carries its own risk: a lost key or a stolen phone can mean coins gone for good. A sensible split for most people mirrors the cash split from Chapter 3. Keep amounts you would cry over in custody you can verify, whether a regulated ETF or your own hardware wallet, and treat exchange balances like cash in a wallet on the street.

## Bitcoin and Gold

Bitcoin's supporters call it digital gold. The comparison is worth testing with the numbers in this book.

Both are bearer assets with no issuer's promise behind them. Both have supplies that no government controls: gold's set by mining, bitcoin's by code. Both pay nothing while you hold them. Their value depends on what the next buyer will pay.

Gold has a long record. The UBS Yearbook finds gold returned 1.3% a year above inflation from 1900 to 2025, a 5.2-fold real gain over 125 years ([LONG-RUN-RETURNS](../01-money-history/LONG-RUN-RETURNS.md)). It shone in the inflation trade after 1971 ([X-1971](../01-money-history/crises/X-1971.md)) and went sideways for long stretches in between.

Bitcoin's record is seventeen years long and far more volatile: 72% a year against stocks' 21.94% ([crypto](../02-assets/crypto.md); [LONG-RUN-RETURNS](../01-money-history/LONG-RUN-RETURNS.md)). And in the crises the atlas tracks, it has behaved more like a risky growth asset than a hedge. It fell 37.2% in one day in March 2020 and began its 2022 slide when the Fed started raising rates ([X-2020-covid](../01-money-history/crises/X-2020-covid.md); [X-2022-crypto](../01-money-history/crises/X-2022-crypto.md)).

So far, then, bitcoin matches gold on scarcity and differs from it on behavior. Whether it grows into a store of value that holds up in crises is the open question. An investor who wants exposure can size it the way Chapter 4 sized any high-volatility asset: small enough that an 80% fall, which bitcoin has done twice, would hurt without forcing a sale of anything else.

## Ethereum and Programmable Money

Bitcoin's ledger records who owns how much bitcoin. In 2015, a young programmer named Vitalik Buterin and several co-founders launched **Ethereum**, a blockchain that records programs as well as balances ([vitalik](../11-people-firms/vitalik.md)).

Those programs are called **smart contracts**: code that runs on the blockchain and moves tokens according to set rules. A smart contract can hold collateral and release a loan, swap one token for another, or issue a new token. The atlas timeline puts it in two words: Ethereum enabled "programmable tokens" ([TIMELINE](../01-money-history/TIMELINE.md)).

Programmable tokens made stablecoins practical. A stablecoin is a token on a blockchain such as Ethereum that anyone can hold in a wallet and send to anyone else, at any hour, in seconds.

## What a Stablecoin Is

A stablecoin promises one dollar on redemption ([M-stable](../01-money-history/eras/M-stable.md)). You give the issuer a dollar; it gives you a token. You give back the token; it gives you a dollar. In between, the token moves on a blockchain like any other crypto asset, but its price stays near $1.

The first big stablecoin, Tether's USDT, launched in 2014. Circle's USDC followed in 2018 ([TIMELINE](../01-money-history/TIMELINE.md)). On 27 November 2026, dollar stablecoins outstanding totaled $283.6 billion, with USDT at $173.5 billion and USDC at $69.1 billion ([stablecoin-yield](../02-assets/stablecoin-yield.md)).

![Dollar stablecoins outstanding](figures/ch7-stablecoin-supply.png)

*Figure 7.2. US dollar stablecoins in circulation, billions, from the DefiLlama data in the atlas lab.*

Supply peaked at $314.4 billion on 17 May 2026 and fell to $283.7 billion by 27 November ([stablecoins-tbill-buyers](../16-macro/cards/stablecoins-tbill-buyers.md)). In the 30 days to 9 November, it shrank by $14.2 billion ([M-stable](../01-money-history/eras/M-stable.md), grade C).

Run a reserve-backed stablecoin through the checklist:

- **Issuer:** a company, such as Tether or Circle.
- **Backing:** reserves held by the issuer, mostly Treasury bills, bank deposits and money market funds.
- **Limit on issue:** each token must be matched by a dollar of reserves.
- **In a crisis:** holders redeem; the issuer sells reserves to pay them.
- **Ledger keeper:** the blockchain records who holds the tokens; the issuer and its banks keep the reserves.

This is Chapter 1's Stockholms Banco with new plumbing: a receipt for money held elsewhere, circulating in place of the money itself.

## Where the Reserves Go

A stablecoin issuer takes in dollars and must hold them somewhere safe. Most of that money ends up in short-term Treasury bills.

Tether's third-quarter 2026 attestation, prepared by the accounting firm BDO as of 30 September 2026, showed about $191.5 billion of assets against $183.5 billion of liabilities, an excess of $7.95 billion. Its direct and indirect US Treasury bill exposure was $132.4 billion (grade B, from Tether's press release; [deep/stablecoin-yield](../02-assets/deep/stablecoin-yield.md)). Circle keeps most USDC reserves in a government money market fund and the rest as bank cash, with monthly assurance from a Big Four accounting firm ([deep/stablecoin-yield](../02-assets/deep/stablecoin-yield.md)).

That makes stablecoins part of the government bond market of Chapter 5. With $7,381.7 billion of Treasury bills outstanding, stablecoins hold a few percent of them ([stablecoins-tbill-buyers](../16-macro/cards/stablecoins-tbill-buyers.md)). A Bank for International Settlements study found that a $3.5 billion inflow into stablecoins "lowers 3-month Treasury bill yields by 0.71 basis points on impact, and up to 4 basis points within 10 days" ([stablecoins-tbill-buyers](../16-macro/cards/stablecoins-tbill-buyers.md)). The atlas notes the reverse too: the $30 billion fall in supply from May to November 2026 made stablecoins net sellers of bills.

## Worked Example: Who Earns What

This worked example uses the numbers from the [deep/stablecoin-yield](../02-assets/deep/stablecoin-yield.md) card and the book's cost range.

**Part 1. Pablo's transfer.**
Pablo sends $200 home. Through a traditional channel at 3% to 7%, the fee is $200 × 0.03 = **$6** to $200 × 0.07 = **$14**, and the money takes days. Through a stablecoin at under $2, the fee is less than **1%**, and it takes ninety seconds ([Your Money Is Broken](https://www.gianyrox.com/book/your-money-is-broken/)). If Pablo sends $200 every month, he saves between about $48 and $144 a year. For a family living on a few hundred dollars a month, that is real money.

**Part 2. The issuer's income.**
Tether holds $132.4 billion of Treasury bill exposure. The 3-month bill yielded 4.18% on 24 November 2026.
Yearly interest: $132.4 billion × 0.0418 = **$5.53 billion** ([deep/stablecoin-yield](../02-assets/deep/stablecoin-yield.md)).
Tether reported third-quarter net operating profit of about $1.5 billion.

**Part 3. The holder's cost.**
The holder of the token earns nothing from the issuer. Under US law, a permitted issuer may not pay "any form of interest or yield" for holding the coin ([deep/stablecoin-yield](../02-assets/deep/stablecoin-yield.md)). A $10,000 balance held for a year forgoes about $10,000 × 0.0418 = **$418** that a direct Treasury bill would have paid.

**Part 4. The safety cushion.**
Tether's excess reserves of $7.95 billion over $183.5 billion of liabilities equal 7.95 ÷ 183.5 = **4.33%**. "A loss larger than that on non-T-bill assets erases the buffer" ([deep/stablecoin-yield](../02-assets/deep/stablecoin-yield.md)).

**Part 5. Mercy's math.**
Mercy's savings club in Harare faced fifty-six percent inflation ([Your Money Is Broken](https://www.gianyrox.com/book/your-money-is-broken/)). At 56% a year, a pot of local currency buys 1 ÷ 1.56 = **64%** as much after one year. It loses about a third of its value. The same pot in a dollar stablecoin loses about 4% to US inflation ([cpi](../16-macro/cards/cpi.md)). For Mercy, the $418 of forgone interest on $10,000 is a small price next to losing a third of her savings.

**What it shows.** A stablecoin is a good deal for the user who would otherwise pay 3% to 7% fees or hold a currency losing 56% a year. It is a rich business for the issuer, who keeps the interest. And the holder's safety rests on the issuer's 4.33% cushion and the quality of its reserves.

## Comparing the Two Giants

The two largest stablecoins take different approaches, and the atlas cards show the gap.

**USDT, Tether.** About $173.4 billion in circulation on 27 November 2026, on 131 blockchains, with Tron and Ethereum the largest. Verified customers can exchange dollars for USDT and redeem it. Reserves per the BDO report for 30 September 2026 included Treasury bills, about $19.1 billion of precious metals and $8.4 billion of bitcoin ([usdt](../02-assets/instruments/stablecoins/usdt.md)). The atlas grades these figures B, since they come through Tether's own release.

**USDC, Circle.** About $69.2 billion in circulation, on 165 blockchains, with Ethereum and Solana the largest. Eligible businesses mint and redeem through a Circle account. Reserves sit mostly in a government money market fund plus bank cash, in deposits, overnight Treasury repo and Treasuries under three months, with a monthly examination report from a Big Four accounting firm ([usdc](../02-assets/instruments/stablecoins/usdc.md)).

Read through the lens of Chapter 3's waterfall, the difference is what stands between the holder and a loss. Gold and bitcoin in a reserve can fall in price. Treasury bills under three months barely move. Tether holds a larger equity cushion, 4.33%; Circle holds narrower, more liquid assets. The book describes this spread of designs as "the trust gradient" in its chapter on USDC and USDT ([Your Money Is Broken](https://www.gianyrox.com/book/your-money-is-broken/)).

Neither is a bank deposit. Neither carries FDIC insurance. Under the GENIUS Act, both must move toward reserves of cash and short bills once the rules take effect, which narrows the gap.

## On-Ramps and Off-Ramps

A stablecoin moves in seconds across a blockchain. But the pharmacy where Pablo's mother buys medicine takes local currency. Somewhere, the digital dollar has to meet local money.

The businesses that do this are called **on-ramps** and **off-ramps**: exchanges, payment apps and local agents that swap local currency for stablecoins and back. The book argues that these ramps are "the new institutional layer" and asks "who owns them" ([Your Money Is Broken](https://www.gianyrox.com/book/your-money-is-broken/)). Its fourth act covers where the dollars meet local payment rails, the new institutions that grow up there, and the compliance, fraud and gray markets that come with them.

This is where the old questions return. The blockchain part of Pablo's payment needs no trusted keeper. The ramp at each end does. The ramp holds customer money, sets the exchange rate and decides whom to serve. A ramp that fails or freezes accounts is Stockholms Banco again. So the stablecoin system ends up with trusted institutions after all, at the edges where the digital dollar touches the physical world.

The book calls the result "dollarization without permission" ([Your Money Is Broken](https://www.gianyrox.com/book/your-money-is-broken/)). **Dollarization** means people in another country using the US dollar in place of, or alongside, their own currency. In the past it took a government decision or a suitcase of paper bills. A stablecoin wallet lets one household do it alone.

## Crypto in Late 2026

The atlas captures the crypto market in a down phase. Bitcoin stood 51% below its October 2025 high by late November 2026. Spot bitcoin ETFs saw $1.6 billion of net outflows over 20 sessions. Stablecoin supply fell $14.2 billion in 30 days ([crypto](../02-assets/crypto.md); [M-stable](../01-money-history/eras/M-stable.md)).

The atlas crisis synthesis connects this to Chapter 3's signals. "Crypto funding rates hit nearly 30% before the October 2025 liquidations," an example of the price of liquidity spiking first ([CRISIS-PATTERNS](../01-money-history/CRISIS-PATTERNS.md)). **Funding rates** are what traders pay to hold leveraged positions in crypto futures. When they reach 30% a year, borrowed money has piled into one side of the market, and a small price move can force a cascade of sales.

Two forces were at work in 2026. Tighter money, with the Fed raising rates in September and the 10-year yield above 5% in October, drains speculative assets first, the pattern of 2022. And the GENIUS Act deadlines approached, with regulators behind schedule and license applications not yet open ([TIMELINE](../01-money-history/TIMELINE.md)). Rules arriving and money tightening at the same time make a hard year for any young market.

None of this settles the long-run question. Bitcoin fell 84% in 2018 and 77% in 2022 and recovered both times. Stablecoin supply has grown from almost nothing in 2017 to hundreds of billions. A falling year is a test of the structure, and the structure's weak points, leverage, circular collateral and custodians who misuse customer funds, are the same ones the atlas finds in every earlier crisis.

## When the Peg Breaks

Chapter 2 named a pattern: "Pegs Break All at Once." Chapter 3 named another: short funding against illiquid assets invites a run. Stablecoins have met both.

**TerraUSD, May 2022.** UST was an **algorithmic stablecoin**. It held no dollar reserves. It kept its $1 price through an arbitrage link with a sister token, LUNA: anyone could swap one UST for one dollar's worth of newly created LUNA ([X-2022-crypto](../01-money-history/crises/X-2022-crypto.md)). A program called Anchor paid up to 20% a year on UST deposits to attract money. When holders ran, each redemption created more LUNA, which crashed LUNA's price, which made the promise worthless. UST traded at $0.996 on 8 May 2022, $0.800 on 9 May and $0.409 on 12 May. Its market cap fell about 95% ([M-stable](../01-money-history/eras/M-stable.md)). The SEC later charged Terraform and its founder Do Kwon ([X-2022-crypto](../01-money-history/crises/X-2022-crypto.md)).

The atlas lesson: "Yield paid on a stablecoin above Treasury rates is the warning; it has to come from somewhere" ([X-2022-crypto](../01-money-history/crises/X-2022-crypto.md)). Anchor's 20% was Mississippi Company money from Chapter 2: returns paid from new inflows into a circular asset.

**FTX, November 2022.** FTX was one of the largest crypto exchanges. It used customer assets at its affiliate trading firm, Alameda. When the price of FTX's own token fell and customers withdrew at the same time, the shortfall showed. FTX filed for bankruptcy on 11 November 2022 ([X-2022-crypto](../01-money-history/crises/X-2022-crypto.md)). The SEC called it "a house of cards on a foundation of deception." Bitcoin fell 25.8% from 5 to 21 November.

**USDC, March 2023.** USDC was backed by real reserves. But some of those reserves sat as deposits at Silicon Valley Bank. When SVB failed, $3.3 billion of USDC's reserves were stuck, and USDC fell to $0.87 over a weekend (grade C, [M-stable](../01-money-history/eras/M-stable.md)). A New York Fed study found that USDC, then the second-largest stablecoin, "held deposits at SVB and ran" ([M-stable](../01-money-history/eras/M-stable.md)). When regulators guaranteed all SVB deposits, USDC recovered.

The book devotes two chapters to these failure modes, "What breaks when peg breaks" and "Bank runs in code" ([Your Money Is Broken](https://www.gianyrox.com/book/your-money-is-broken/)). The title of the second says it well. A stablecoin is a narrow bank on a blockchain, and it faces Diamond and Dybvig's run equilibrium from Chapter 3. The New York Fed study's title asks the same question: "Are Stablecoins the New Money Market Funds?" ([M-stable](../01-money-history/eras/M-stable.md)).

## The GENIUS Act

After the failures, Congress wrote rules. The **GENIUS Act**, Public Law 119-27, signed on 18 July 2025, is the first US federal law for payment stablecoins ([M-stable](../01-money-history/eras/M-stable.md); [TIMELINE](../01-money-history/TIMELINE.md)).

Its main rules:

- **Reserves.** Issuers must back coins "on an at least 1 to 1 basis" with cash, Fed balances, deposits, and Treasuries or repo with a remaining maturity of 93 days or less ([M-stable](../01-money-history/eras/M-stable.md)).
- **No interest.** Issuers may not pay holders "any form of interest or yield" ([M-stable](../01-money-history/eras/M-stable.md)).
- **Licensing.** Issuers are licensed federally or by qualifying states. Those with up to $10 billion outstanding may opt for state rules ([M-stable](../01-money-history/eras/M-stable.md)).
- **Attestations.** Issuers publish monthly reports on reserves ([TIMELINE](../01-money-history/TIMELINE.md)).

Read against the failures, the rules map one to one. Algorithmic coins like UST are out: only cash-like reserves count. Long-dated bonds, SVB's problem, are out: only bills of 93 days or less. High yields that "have to come from somewhere" are out: no interest from issuers. The 93-day cap also means stablecoin issuers can buy only the short end of the Treasury market ([stablecoins-tbill-buyers](../16-macro/cards/stablecoins-tbill-buyers.md)).

The rules come into force slowly. Regulators were due to issue them by 18 July 2026 and missed the date. The OCC finalized its framework in November 2026. The law takes effect at the earlier of 18 January 2027 or 120 days after final rules ([M-stable](../01-money-history/eras/M-stable.md); [TIMELINE](../01-money-history/TIMELINE.md)). One gap stays open: the ban binds issuers, and whether yield can reach holders through exchanges or affiliates turns on the phrase "solely in connection with," which the law leaves to regulators ([deep/stablecoin-yield](../02-assets/deep/stablecoin-yield.md)).

The book's chapter on the law is titled "The GENIUS Act and what it didn't say" ([Your Money Is Broken](https://www.gianyrox.com/book/your-money-is-broken/)).

## Central Bank Digital Currencies

Governments have their own answer to stablecoins. A **central bank digital currency**, or CBDC, is digital money that is a direct liability of the central bank ([M-cbdc](../01-money-history/eras/M-cbdc.md)). Holding a CBDC would be like holding a paper banknote in digital form: a claim on the central bank itself, with no commercial bank or private issuer in between.

The world has split. China runs the largest pilot: e-CNY had processed 3.4 billion retail transactions worth about 16.7 trillion yuan by December 2025. The European Central Bank has been preparing a digital euro since November 2023, with issue possible during 2029 if EU law passes in 2026. The Atlantic Council counts 146 countries and currency unions exploring a CBDC as of May 2026, with three launched: the Bahamas, Jamaica and Nigeria ([M-cbdc](../01-money-history/eras/M-cbdc.md)).

The United States went the other way. In January 2022 the Fed said it "does not intend to proceed with issuance of a CBDC without clear support from the executive branch and from Congress." Executive Order 14178, signed 23 January 2025, bars federal agencies from creating one ([M-cbdc](../01-money-history/eras/M-cbdc.md)).

So the US digital dollar is private: regulated stablecoins backed by Treasury bills. Europe and China are building public ones. The book weighs the two models in its chapter "CBDCs vs stablecoins" ([Your Money Is Broken](https://www.gianyrox.com/book/your-money-is-broken/)).

## Where Money Goes Next

Step back across the seven chapters.

Money began as a ledger of debts in clay. It became metal with a stamp, then paper receipts for metal, then bank deposits, then fiat money backed by law. At each step a new technology made money faster and cheaper to move, and at each step someone had to be trusted to keep the promise.

Stablecoins are the newest step. They keep the dollar as the unit of account and change the rails it runs on. The book calls it "same dollar, different infrastructure," a dollar on a blockchain ledger "rebuilding the world's payment rails from below" ([Your Money Is Broken](https://www.gianyrox.com/book/your-money-is-broken/)). Its subtitle names the claim: stablecoins, the digital dollar and cross-border payments "are replacing slow money."

Who gains? People like Pablo, Mercy and Femi, who live where moving money is slow and expensive or where the local currency loses value fast. The author's own note sets the scene: he lives between New Jersey and Patagonia, "where the peso loses 90% every two years and stablecoins are not theoretical" ([Your Money Is Broken](https://www.gianyrox.com/book/your-money-is-broken/)). For them, a dollar token on a phone is protection from the forces in Chapters 1 and 2: debasement and inflation.

The US Treasury gains a new class of buyers for its bills. Issuers gain the interest on the reserves, $5.53 billion a year on Tether's bill book alone.

What could go wrong? Every risk in this book still applies. Reserves can be lost, as USDC's were at SVB. Promises can be circular, as UST's were. Custodians can steal, as FTX did. Supply can shrink in a run, as $30 billion did from May to November 2026. A stablecoin is only as good as its reserves, its issuer and the rules that bind them.

Bitcoin offers a different bet: a money no one issues and no one can debase, at the price of 72% volatility and no lender of last resort. Whether it becomes a store of value for the world or stays a speculative asset is still open after seventeen years.

The book's final act looks ahead. Its chapter titles name the threads: "The agentic payment era," in which software agents, as well as people, send and receive money; "CBDCs vs stablecoins," the public and private paths; "The next layer"; and an epilogue, "What the world owes Pablo" ([Your Money Is Broken](https://www.gianyrox.com/book/your-money-is-broken/)). Each is a bet about who keeps the ledger once payments run between machines and across borders in seconds.

History offers a guide to how those bets resolve, and it is the same guide this book has used since the clay tablets of Chapter 1. New forms of money win when they solve a real problem for users: coins removed the need to weigh metal, banknotes removed the need to carry it, deposits removed the need to hold paper. They fail when the issuer stretches the promise: Rome's silver, Song notes, John Law's bank, Terra's algorithm. The rails change. The temptation stays.

The test for any new money is the checklist from Chapter 1. Who issues it? What backs it? What limits new issue? What happens in a crisis? Who keeps the ledger? The answers decide whether the next form of money keeps its promise better than the last.

## Key Takeaways

1. Bitcoin is a ledger kept by everyone running the software, with no issuer and a fixed cap of 21 million coins. Its volatility has run at 72% a year, with drawdowns of 84% and 77% ([M-crypto](../01-money-history/eras/M-crypto.md); [crypto](../02-assets/crypto.md)).
2. A stablecoin is a token that promises one dollar on redemption, backed mostly by Treasury bills. Dollar stablecoins totaled $283.6 billion in November 2026, mostly USDT and USDC ([stablecoin-yield](../02-assets/stablecoin-yield.md)).
3. Stablecoins cut cross-border costs from 3% to 7% to under 1% for people like Pablo, and protect savers like Mercy from fast local inflation ([Your Money Is Broken](https://www.gianyrox.com/book/your-money-is-broken/)).
4. Pegs can break: TerraUSD fell to $0.41 in four days and lost 95%; USDC touched $0.87 when SVB failed ([M-stable](../01-money-history/eras/M-stable.md)). Yield above Treasury rates is the warning sign ([X-2022-crypto](../01-money-history/crises/X-2022-crypto.md)).
5. The GENIUS Act requires 1:1 reserves in cash and bills of 93 days or less and bans issuers from paying interest; issuers keep the yield, about $5.5 billion a year on Tether's bill book ([M-stable](../01-money-history/eras/M-stable.md); [deep/stablecoin-yield](../02-assets/deep/stablecoin-yield.md)).
6. The US bars a CBDC and relies on private stablecoins, while 146 countries explore public digital currencies ([M-cbdc](../01-money-history/eras/M-cbdc.md)).

## Go Deeper

- [M-stable: Stablecoins](../01-money-history/eras/M-stable.md): the GENIUS Act text, the Terra collapse and the USDC run, with grades.
- [Stablecoin Yield Deep Dive](../02-assets/deep/stablecoin-yield.md): who earns the interest, the reserve math and the open legal question on yield.
- [X-2022-crypto: Terra and FTX](../01-money-history/crises/X-2022-crypto.md): the 2022 failures and the warning signs a trader could see.
- [M-cbdc: Central Bank Digital Currencies](../01-money-history/eras/M-cbdc.md): the US, European and Chinese paths compared.
