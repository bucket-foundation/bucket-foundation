import type { Metadata } from "next";
import { pageMeta } from "./meta";

export type PlayKind = "daily" | "solo" | "party";

export interface PlayGuide {
  slug: string;
  name: string;
  kind: PlayKind;
  description: string;
  intro: string;
  steps: string[];
  practice: string;
}

export const PLAY_GUIDES: PlayGuide[] = [
  {
    slug: "polyword",
    name: "Polyword",
    kind: "daily",
    description: "A free daily word puzzle in 13 languages. Six guesses, and each miss shows the meaning in another language.",
    intro: "Polyword is a daily word puzzle for language learners. Each day has one hidden word of five or six letters in the language you pick, and everyone playing that language gets the same word. You can play in Spanish, French, German, Italian, Portuguese, Dutch, Swedish, Polish, Turkish, Finnish, Czech, Indonesian or English.",
    steps: [
      "Pick a language and type a word of the right length. Accents are optional: n counts for ñ.",
      "After each guess the tiles show which letters sit in the right place and which belong elsewhere in the word.",
      "Every miss opens a clue, the meaning of the hidden word in one more language. An English puzzle shows its first clue in Spanish.",
      "You have six guesses. When the game ends, the word opens in every clue language and you can share your grid.",
    ],
    practice: "Polyword trains spelling and recall in one language while the clues build links to others. A learner of Italian who reads the Spanish and French clues meets one meaning in several forms inside a single game. Daily wins build a streak. Past puzzles sit in the archive, which opens with a short ad or a Pro subscription.",
  },
  {
    slug: "daily-set",
    name: "Daily Set",
    kind: "daily",
    description: "Six words a day in the languages you study. A free daily vocabulary game, the same for every player.",
    intro: "Daily Set is a six-word quiz that changes every day. Players who study the same languages get the same six words, so you can compare scores with friends.",
    steps: [
      "Each round asks you to find the word in one of your languages.",
      "Answer all six to finish the set for the day and see your score.",
    ],
    practice: "Six words make a short round. A daily set keeps vocabulary in rotation on days when a full study session does not fit, and the shared word list gives a class or a group of friends one score to talk about.",
  },
  {
    slug: "mini",
    name: "Mini",
    kind: "daily",
    description: "A free mini crossword in the language you are learning. A new grid every day.",
    intro: "Mini is a small crossword with answers in the language you study. A new grid comes out every day.",
    steps: [
      "Read a clue and write the answer in the language.",
      "Tap a clue or a square to move around the grid.",
    ],
    practice: "Crossing words check each other, so a letter you know in one answer helps you spell the next. Writing the full word from memory trains recall and spelling together.",
  },
  {
    slug: "word-groups",
    name: "Word Groups",
    kind: "daily",
    description: "Sort sixteen words into four groups. A free daily puzzle in the languages you study.",
    intro: "Word Groups gives you sixteen words and asks you to sort them into four groups of four. A group shares a language, a theme or both.",
    steps: [
      "Select four words you think belong together.",
      "Submit the group. A correct group locks in.",
      "The game ends on your fourth mistake.",
      "Find all four groups to win. A new board comes out every day.",
    ],
    practice: "Sorting by theme makes you recall what each word means. Sorting by language makes you read its spelling and script. The board mixes both, so a word can look like it fits two groups.",
  },
  {
    slug: "speed-match",
    name: "Speed Match",
    kind: "daily",
    description: "Pair meanings with words against a 60 second clock. A free daily vocabulary game.",
    intro: "Speed Match is a timed pairing game. You match 15 meanings to their words before a 60 second clock runs out.",
    steps: [
      "Pair each meaning with its word.",
      "Finish all 15 pairs inside 60 seconds.",
      "A wrong pair costs 2 seconds.",
      "Five correct pairs in a row score double.",
    ],
    practice: "The clock rewards words you know without stopping to think. The words that slow you down are the ones to study next.",
  },
  {
    slug: "which-voice",
    name: "Which Voice",
    kind: "daily",
    description: "Listen to a word and pick its language. A free daily listening game with ten words.",
    intro: "Which Voice is a daily listening quiz. Ten words are read aloud, and for each one you pick the language you heard.",
    steps: [
      "Play the word. You can replay it as often as you like.",
      "Pick the flag of the language.",
    ],
    practice: "With no text on the screen you rely on the sound of each language, its vowels and its rhythm. Close pairs such as Spanish and Portuguese get easier to tell apart with daily rounds.",
  },
  {
    slug: "letter-sprint",
    name: "Letter Sprint",
    kind: "daily",
    description: "Hear a sound and find its letter. A free daily game for learning a new alphabet.",
    intro: "Letter Sprint drills the letters of one writing system. You hear a sound and find the letter that makes it, eight letters a round.",
    steps: [
      "Listen to the sound.",
      "Tap the letter that says it. You have 90 seconds for all eight.",
    ],
    practice: "Reading a new script starts with linking each letter to its sound. A short daily round builds that link for the alphabets in your set of languages.",
  },
  {
    slug: "flag-tiles",
    name: "Flag Tiles",
    kind: "solo",
    description: "A free language recognition game. A word falls, and you tap the flag of its language before it lands.",
    intro: "Flag Tiles is a solo run that tests how fast you can tell languages apart by sight. Words drop from the top of the screen one at a time.",
    steps: [
      "A word falls toward the bottom of the board.",
      "Tap the flag of the language it is written in. On a keyboard the flags map to D, F, J and K.",
      "The fall speeds up every ten words.",
      "A miss ends the run. You get one continue per run.",
    ],
    practice: "The game builds recognition of spelling and script. After a few runs, letters such as ñ in Spanish and ß in German become signals you read at a glance.",
  },
  {
    slug: "voice-atlas",
    name: "Voice Atlas",
    kind: "solo",
    description: "A free listening game. Hear a word, then pin where its language is spoken on a world map.",
    intro: "Voice Atlas is a daily listening game with a world map. You get five spoken words a day and place each one where its language is spoken.",
    steps: [
      "Turn your sound on and play the word.",
      "Tap the map where you think the language is spoken, then lock in your answer.",
      "If you are stuck, show the written word for half points.",
      "Score at least half of the points for a language to earn its stamp.",
    ],
    practice: "Voice Atlas trains your ear to place a language by its sound before any spelling helps. It also ties each language to the regions where people speak it.",
  },
  {
    slug: "word-snake",
    name: "Word Snake",
    kind: "solo",
    description: "A free arena game for vocabulary. Steer a snake, eat the words in your language and dodge the decoys.",
    intro: "Word Snake is an arena game played against bot snakes. Words in several languages sit on the field, and your snake grows by eating the ones in the language you chose.",
    steps: [
      "Steer with your finger or your mouse.",
      "Eat words in your language to grow.",
      "Avoid words in other languages. Each one shrinks your snake.",
      "Stay clear of bigger snakes. Touch one and you are out. A round lasts two minutes.",
    ],
    practice: "The pace forces a fast read of every word on the field. You sort your language from the decoys by spelling and script, a skill that carries over to reading.",
  },
  {
    slug: "babel-match",
    name: "Babel Match",
    kind: "solo",
    description: "A free match-3 game with words. Line up three words that mean the same thing in any language.",
    intro: "Babel Match is a match-3 puzzle where the tiles are words. A match is three tiles in a line that share one meaning, whatever language each tile is in.",
    steps: [
      "Tap a tile, then a neighbour, to swap them.",
      "Line up three words with the same meaning to clear them.",
      "New tiles drop in to refill the board.",
      "Each level is harder than the one before.",
    ],
    practice: "To spot a match you have to know that words from different languages mean the same thing. Every clear repeats that link, so the game works as review for the words you study across your set.",
  },
  {
    slug: "shift",
    name: "Shift",
    kind: "solo",
    description: "A free daily letter puzzle. Slide columns of letters to spell words in two languages.",
    intro: "Shift is a daily letter board. Each column is a strip of letters that slides up and down, and the center row reads one letter from every column.",
    steps: [
      "Slide a column to change the letter it shows in the center row.",
      "Line the columns up so the center row spells one of the target words.",
      "Ask for a hint to open the next letter of a word.",
      "Other words you spell along the way count as bonus words.",
    ],
    practice: "The targets come from two languages, so you hold both spellings in mind while you move one set of letters. It is spelling practice in two languages at once.",
  },
  {
    slug: "ispy",
    name: "I Spy",
    kind: "solo",
    description: "A free picture game. A word appears in another language, and you find it in the scene before the bots do.",
    intro: "I Spy shows a picture full of objects and names one of them in another language. You race bot players to find it.",
    steps: [
      "Read the word for the round. It is in another language, such as Chinese, Russian, Hindi or Spanish.",
      "Find that object in the picture and tap it before a bot does.",
    ],
    practice: "Each round ties a word to the thing itself, with the picture doing the work of a translation. Seeing the object while you read its name helps the word stick.",
  },
  {
    slug: "forehead",
    name: "Forehead",
    kind: "party",
    description: "A free party game on one phone. Hold it to your forehead while friends give clues in any language.",
    intro: "Forehead is a party game for a group sharing one phone. One player holds the phone to their forehead with the screen facing out, and everyone else reads the word on it.",
    steps: [
      "Choose the languages for the deck.",
      "Hold the phone to your forehead, screen out.",
      "Friends give clues in any language. Tilt the phone down when you guess the word, or tilt up to pass.",
      "Each round lasts sixty seconds. Pass the phone and play again.",
    ],
    practice: "Clue givers describe a word without saying it, and the guesser says it out loud. Both are speaking practice, and a mixed group can give clues in whichever language each person knows.",
  },
];

