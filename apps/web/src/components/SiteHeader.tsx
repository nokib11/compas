"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const LINKS = [
  { href: "/", label: "Beat the Compass" },
  { href: "/dashboard", label: "Dashboard" },
  { href: "/about", label: "About & limits" },
];

export function SiteHeader() {
  const path = usePathname();
  return (
    <header className="sticky top-0 z-10 flex flex-wrap items-center gap-x-8 gap-y-3 border-b border-line bg-canvas py-3">
      <Link href="/" className="flex items-center gap-2 text-lg font-semibold">
        <svg viewBox="0 0 24 24" className="size-6" aria-hidden>
          <circle cx="12" cy="12" r="11" fill="none" stroke="currentColor" strokeWidth="1.5" />
          <path d="M16.5 7.5 13.6 13.6 10.4 10.4Z" className="fill-compass" />
          <path d="M7.5 16.5 10.4 10.4 13.6 13.6Z" className="fill-muted" />
        </svg>
        Profit Compass
      </Link>
      <nav className="flex gap-5">
        {LINKS.map(({ href, label }) => (
          <Link
            key={href}
            href={href}
            aria-current={path === href ? "page" : undefined}
            className="py-1 text-muted transition-colors hover:text-ink aria-[current=page]:text-ink aria-[current=page]:underline aria-[current=page]:underline-offset-8"
          >
            {label}
          </Link>
        ))}
      </nav>
      <span className="ml-auto rounded-full border border-line bg-raised px-3 py-1 text-sm">
        Synthetic demo data
      </span>
    </header>
  );
}
