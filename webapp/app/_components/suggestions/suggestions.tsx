"use client";

import { useGlobalStore } from "@/stores/useGlobalStore";
import ProcessingError from "@/components/processing-error/processing-error";

const Suggestions = () => {
  const { isBackendProcessing, resumeProcessorResponse } = useGlobalStore();

  if (
    !isBackendProcessing &&
    !resumeProcessorResponse?.suggestionsSet &&
    !resumeProcessorResponse?.explanationsSet
  ) {
    return null;
  }

  function renderExplanations() {
    const { explanationsSet } = resumeProcessorResponse || {};

    if (!explanationsSet?.length) return null;

    return explanationsSet.map((explanation) => (
      <div
        key={explanation.jobId}
        className="rounded-md border border-blue-200 bg-white p-6 text-gray-800"
      >
        <h3 className="mb-3 text-xl font-semibold text-blue-700">
          AI Match Explanation
        </h3>

        <p className="mb-4">{explanation.summary}</p>

        <div className="grid gap-5 md:grid-cols-2">
          <div>
            <h4 className="mb-2 font-semibold text-green-700">Strengths</h4>
            <ul className="list-disc pl-5">
              {explanation.strengths.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          </div>

          <div>
            <h4 className="mb-2 font-semibold text-red-700">Skill Gaps</h4>
            <ul className="list-disc pl-5">
              {explanation.gaps.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          </div>
        </div>

        <div className="mt-5">
          <h4 className="mb-2 font-semibold text-blue-700">
            Recommendations
          </h4>
          <ul className="list-disc pl-5">
            {explanation.recommendations.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        </div>
      </div>
    ));
  }

  function renderSuggestions() {
    const { suggestionsSet } = resumeProcessorResponse || {};

    if (!suggestionsSet) return null;

    return (
      <ul className="flex flex-col gap-6">
        {suggestionsSet.map((suggestions) => (
          <li
            key={suggestions.jobId}
            className="flex flex-col rounded-md gap-2 p-4 pl-8 border-2 border-dashed border-blue-400 bg-[#f9f2f2]"
          >
            <h3 className="text-lg text-center text-gray-500 pt-4">
              Suggestions for Job ID:{" "}
              <span className="px-2 bg-gray-500 text-white rounded-md">
                {suggestions.jobId}
              </span>
            </h3>

            <ul className="flex flex-col gap-3 p-2 pt-6" role="list">
              {suggestions.changes.map((change, index) => (
                <li
                  key={index}
                  className="border-b-2 border-dotted border-gray-200 pl-4"
                >
                  <ul className="flex gap-8 justify-between list-disc">
                    <li className="w-1/2 marker:text-red-500 line-through">
                      {change.changeFrom}
                    </li>
                    <li className="w-1/2 marker:text-green-500">
                      {change.changeTo}
                    </li>
                  </ul>
                </li>
              ))}
            </ul>
          </li>
        ))}
      </ul>
    );
  }

  return (
    <section className="flex flex-col gap-8 px-32 py-12">
      {isBackendProcessing && <p>Processing suggestions...</p>}
      <ProcessingError />

      {renderExplanations()}

      <div>
        <h2 className="mb-6 text-4xl font-normal leading-normal">
          Suggestions
        </h2>
        <div className="flex flex-col rounded-md gap-8 text-black p-8 bg-[#FFF5F5]">
          {renderSuggestions()}
        </div>
      </div>
    </section>
  );
};

export default Suggestions;
