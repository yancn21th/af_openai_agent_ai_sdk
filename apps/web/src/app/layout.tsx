import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Chat POC",
  description: "Local Demo shell for the Next.js BFF and Python Agent Backend."
};

export default function RootLayout({
  children
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
