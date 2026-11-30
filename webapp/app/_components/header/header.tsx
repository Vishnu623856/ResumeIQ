import Image from "next/image";
import Button from "@/components/button/button";

const Header = () => {
  return (
    <header className="sticky top-0 z-50 flex w-full items-center justify-between gap-5 border-b border-white/10 bg-[#090d1a]/90 px-5 py-4 shadow-lg shadow-black/10 backdrop-blur-xl sm:px-8 lg:px-12">
      <a href="/" aria-label="ResumeIQ home" className="flex shrink-0 items-center gap-3">
        <Image
          src="/resume_matcher_logo.png"
          alt="ResumeIQ"
          width={88}
          height={48}
          priority
          className="h-10 w-auto object-contain"
        />
        <span className="hidden text-lg font-bold tracking-tight text-white sm:inline">
          Resume<span className="text-violet-300">IQ</span>
        </span>
      </a>

      <nav aria-label="Main navigation" className="flex items-center gap-3 sm:gap-5">
        <a
          className="hidden text-sm text-slate-300 transition hover:text-cyan-200 md:inline"
          href="https://github.com/srbhr/Resume-Matcher#readme"
          target="_blank"
          rel="noopener noreferrer"
        >
          Documentation
        </a>
        <a
          className="hidden text-sm text-slate-300 transition hover:text-cyan-200 sm:inline"
          href="https://github.com/srbhr/Resume-Matcher/graphs/contributors"
          target="_blank"
          rel="noopener noreferrer"
        >
          Contributors
        </a>
        <a
          href="https://github.com/srbhr/Resume-Matcher"
          target="_blank"
          rel="noopener noreferrer"
          aria-label="View Resume Matcher on GitHub"
        >
          <Button className="flex items-center gap-2 rounded-xl border border-white/15 bg-white/5 px-4 py-2.5 text-sm text-white shadow-none transition hover:border-violet-300/50 hover:bg-violet-500/15">
            <Image
              src="/icons/github.svg"
              width={16}
              height={16}
              alt=""
            />
            <span>Star on GitHub</span>
          </Button>
        </a>
      </nav>
    </header>
  );
};

export default Header;
