import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Mole Calculator | ChemVerse",
  description: "Convert between mass, amount of substance, and particle count with transparent chemistry calculations.",
};

export default function MoleCalculatorLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return children;
}
