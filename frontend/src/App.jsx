import { useState } from "react";

export default function App() {
  const [copiedStep, setCopiedStep] = useState(null);

  const copyToClipboard = (text, step) => {
    navigator.clipboard.writeText(text);
    setCopiedStep(step);
    setTimeout(() => setCopiedStep(null), 2000);
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col justify-between selection:bg-indigo-500 selection:text-white font-sans antialiased">
      {/* Header */}
      <header className="border-b border-slate-900 bg-slate-950/50 backdrop-blur-md sticky top-0 z-50 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-500 to-violet-600 flex items-center justify-center shadow-lg shadow-indigo-500/20">
            <svg className="w-6 h-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
            </svg>
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight bg-gradient-to-r from-white to-slate-400 bg-clip-text text-transparent">Sketch to App</h1>
            <p className="text-xs text-slate-500 font-mono">v1.0.0</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <span className="relative flex h-3 w-3">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
          </span>
          <span className="text-xs font-mono text-emerald-400 font-semibold tracking-wider uppercase">Listening for live updates</span>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 max-w-4xl mx-auto w-full px-6 py-12 flex flex-col items-center justify-center">
        {/* Glow Effects */}
        <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-96 h-96 bg-indigo-500/10 rounded-full blur-3xl -z-10 pointer-events-none"></div>
        <div className="absolute top-1/3 left-1/3 -translate-x-1/2 -translate-y-1/2 w-72 h-72 bg-violet-500/10 rounded-full blur-3xl -z-10 pointer-events-none"></div>

        {/* Hero Section */}
        <div className="text-center mb-12">
          <h2 className="text-4xl md:text-5xl font-extrabold tracking-tight text-white mb-4">
            Waiting for generated UI...
          </h2>
          <p className="text-lg text-slate-400 max-w-xl mx-auto leading-relaxed">
            Your environment is fully configured and ready. Complete the steps below to compile your hand-drawn sketch into an interactive app.
          </p>
        </div>

        {/* Setup Flow */}
        <div className="grid md:grid-cols-3 gap-6 w-full mb-12">
          {/* Step 1 */}
          <div className="bg-slate-900/40 border border-slate-900 rounded-2xl p-6 backdrop-blur-sm flex flex-col justify-between hover:border-slate-800 transition-all duration-300">
            <div>
              <div className="w-8 h-8 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center font-mono font-bold mb-4">1</div>
              <h3 className="font-semibold text-white mb-2">Prepare Wireframe</h3>
              <p className="text-sm text-slate-400 leading-relaxed">
                Save a sketch, wireframe, or screenshot as <code className="text-xs font-mono text-slate-300 bg-slate-950 px-1.5 py-0.5 rounded">wireframe.png</code> in the root directory.
              </p>
            </div>
            <div className="mt-4 pt-4 border-t border-slate-900/50">
              <span className="text-xs text-slate-500 font-mono">Supported: PNG, JPG</span>
            </div>
          </div>

          {/* Step 2 */}
          <div className="bg-slate-900/40 border border-slate-900 rounded-2xl p-6 backdrop-blur-sm flex flex-col justify-between hover:border-slate-800 transition-all duration-300">
            <div>
              <div className="w-8 h-8 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center font-mono font-bold mb-4">2</div>
              <h3 className="font-semibold text-white mb-2">Run Compiler</h3>
              <p className="text-sm text-slate-400 leading-relaxed">
                Open a terminal in the root directory and run the compilation script:
              </p>
              <div className="mt-3 bg-slate-950 rounded-lg p-2.5 font-mono text-xs border border-slate-900 flex justify-between items-center group">
                <span className="text-indigo-300 select-all font-semibold">python compiler.py</span>
                <button
                  onClick={() => copyToClipboard("python compiler.py", "step2")}
                  className="text-slate-500 hover:text-white transition-colors duration-200"
                  title="Copy command"
                >
                  {copiedStep === "step2" ? (
                    <svg className="w-4 h-4 text-emerald-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                    </svg>
                  ) : (
                    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 5H6a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2v-1M8 5a2 2 0 002 2h2a2 2 0 002-2M8 5a2 2 0 012-2h2a2 2 0 012 2m0 0h2a2 2 0 012 2v3m2 4H10m0 0l3-3m-3 3l3 3" />
                    </svg>
                  )}
                </button>
              </div>
            </div>
            <div className="mt-4 pt-4 border-t border-slate-900/50">
              <span className="text-xs text-slate-500 font-mono">Requires Python 3.8+</span>
            </div>
          </div>

          {/* Step 3 */}
          <div className="bg-slate-900/40 border border-slate-900 rounded-2xl p-6 backdrop-blur-sm flex flex-col justify-between hover:border-slate-800 transition-all duration-300">
            <div>
              <div className="w-8 h-8 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center font-mono font-bold mb-4">3</div>
              <h3 className="font-semibold text-white mb-2">Live Reload</h3>
              <p className="text-sm text-slate-400 leading-relaxed">
                The compiler uses vision models to generate components and automatically replaces this page. Vite updates the UI in real-time.
              </p>
            </div>
            <div className="mt-4 pt-4 border-t border-slate-900/50">
              <span className="text-xs text-slate-500 font-mono">Powered by Vite HMR</span>
            </div>
          </div>
        </div>

        {/* Troubleshooting alert */}
        <div className="w-full bg-slate-900/20 border border-slate-900/60 rounded-xl p-4 flex gap-3 text-sm text-slate-400 max-w-xl">
          <svg className="w-5 h-5 text-indigo-400 flex-shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <p>
            Make sure your API key is correctly configured in your <code className="text-xs text-slate-300 bg-slate-900 px-1 py-0.5 rounded font-mono">.env</code> file before running the compiler.
          </p>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-900 py-6 text-center text-xs text-slate-600 font-mono">
        <p>Edit <code className="text-slate-500">frontend/src/App.jsx</code> to customize this page.</p>
      </footer>
    </div>
  );
}