import Image from "next/image";

const Header = () => {
  return (
    <header className="sticky top-0 z-50 flex w-full items-center gap-3 border-b border-slate-200 bg-white px-4 py-3 shadow-sm sm:px-8 lg:px-12">
      <a
        href="/"
        aria-label="ResumeIQ home"
        className="flex items-center gap-3"
      >
        <Image
          src="/resume_matcher_logo.png"
          alt="Resume Matcher"
          width={88}
          height={48}
          priority
          className="h-10 w-auto object-contain"
        />
        <span className="text-lg font-bold tracking-tight text-slate-900">
          Resume<span className="text-blue-600">IQ</span>
        </span>
      </a>
    </header>
  );
};

export default Header;
