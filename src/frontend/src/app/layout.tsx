import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ChemVerse | Interactive Chemistry Learning & Scientific Studios",
  description: "Explore chemistry calculations, spectroscopy, molecular structures, computational chemistry and interactive chemistry learning.",
};

export default function RootLayout({children}:{children:React.ReactNode}) {
  return <html lang="en"><body>{children}</body></html>;
}
