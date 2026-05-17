import { Routes, Route, Link } from 'react-router-dom';
import Landing from './pages/Landing';
import Upload from './pages/Upload';
import Analysis from './pages/Analysis';
import Dashboard from './pages/Dashboard';
import Compare from './pages/Compare';
import './App.css'; // Optional: app-specific styles, or rely on index.css

function App() {
  return (
    <div className="app-container">
      <header className="header">
        <Link to="/" className="logo">
          <span>◆</span> LexGuard
        </Link>
        <nav style={{ display: 'flex', gap: '1.5rem', alignItems: 'center' }}>
          <Link to="/upload" style={{ color: 'var(--text-secondary)' }}>Analyze</Link>
          <Link to="/compare" style={{ color: 'var(--text-secondary)' }}>Compare</Link>
          <a href="https://github.com/google-gemini/cookbook" target="_blank" rel="noreferrer" className="btn btn-outline" style={{ padding: '0.4rem 1rem', fontSize: '0.875rem' }}>
            Built with Gemini
          </a>
        </nav>
      </header>

      <main>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/upload" element={<Upload />} />
          <Route path="/analysis/:jobId" element={<Analysis />} />
          <Route path="/dashboard/:jobId" element={<Dashboard />} />
          <Route path="/compare" element={<Compare />} />
        </Routes>
      </main>
      
      <footer style={{ marginTop: '4rem', padding: '2rem 0', borderTop: '1px solid var(--border-light)', textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.875rem' }}>
        <p>LexGuard — Built for Prompt Wars Hackathon · Powered by Google Cloud + Gemini API</p>
        <p style={{ marginTop: '0.5rem' }}>This tool provides AI analysis, not legal advice.</p>
      </footer>
    </div>
  );
}

export default App;
