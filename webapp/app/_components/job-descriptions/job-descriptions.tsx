"use client";

import { useGlobalStore } from "@/stores/useGlobalStore";
import AddJobs from "@/components/job-descriptions/add-jobs/add-jobs";

const JobDescriptions = () => {
  const { file } = useGlobalStore();

  if (!file) return null;

  return (
    <section className="flex min-w-0 flex-col gap-6">
      <div className="flex flex-col gap-2">
        <span className="text-xs font-semibold uppercase tracking-[0.18em] text-cyan-300">
          Step 02 · Personalize your analysis
        </span>
        <h2 className="text-3xl font-bold tracking-tight text-white sm:text-4xl">
          Add target roles
        </h2>
        <p className="max-w-2xl text-sm leading-7 text-slate-400 sm:text-base">
          Include up to four job descriptions to compare your resume against the roles
          you want. This helps make the results more relevant to each opportunity.
        </p>
      </div>

      <div className="flex min-w-0 flex-col gap-4 rounded-2xl border border-white/10 bg-[#101629]/90 p-4 shadow-xl shadow-black/10 sm:rounded-3xl sm:p-7">
        <AddJobs numMaxJobs={4} />
      </div>
    </section>
  );
};

export default JobDescriptions;
