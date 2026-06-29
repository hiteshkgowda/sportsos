import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: {
    default: "SportsOS",
    template: "%s | SportsOS",
  },
  description: "The AI-native operating system for community sport.",
  applicationName: "SportsOS",
  keywords: ["sports", "community", "events", "tournaments", "teams"],
  robots: {
    index: true,
    follow: true,
  },
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "white" },
    { media: "(prefers-color-scheme: dark)", color: "black" },
  ],
  width: "device-width",
  initialScale: 1,
};

interface RootLayoutProps {
  children: ReactNode;
}

export default function RootLayout({ children }: RootLayoutProps) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body>
        {/*
          Providers will be added here as they are introduced:
          - ThemeProvider (next-themes)
          - QueryProvider (TanStack Query)
          - AuthProvider
        */}
        {children}
      </body>
    </html>
  );
}
