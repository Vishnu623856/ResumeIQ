"use client";

import clsx from "clsx";
import { useState } from "react";
import { useGlobalStore } from "@/stores/useGlobalStore";

type FileUploadProps = {
  buttonLabel?: string;
  dropZoneLabel?: string;
};

const FILE_TYPES = ["application/pdf"];

const FileUpload = ({
  buttonLabel = "Choose PDF resume",
  dropZoneLabel = "Drag and drop your PDF here, or use the button below",
}: FileUploadProps) => {
  const { setFile, clearResumeProcessorResponse } = useGlobalStore();
  const [fileName, setFileName] = useState<string>();
  const [isDragging, setIsDragging] = useState(false);
  const [fileError, setFileError] = useState<string>();

  function saveSelectedFileToState(file: File) {
    if (!FILE_TYPES.includes(file.type) && !file.name.toLowerCase().endsWith(".pdf")) {
      setFileError("Please choose a PDF file.");
      return;
    }

    setFileError(undefined);
    setFileName(file.name);
    setFile(file);
    clearResumeProcessorResponse();
  }

  function handleUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const uploadedFile = e.target.files?.[0];
    if (uploadedFile) saveSelectedFileToState(uploadedFile);
    e.target.value = "";
  }

  function handleDrop(e: React.DragEvent<HTMLDivElement>) {
    e.preventDefault();
    setIsDragging(false);
    const droppedFile = e.dataTransfer.files?.[0];
    if (droppedFile) saveSelectedFileToState(droppedFile);
  }

  return (
    <div
      className={clsx(
        "relative flex min-w-0 flex-col gap-4 rounded-2xl border bg-white p-5 shadow-lg shadow-slate-200/60 transition duration-200 sm:gap-5 sm:p-7",
        isDragging
          ? "border-blue-500 bg-blue-50"
          : "border-slate-200 hover:border-blue-300"
      )}
      onDragOver={(e) => {
        e.preventDefault();
        setIsDragging(true);
      }}
      onDragLeave={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget as Node | null)) {
          setIsDragging(false);
        }
      }}
      onDrop={handleDrop}
    >
      <input
        type="file"
        id="upload-btn"
        onChange={handleUpload}
        accept=".pdf,application/pdf"
        className="sr-only"
        multiple={false}
      />

      <div className="flex flex-col items-center gap-3 text-center">
        <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-50 text-2xl font-semibold text-blue-600 ring-1 ring-inset ring-blue-100">
          ↑
        </div>
        <div>
          <h2 className="text-xl font-semibold tracking-tight text-slate-900 sm:text-2xl">
            {fileName ? "Your resume is ready" : "Start with your resume"}
          </h2>
          <p className="mt-1.5 text-sm leading-6 text-slate-500">
            {fileName
              ? "Your PDF is selected. Continue to add job descriptions."
              : "Upload a PDF to start your personalized resume analysis."}
          </p>
        </div>
      </div>

      <div
        className={clsx(
          "flex flex-col items-center gap-3 rounded-xl border-2 border-dashed px-4 py-5 text-center transition sm:px-6",
          isDragging
            ? "border-blue-500 bg-blue-50"
            : "border-slate-200 bg-slate-50/70"
        )}
      >
        <p className="text-sm text-slate-600">{dropZoneLabel}</p>
        <label
          htmlFor="upload-btn"
          className="inline-flex min-h-12 cursor-pointer items-center justify-center rounded-xl bg-blue-600 px-6 py-3 text-center text-sm font-semibold text-white shadow-sm shadow-blue-200 transition hover:bg-blue-700 focus-within:outline focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-blue-500"
        >
          {buttonLabel}
        </label>
        <p className="text-xs text-slate-400">PDF files only</p>
      </div>

      {fileName && (
        <div className="flex min-w-0 items-center gap-3 rounded-xl border border-emerald-200 bg-emerald-50 p-3">
          <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-emerald-100 font-semibold text-emerald-700">
            ✓
          </span>
          <div className="min-w-0 flex-1">
            <p className="text-xs font-medium text-emerald-800">PDF selected</p>
            <p className="truncate text-sm font-medium text-slate-800">{fileName}</p>
          </div>
        </div>
      )}

      {fileError && (
        <p role="alert" className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          {fileError}
        </p>
      )}

      <p className="text-center text-xs leading-5 text-slate-400">
        For best results, use a readable PDF with selectable text.
      </p>
    </div>
  );
};

export default FileUpload;
