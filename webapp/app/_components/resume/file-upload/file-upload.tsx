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
  dropZoneLabel = "or drag and drop your PDF here",
}: FileUploadProps) => {
  const { setFile, clearResumeProcessorResponse } = useGlobalStore();
  const [fileName, setFileName] = useState<string>();
  const [isDragging, setIsDragging] = useState(false);
  const [fileError, setFileError] = useState<string>();

  const acceptedFileTypes = FILE_TYPES.join(", ");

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

  function handleDragOver(e: React.DragEvent<HTMLDivElement>) {
    e.preventDefault();
    setIsDragging(true);
  }

  return (
    <div
      className={clsx(
        "relative flex min-w-0 flex-col gap-5 rounded-3xl border p-5 shadow-2xl shadow-black/25 transition duration-200 sm:p-8",
        isDragging
          ? "border-cyan-300 bg-cyan-300/[0.07]"
          : "border-white/15 bg-[#101629]/90 hover:border-violet-300/35"
      )}
      onDragOver={handleDragOver}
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
        <div className="flex h-14 w-14 items-center justify-center rounded-2xl border border-violet-300/20 bg-gradient-to-br from-violet-500/20 to-cyan-400/10 text-2xl text-violet-200">
          ↑
        </div>
        <div>
          <h2 className="text-xl font-semibold tracking-tight text-white sm:text-2xl">
            Start with your resume
          </h2>
          <p className="mt-2 text-sm leading-6 text-slate-400">
            Upload a PDF to begin your analysis. You can add job descriptions next.
          </p>
        </div>
      </div>

      <label
        htmlFor="upload-btn"
        className="flex min-h-14 cursor-pointer items-center justify-center rounded-xl border border-violet-300/30 bg-gradient-to-r from-violet-600 to-indigo-600 px-5 py-4 text-center text-base font-semibold text-white shadow-lg shadow-violet-950/40 transition hover:from-violet-500 hover:to-indigo-500 focus-within:outline focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-cyan-300"
      >
        {buttonLabel}
      </label>

      <div className="flex items-center gap-3 text-xs text-slate-500">
        <span className="h-px flex-1 bg-white/10" />
        <span>PDF ONLY</span>
        <span className="h-px flex-1 bg-white/10" />
      </div>

      <p className="text-center text-sm text-slate-400">
        {fileName ? "Selected resume" : dropZoneLabel}
      </p>

      {fileName && (
        <div className="flex min-w-0 items-center gap-3 rounded-xl border border-emerald-300/20 bg-emerald-300/[0.06] p-3">
          <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-emerald-300/10 text-emerald-300">
            ✓
          </span>
          <div className="min-w-0 flex-1">
            <p className="text-xs text-emerald-200">Resume ready</p>
            <p className="truncate text-sm font-medium text-slate-100">{fileName}</p>
          </div>
        </div>
      )}

      {fileError && (
        <p role="alert" className="rounded-xl border border-rose-300/20 bg-rose-300/[0.06] p-3 text-sm text-rose-200">
          {fileError}
        </p>
      )}

      <p className="text-center text-xs leading-5 text-slate-500">
        For best results, use a readable PDF with selectable text.
      </p>
    </div>
  );
};

export default FileUpload;
