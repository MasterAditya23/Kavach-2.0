import { useState } from "react";
import "./App.css";

const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";

function ResultView({ analysis, findings, extra }) {
  if (!analysis) return null;
  return (
    <div style={{ marginTop: 24 }}>
      {extra}
      <span className={`badge ${analysis.risk_level}`}>
        {analysis.risk_level} Risk
      </span>
      <p><strong>Category:</strong> {analysis.category}</p>
      <p>{analysis.explanation}</p>
      <p><strong>Recommended action:</strong> {analysis.recommended_action}</p>
      {findings.length > 0 && (
        <>
          <p><strong>Red flags:</strong></p>
          <ul className="findings">
            {findings.map((f, i) => (
              <li key={i}>
                {typeof f === "string"
                  ? f
                  : `${f.category ?? f.permission}: ${f.matched_phrases?.join(", ") ?? f.meaning}`}
              </li>
            ))}
          </ul>
        </>
      )}
    </div>
  );
}

function App() {
  const [message, setMessage] = useState("");
  const [chatResult, setChatResult] = useState(null);
  const [chatError, setChatError] = useState("");
  const [chatLoading, setChatLoading] = useState(false);

  const [qrFile, setQrFile] = useState(null);
  const [qrResult, setQrResult] = useState(null);
  const [qrError, setQrError] = useState("");
  const [qrLoading, setQrLoading] = useState(false);

  const [apkFile, setApkFile] = useState(null);
  const [apkResult, setApkResult] = useState(null);
  const [apkError, setApkError] = useState("");
  const [apkLoading, setApkLoading] = useState(false);

  async function scanChat() {
    setChatLoading(true);
    setChatError("");
    setChatResult(null);
    try {
      const res = await fetch(`${API_BASE}/api/analyze/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
      });
      if (!res.ok) throw new Error("Scan failed. Check the message and try again.");
      setChatResult(await res.json());
    } catch (err) {
      setChatError(err.message || "Backend not reachable. Is uvicorn running?");
    } finally {
      setChatLoading(false);
    }
  }

  async function scanQr() {
    setQrLoading(true);
    setQrError("");
    setQrResult(null);
    try {
      const formData = new FormData();
      formData.append("file", qrFile);
      const res = await fetch(`${API_BASE}/api/analyze/qr`, {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "QR scan failed.");
      setQrResult(data);
    } catch (err) {
      setQrError(err.message || "Backend not reachable. Is uvicorn running?");
    } finally {
      setQrLoading(false);
    }
  }

  async function scanApk() {
    setApkLoading(true);
    setApkError("");
    setApkResult(null);
    try {
      const formData = new FormData();
      formData.append("file", apkFile);
      const res = await fetch(`${API_BASE}/api/analyze/apk`, {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "APK scan failed.");
      setApkResult(data);
    } catch (err) {
      setApkError(err.message || "Backend not reachable. Is uvicorn running?");
    } finally {
      setApkLoading(false);
    }
  }

  return (
    <main className="app">
      <header className="header">
        <h1>
          KAVACH <span>2.0</span>
        </h1>
        <p>Three attack vectors. One shield.</p>
      </header>

      <section className="card">
        <h2>Chat / SMS Scanner</h2>
        <p className="status">Paste a suspicious SMS, WhatsApp message, or call transcript.</p>
        <textarea
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder="Paste the message here..."
        />
        <button onClick={scanChat} disabled={chatLoading || !message.trim()}>
          {chatLoading ? "Scanning..." : "Scan message"}
        </button>
        {chatError && <p className="error">{chatError}</p>}
        <ResultView
          analysis={chatResult?.analysis}
          findings={chatResult?.evidence?.findings ?? []}
        />
      </section>

      <section className="card">
        <h2>QR Code Scanner</h2>
        <p className="status">Upload a QR code image (PNG, JPG or WEBP).</p>
        <input
          type="file"
          accept="image/png,image/jpeg,image/webp"
          onChange={(e) => setQrFile(e.target.files[0] ?? null)}
        />
        <button onClick={scanQr} disabled={qrLoading || !qrFile}>
          {qrLoading ? "Scanning..." : "Scan QR code"}
        </button>
        {qrError && <p className="error">{qrError}</p>}
        <ResultView
          analysis={qrResult?.analysis}
          findings={qrResult?.evidence?.findings ?? []}
          extra={
            qrResult?.decoded_data && (
              <>
                <p><strong>Decoded link:</strong></p>
                <div className="decoded">{qrResult.decoded_data}</div>
              </>
            )
          }
        />
      </section>

      <section className="card">
        <h2>APK Analyzer</h2>
        <p className="status">Upload an Android app file (.apk). It is inspected, never installed.</p>
        <input
          type="file"
          accept=".apk"
          onChange={(e) => setApkFile(e.target.files[0] ?? null)}
        />
        <button onClick={scanApk} disabled={apkLoading || !apkFile}>
          {apkLoading ? "Analyzing... (may take 30 seconds)" : "Analyze APK"}
        </button>
        {apkError && <p className="error">{apkError}</p>}
        <ResultView
          analysis={apkResult?.analysis}
          findings={apkResult?.evidence?.findings ?? []}
          extra={
            apkResult?.evidence && (
              <>
                <p><strong>Package:</strong> {apkResult.evidence.package_name}</p>
                <p><strong>Permissions ({apkResult.evidence.total_permissions}):</strong></p>
                <div className="decoded">
                  {apkResult.evidence.permissions.join("\n")}
                </div>
              </>
            )
          }
        />
      </section>
    </main>
  );
}

export default App;