type HeroProps = { children?: React.ReactNode };

const Hero = ({ children }: HeroProps) => {
  return (
    <section className="flex flex-col gap-8 px-6 md:px-12 lg:px-20 py-16 md:py-20 items-center bg-gradient-to-br from-[#20223b] via-[#171827] to-[#0b0c14]">
      <div className="flex flex-col items-center gap-5 max-w-4xl">
        <span className="px-4 py-2 rounded-full border border-indigo-400/30 bg-indigo-400/10 text-indigo-200 text-sm font-medium">
          AI-powered resume intelligence
        </span>
        <h1 className="text-4xl md:text-6xl text-center font-bold leading-tight tracking-tight text-white">
          Your next opportunity starts with a{" "}
          <span className="text-indigo-300">stronger resume.</span>
        </h1>
        <p className="max-w-2xl text-center text-base md:text-lg leading-8 text-slate-300">
          Match your resume with job descriptions, understand your strengths,
          and discover the keywords that help you stand out.
        </p>
      </div>
      {children}
    </section>
  );
};

export default Hero;
