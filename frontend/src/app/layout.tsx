import type { Metadata } from "next";
import { Be_Vietnam_Pro, JetBrains_Mono } from "next/font/google";
import "./globals.css";
import { AppShell } from "@/components/layout/AppShell";

const beVietnamPro = Be_Vietnam_Pro({
  subsets: ["latin", "vietnamese"],
  weight: ["400", "500", "600", "700"],
  variable: "--font-sans",
  display: "swap",
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin", "vietnamese"],
  weight: ["400", "500", "600"],
  variable: "--font-mono",
  display: "swap",
});

export const metadata: Metadata = {
  title: "AutoContent — AI Social Media Studio",
  description:
    "AI-Powered Social Media Studio cho Facebook & TikTok: Quy trình 6 bước có kiểm chứng, Brand Guidelines, Live Preview & Media Studio.",
};

const themeInitScript = `
(function() {
  try {
    var saved = localStorage.getItem('autocontent_theme');
    if (saved === 'dark') {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  } catch (e) {
    document.documentElement.classList.remove('dark');
  }
})();
`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeInitScript }} />
      </head>
      <body
        className={`${beVietnamPro.variable} ${jetbrainsMono.variable} font-sans antialiased bg-studio-bg text-studio-ink`}
      >
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
