import { useState } from "react";
import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

function Upload({ uploadedFiles, setUploadedFiles }) {
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [isUploading, setIsUploading] = useState(false);
  const [status, setStatus] = useState("");

  const handleSelect = (event) => {
    setSelectedFiles(Array.from(event.target.files || []));
  };

  const handleUpload = async () => {
    if (!selectedFiles.length) {
      return;
    }

    const formData = new FormData();
    selectedFiles.forEach((file) => formData.append("files", file));

    setIsUploading(true);
    setStatus("");

    try {
      const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      const ingested = response.data.ingested_files || [];
      const skipped = response.data.skipped_files || [];

      setUploadedFiles((current) => [...new Set([...current, ...ingested])]);
      setSelectedFiles([]);
      setStatus(`Indexed ${ingested.length} file(s). Skipped ${skipped.length} duplicate or empty file(s).`);
    } catch (error) {
      setStatus(error.response?.data?.detail || "Upload failed. Please check the backend logs.");
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <section className="spotify-panel rounded-[1.75rem] p-6 text-white">
      <div className="mb-6">
        <p className="text-xs uppercase tracking-[0.3em] text-silver">Library</p>
        <h2 className="mt-2 font-display text-3xl font-semibold">Upload course files</h2>
        <p className="mt-2 text-sm leading-6 text-silver">
          Add PDF lectures or notes, persist them into the local index, and keep the corpus ready for questions.
        </p>
      </div>

      <label className="aurora-ring flex min-h-56 cursor-pointer flex-col items-center justify-center rounded-[1.5rem] bg-gradient-to-b from-[#1b1b1b] to-[#101010] px-6 text-center transition hover:scale-[1.01]">
        <input type="file" accept=".pdf" multiple className="hidden" onChange={handleSelect} />
        <span className="rounded-full bg-aurora/15 px-4 py-1 text-xs font-semibold uppercase tracking-[0.25em] text-aurora">
          PDF only
        </span>
        <span className="mt-4 font-display text-2xl font-semibold">Drop files here or click to browse</span>
        <span className="mt-3 max-w-xs text-sm leading-6 text-silver">
          Multiple uploads are supported, and duplicates are skipped automatically.
        </span>
      </label>

      <button
        type="button"
        onClick={handleUpload}
        disabled={!selectedFiles.length || isUploading}
        className="mt-5 w-full rounded-full bg-aurora px-5 py-3 text-sm font-semibold text-black transition hover:bg-auroraSoft disabled:cursor-not-allowed disabled:bg-[#3f3f3f] disabled:text-silver"
      >
        {isUploading ? "Indexing files..." : "Upload and index"}
      </button>

      {status ? (
        <div className="mt-4 rounded-2xl border border-white/8 bg-white/5 px-4 py-3 text-sm text-silver">{status}</div>
      ) : null}

      <div className="mt-6 space-y-4">
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-[0.25em] text-silver">Ready to upload</h3>
          <ul className="mt-3 space-y-2 text-sm">
            {selectedFiles.length ? (
              selectedFiles.map((file) => (
                <li
                  key={`${file.name}-${file.size}`}
                  className="rounded-xl border border-white/6 bg-[#181818] px-3 py-3 text-white"
                >
                  <div className="truncate font-medium">{file.name}</div>
                  <div className="mt-1 text-xs text-silver">{Math.max(1, Math.round(file.size / 1024))} KB</div>
                </li>
              ))
            ) : (
              <li className="text-silver">No files selected yet.</li>
            )}
          </ul>
        </div>

        <div>
          <h3 className="text-xs font-semibold uppercase tracking-[0.25em] text-silver">Indexed corpus</h3>
          <ul className="mt-3 space-y-2 text-sm">
            {uploadedFiles.length ? (
              uploadedFiles.map((file) => (
                <li key={file} className="rounded-xl border border-white/6 bg-[#181818] px-3 py-3 text-white">
                  {file}
                </li>
              ))
            ) : (
              <li className="text-silver">No indexed files yet.</li>
            )}
          </ul>
        </div>
      </div>
    </section>
  );
}

export default Upload;
