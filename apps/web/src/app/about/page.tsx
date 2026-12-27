import type { Metadata } from "next";
import { About } from "@/components/About";

export const metadata: Metadata = { title: "About & limits | Profit Compass" };

export default function AboutPage() {
  return (
    <div className="space-y-8">
      <h1 className="text-4xl font-semibold tracking-tight">About &amp; limits</h1>
      <About />
    </div>
  );
}
