import type { Metadata } from "next";
import { Fira_Sans } from "next/font/google";
import "@/app/globals.css";
import Header from "@/components/header/header";

const firaSans = Fira_Sans({
  weight: ["100", "200", "300", "400", "500", "600", "700", "800", "900"],
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "AI Resume-Job Matching Engine | ResumeIQ",
  description:
    "ResumeIQ helps you analyze your resume against job descriptions, understand match scores, identify important keywords, and discover opportunities to improve your resume.",
  keywords: ["ResumeIQ", "AI Resume Matcher", "Job Matching", "ATS", "Resume Score"],
  authors: [
    { name: "ResumeIQ", url: "https://github.com/Vishnu623856/ResumeIQ" },
  ],
  icons: {
    icon: "/favicon-32x32.png",
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className={firaSans.className}>
        <div className="flex flex-col w-full 2xl:w-2/3 m-auto bg-[#f1f5f9]">
          <Header />
          {children}
        </div>
      </body>
    </html>
  );
}
