type HeroProps = { children?: React.ReactNode };

const Hero = ({ children }: HeroProps) => {
  return (
    <section className="relative isolate flex min-w-0 flex-col items-center gap-10 overflow-hidden border-b border-white/[0.07] bg-transparent px-4 pb-16 pt-16 sm:px-8 sm:pb-20 sm:pt-20 lg:px-12 lg:pt-24">
      <div className="pointer-events-none absolute left-1/2 top-0 -z-10 h-80 w-[min(850px,100%)] -translate-x-1/2 rounded-full bg-violet-600/15 blur-[100px]" />
      <div className="pointer-events-none absolute right-[8%] top-24 -z-10 h-40 w-40 rounded-full bg-cyan-400/10 blur-[80px]" />

      <div className="flex w-full max-w-4xl flex-col items-center gap-6 text-center">
        <span className="inline-flex items-center gap-2 rounded-full border border-violet-300/25 bg-violet-400/[0.08] px-4 py-2 text-xs font-semibold tracking-wide text-violet-200 sm:text-sm">
          <span className="h-2 w-2 rounded-full bg-cyan-300 shadow-[0_0_12px_rgba(103,232,249,0.8)]" />
          YOUR CAREER, WITH MORE CLARITY
        </span>

        <h1 className="max-w-4xl text-4xl font-bold leading-[1.12] tracking-[-0.045em] text-white sm:text-5xl md:text-6xl lg:text-7xl">
          Make your resume work{" "}
          <span className="bg-gradient-to-r from-violet-300 via-fuchsia-200 to-cyan-200 bg-clip-text text-transparent">
            smarter.
          </span>
        </h1>

        <p className="max-w-2xl text-base leading-7 text-slate-300 sm:text-lg sm:leading-8">
          Understand how your resume aligns with a role. Compare job descriptions,
          explore relevant keywords, and find opportunities to strengthen your application.
        </p>

        <div className="flex flex-wrap items-center justify-center gap-x-6 gap-y-2 text-xs text-slate-400 sm:text-sm">
          <span className="inline-flex items-center gap-2">
            <span className="text-cyan-300">✓</span> PDF resume analysis
          </span>
          <span className="inline-flex items-center gap-2">
            <span className="text-cyan-300">✓</span> Job-specific matching
          </span>
          <span className="inline-flex items-center gap-2">
            <span className="text-cyan-300">✓</span> Actionable insights
          </span>
        </div>
      </div>

      <div className="w-full max-w-3xl">
        {children}
      </div>
    </section>
  );
};

export default Hero;
