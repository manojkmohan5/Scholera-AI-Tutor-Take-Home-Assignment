import { useEffect, useState } from "react";
import axios from "axios";
import Upload from "./components/Upload";
import Chat from "./components/Chat";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

function App() {
  const [uploadedFiles, setUploadedFiles] = useState([]);

  useEffect(() => {
    const loadDocuments = async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/documents`);
        setUploadedFiles(response.data.documents || []);
      } catch {
        setUploadedFiles([]);
      }
    };

    loadDocuments();
  }, []);

  return (
    <main className="min-h-screen px-4 py-6 text-white md:px-8">
      <div className="mx-auto max-w-7xl">
        <section className="aurora-ring relative mb-6 overflow-hidden rounded-[2rem] bg-gradient-to-br from-[#1f1f1f] via-[#151515] to-[#0d0d0d] p-8">
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_left,rgba(30,215,96,0.3),transparent_32%),radial-gradient(circle_at_bottom_right,rgba(255,255,255,0.08),transparent_25%)]" />
          <div className="relative">
            <p className="mb-3 text-xs uppercase tracking-[0.4em] text-silver">Full-Stack RAG Demo</p>
            <h1 className="max-w-4xl font-display text-4xl font-bold leading-tight md:text-6xl">
              mm240 Take-Home Assignment
            </h1>
            <p className="mt-4 max-w-3xl text-sm leading-7 text-silver md:text-base">
              A modern AI tutor workspace for uploading course materials, indexing them once, and asking grounded questions across the full document set.
            </p>

            <div className="mt-8 grid gap-3 text-sm md:grid-cols-3">
              <div className="rounded-2xl border border-white/8 bg-white/5 px-4 py-4">
                <p className="text-silver">Indexed corpus</p>
                <p className="mt-1 text-2xl font-semibold">{uploadedFiles.length}</p>
                <p className="text-silver">document(s) ready</p>
              </div>
              <div className="rounded-2xl border border-white/8 bg-white/5 px-4 py-4">
                <p className="text-silver">Retrieval layer</p>
                <p className="mt-1 text-2xl font-semibold">FAISS + LlamaIndex</p>
                <p className="text-silver">persistent local vector store</p>
              </div>
              <div className="rounded-2xl border border-white/8 bg-white/5 px-4 py-4">
                <p className="text-silver">Answer mode</p>
                <p className="mt-1 text-2xl font-semibold">Grounded only</p>
                <p className="text-silver">sources returned every time</p>
              </div>
            </div>
          </div>
        </section>

        <div className="grid gap-6 xl:grid-cols-[360px_minmax(0,1fr)]">
          <Upload uploadedFiles={uploadedFiles} setUploadedFiles={setUploadedFiles} />
          <Chat uploadedFiles={uploadedFiles} />
        </div>
      </div>
    </main>
  );
}

export default App;
