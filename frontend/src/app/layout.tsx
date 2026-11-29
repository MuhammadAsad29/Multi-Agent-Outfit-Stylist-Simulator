import type { Metadata } from "next";
import { Cormorant_Garamond, Plus_Jakarta_Sans, JetBrains_Mono } from "next/font/google";
import "./globals.css";

const cormorant = Cormorant_Garamond({
  subsets: ["latin"],
  weight: ["400", "500", "600", "700"],
  variable: "--font-cormorant",
});

const jakarta = Plus_Jakarta_Sans({
  subsets: ["latin"],
  weight: ["400", "500", "600", "700"],
  variable: "--font-jakarta",
});

const jetbrains = JetBrains_Mono({
  subsets: ["latin"],
  weight: ["400", "500"],
  variable: "--font-jetbrains",
});

function resolveSiteUrl(): URL {
  const raw = process.env.NEXT_PUBLIC_SITE_URL || "http://localhost:3000";
  try {
    return new URL(raw);
  } catch {
    return new URL("http://localhost:3000");
  }
}

export const metadata: Metadata = {
  metadataBase: resolveSiteUrl(),
  title: {
    default: "Multi-Agent Outfit Stylist Simulator | Neuro-Symbolic Couture Council",
    template: "%s · Multi-Agent Outfit Stylist",
  },
  description:
    "Four autonomous AI stylists debate, verify real-time local market prices, and converge on one culturally authentic, budget-grounded signature look — with a live all-to-all peer review.",
  applicationName: "Multi-Agent Outfit Stylist Simulator",
  authors: [{ name: "Muhammad Asad", url: "https://github.com/MuhammadAsad29" }],
  creator: "Muhammad Asad",
  keywords: [
    "AI fashion stylist",
    "multi-agent system",
    "neuro-symbolic AI",
    "outfit recommendation",
    "cultural fashion",
    "LLM council",
    "Next.js",
    "FastAPI",
  ],
  openGraph: {
    type: "website",
    siteName: "Multi-Agent Outfit Stylist Simulator",
    title: "Multi-Agent Outfit Stylist Simulator",
    description:
      "A neuro-symbolic council of four AI stylists that generate, price-ground, peer-review, and synthesize culturally authentic outfits.",
  },
  twitter: {
    card: "summary_large_image",
    title: "Multi-Agent Outfit Stylist Simulator",
    description:
      "A neuro-symbolic council of four AI stylists that converge on one culturally authentic signature look.",
  },
  robots: { index: true, follow: true },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body
        className={`${cormorant.variable} ${jakarta.variable} ${jetbrains.variable} bg-[#08080B] text-zinc-100 antialiased selection:bg-[#D4AF37]/30 selection:text-[#F5E6B8]`}
      >
        {children}
      </body>
    </html>
  );
}