export interface LobbyGuide {
  name: string;
  body: string;
}

export const LOBBY_GUIDES: LobbyGuide[] = [
  { name: "Flag Duel", body: "Ten rounds against other players. Name the language of a word, then its meaning." },
  { name: "Same Word", body: "One meaning across several languages in every round." },
  { name: "Flags", body: "Name the language of each word." },
  { name: "Tiles", body: "Words fall down the board. Tap every one that means the word on top." },
];

export const KIND_LABEL: Record<PlayKind, string> = { daily: "Daily games", solo: "Solo games", party: "Party games" };

const BY_SLUG = new Map(PLAY_GUIDES.map((g) => [g.slug, g]));

export function playGuide(slug: string): PlayGuide {
  const guide = BY_SLUG.get(slug);
  if (!guide) throw new Error(`No play guide for ${slug}`);
  return guide;
}

export function playGuidePath(guide: PlayGuide): string {
  return `/play/${guide.slug}`;
}

export function playPaths(): string[] {
  return ["/play", ...PLAY_GUIDES.map(playGuidePath)];
}

const INDEXED = { index: true, follow: true };

export function playMeta(slug: string): Metadata {
  const guide = playGuide(slug);
  return { ...pageMeta({ path: playGuidePath(guide), title: `${guide.name}: a free language game`, documentTitle: `${guide.name} | Polingual games`, description: guide.description }), robots: INDEXED };
}

export const PLAY_HUB_META: Metadata = {
  ...pageMeta({ path: "/play", title: "Free language games", documentTitle: "Free language games | Polingual", description: "Free word games in 29 languages. Daily puzzles, solo runs and lobbies to play with friends from a browser or the Polingual app." }),
  robots: INDEXED,
};
