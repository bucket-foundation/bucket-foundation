import localFont from "next/font/local";

const fraunces = localFont({
  src: "./fraunces-latin-wght-normal.woff2",
  weight: "100 900",
  variable: "--font-fraunces",
  display: "swap",
});

const jetbrainsMono = localFont({
  src: "./jetbrains-mono-latin-wght-normal.woff2",
  weight: "100 800",
  variable: "--font-jetbrains",
  display: "swap",
});

export default function KruseSearchLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div
      className={`${fraunces.variable} ${jetbrainsMono.variable} fixed inset-0 z-50 overflow-auto`}
      style={{ backgroundColor: "#0b0d0f", color: "#e8e4dc" }}
    >
      {children}
    </div>
  );
}
