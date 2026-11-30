"use client";

import { useGlobalStore } from "@/stores/useGlobalStore";

type HeroProps = { children?: React.ReactNode };

const Hero = ({ children }: HeroProps) => {
  const { file } = useGlobalStore();
  const currentStep = file ? 2 : 1;

  const steps = [
    { number: 1, label: "Upload resume" },
    { number: 2, label: "Add job descriptions" },
    { number: 3, label: "Review analysis" },
  ];

  return (
    <section className="relative flex min-w-0 flex-col items-center gap-7 overflow-hidden border-b border-slate-200 bg-gradient-to-b from-white via-white to-blue-50 px-4 pb-10 pt-9 sm:gap-8 sm:px-8 sm:pb-14 sm:pt-12 lg:px-12">
      <div className="pointer-events-none absolute right-[10%] top-8 -z-0 h-48 w-48 rounded-full bg-blue-100/70 blur-3xl" />

      <div className="relative z-10 flex w-full max-w-4xl flex-col items-center gap-4 text-center">
        <span className="inline-flex items-center gap-2 rounded-full border border-blue-200 bg-blue-50 px-4 py-1.5 text-xs font-semibold tracking-wide text-blue-700 sm:text-sm">
          <span className="h-2 w-2 rounded-full bg-blue-600" />
          SMARTER TOOLS FOR YOUR NEXT CAREER MOVE
        </span>

        <h1 className="max-w-4xl text-4xl font-bold leading-[1.12] tracking-[-0.045em] text-slate-900 sm:text-5xl md:text-6xl">
          Make your resume work{" "}
          <span className="text-blue-600">smarter.</span>
        </h1>

        <p className="max-w-2xl text-base leading-7 text-slate-600 sm:text-lg">
          Understand how your resume aligns with a role. Compare job descriptions,
          explore relevant keywords, and find ways to strengthen your application.
        </p>
      </div>

      <div
        aria-label="Resume analysis steps"
        className="relative z-10 flex w-full max-w-2xl items-start justify-center"
      >
        {steps.map((step, index) => {
          const completed = step.number < currentStep;
          const active = step.number === currentStep;

          return (
            <div key={step.number} className="relative flex flex-1 flex-col items-center text-center">
              {index > 0 && (
                <div
                  aria-hidden="true"
                  className={`absolute right-1/2 top-4 h-0.5 w-full ${
                    completed || active ? "bg-blue-500" : "bg-slate-200"
                  }`}
                />
              )}
              <span
                className={`relative z-10 flex h-8 w-8 items-center justify-center rounded-full border text-sm font-semibold ${
                  completed
                    ? "border-blue-600 bg-blue-600 text-white"
                    : active
                      ? "border-blue-600 bg-blue-50 text-blue-700 ring-4 ring-blue-100"
                      : "border-slate-300 bg-white text-slate-500"
                }`}
              >
                {completed ? "✓" : step.number}
              </span>
              <span
                className={`mt-2 max-w-[130px] text-xs sm:max-w-none sm:text-sm ${
                  active || completed ? "font-semibold text-blue-700" : "text-slate-500"
                }`}
              >
                {step.label}
              </span>
            </div>
          );
        })}
      </div>

      <div className="relative z-10 w-full max-w-3xl">{children}</div>
    </section>
  );
};

export default Hero;
