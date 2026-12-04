import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "CyberLens",
  description: "Tu guía para analizar enlaces y reconocer señales de phishing.",
  icons: { icon: { url: "/cyberlens-mark.svg", type: "image/svg+xml" } },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="es">
      <body>{children}</body>
    </html>
  );
}
