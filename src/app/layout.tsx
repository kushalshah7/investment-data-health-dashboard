import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Investment Data Health",
  description: "Investment operations data quality dashboard"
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
