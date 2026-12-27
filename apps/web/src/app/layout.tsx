import type { Metadata } from "next";
import type { ReactNode } from "react";
import { SiteHeader } from "@/components/SiteHeader";
import "./globals.css";

export const metadata: Metadata = {
  title: "Profit Compass",
  description: "Where should the next ad dollar go? A prototype on synthetic data.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="mx-auto flex min-h-dvh max-w-7xl flex-col px-5 antialiased sm:px-8">
        <SiteHeader />
        <main className="flex-1 py-6">{children}</main>
        <footer className="border-t border-line py-5 text-sm text-muted">
          Independent prototype. Not affiliated with or built by JWeis. All data is synthetic.
        </footer>
      </body>
    </html>
  );
}
