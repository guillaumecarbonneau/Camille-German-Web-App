import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "School Helper",
  description: "Study helper for parents and adolescents",
  manifest: "/manifest.json",
  appleWebApp: {
    capable: true,
    title: "School Helper",
    statusBarStyle: "default",
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
