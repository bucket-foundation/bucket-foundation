const SECURITY_HEADERS = [
  { key: "X-Robots-Tag", value: "all" },
  {
    key: "Link",
    value:
      '</cite-forever/v0.1>; rel="license"; title="bucket.foundation cite-forever v0.1", </.well-known/feed402.json>; rel="alternate"; type="application/json"; title="feed402"',
  },
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "Referrer-Policy", value: "origin-when-cross-origin" },
];

const nextConfig = {
  eslint: { ignoreDuringBuilds: false },
  transpilePackages: ["@bucket-foundation/academy-shared"],

  experimental: {
    outputFileTracingExcludes: {
      "/api/whats-new/**": [
        "node_modules/@img/sharp-libvips-linuxmusl-x64/**",
        "node_modules/@img/sharp-linuxmusl-x64/**",
        "node_modules/@img/sharp-wasm32/**",
      ],
    },
  },

  outputFileTracingIncludes: {
    "/api/polingual": ["./_intake/photons/all.json"],
    "/api/academy/polyboard/move": ["./src/lib/academy/polyboard-words/*.txt.gz"],
    "/api/academy/polyboard/create": ["./src/lib/academy/polyboard-words/*.txt.gz"],
    "/api/photon/**": ["./_intake/photons/all.json"],
    "/decks/[file]": ["./decks/catalog.json", "./decks/catalog.json.sig"],
    "/api/canon/search": [
      "./_intake/embeddings-v2/claims-vectors.npy",
      "./_intake/embeddings-v2/clusters.json",
      "./_intake/embeddings-v2/multi-branch-graph.json",
      "./_intake/embeddings/claim-evidence.jsonl",
      "./bucket-canon/*/sub-claims/**/*.md",
    ],
    "/canon/graph": [
      "./_intake/connections/graph.json",
      "./_intake/connections/centrality.json",
    ],
    "/excerpts/[concept]/[slug]": [
      "./_intake/embeddings/claim-evidence.jsonl",
      "./bucket-canon/*/sub-claims/**/*.md",
    ],
  },

  async rewrites() {
    return {
      beforeFiles: [
        { source: "/brand/directions", destination: "/brand/directions/index.html" },
        { source: "/brand/directions/", destination: "/brand/directions/index.html" },
        { source: "/brand/round2", destination: "/brand/round2/index.html" },
        { source: "/brand/round2/", destination: "/brand/round2/index.html" },
      ],
    };
  },

  async redirects() {
    return [
      { source: "/canon/claims", destination: "/excerpts", permanent: true },
      { source: "/canon/claims/:concept", destination: "/excerpts/:concept", permanent: true },
      { source: "/canon/claims/:concept/:slug", destination: "/excerpts/:concept/:slug", permanent: true },
      { source: "/knowledge", destination: "/", permanent: true },
      { source: "/library", destination: "/", permanent: true },
      { source: "/assets", destination: "/", permanent: true },
      { source: "/chat", destination: "/", permanent: true },
      { source: "/canon/timeline", destination: "/canon", permanent: true },
      { source: "/join", destination: "/download", permanent: true },
      { source: "/canon/concept/:term", destination: "/excerpts/:term", permanent: true },
      { source: "/canon/author", destination: "/contributors", permanent: true },
      { source: "/canon/author/:handle", destination: "/contributors/:handle", permanent: true },
    ];
  },

  async headers() {
    return [
      {
        source: "/:path*",
        headers: SECURITY_HEADERS,
      },
      {
        source: "/research/maps/:path*",
        headers: [{ key: "X-Robots-Tag", value: "noindex, nofollow, noimageindex" }],
      },
      {
        source: "/brand/:path*",
        headers: [{ key: "X-Robots-Tag", value: "noindex, nofollow, noimageindex" }],
      },
      {
        source: "/research/maps",
        headers: [{ key: "X-Robots-Tag", value: "noindex, nofollow, noimageindex" }],
      },
      {
        source: "/academy/certifications/:path*",
        headers: [{ key: "Cache-Control", value: "public, s-maxage=31536000, stale-while-revalidate=86400" }],
      },
      {
        source: "/academy/certifications",
        headers: [{ key: "Cache-Control", value: "public, s-maxage=31536000, stale-while-revalidate=86400" }],
      },
      {
        source: "/academy/jobs/:path*",
        headers: [{ key: "Cache-Control", value: "public, s-maxage=31536000, stale-while-revalidate=86400" }],
      },
      {
        source: "/academy/fields/:path*",
        headers: [{ key: "Cache-Control", value: "public, s-maxage=31536000, stale-while-revalidate=86400" }],
      },
      {
        source: "/academy/certgraph/:file*",
        headers: [{ key: "Cache-Control", value: "public, max-age=31536000, s-maxage=31536000, immutable" }],
      },
      {
        source: "/download",
        headers: [
          { key: "Accept-CH", value: "Sec-CH-UA-Arch" },
          { key: "Vary", value: "Sec-CH-UA-Arch" },
        ],
      },
      {
        source: "/.well-known/bucket-release.pub",
        headers: [{ key: "Content-Type", value: "text/plain; charset=utf-8" }],
      },
      {
        source: "/api/research",
        headers: [
          { key: "X-Robots-Tag", value: "all" },
          { key: "Access-Control-Allow-Origin", value: "*" },
        ],
      },
    ];
  },
};

export default nextConfig;
