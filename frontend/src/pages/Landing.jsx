import { Link } from 'react-router-dom';

function Landing() {
  return (
    <div className="animate-fade-in">
      <div style={{ textAlign: 'center', padding: '4rem 0 6rem' }}>
        <div style={{ display: 'inline-block', padding: '0.5rem 1rem', borderRadius: '2rem', background: 'var(--bg-tertiary)', color: 'var(--accent-primary)', fontSize: '0.875rem', fontWeight: 600, marginBottom: '2rem', border: '1px solid var(--border-glow)' }}>
          Powered by Gemini 1.5 Pro
        </div>
        
        <h1 style={{ fontSize: '4rem', marginBottom: '1.5rem', maxWidth: '800px', margin: '0 auto 1.5rem' }}>
          Know exactly what you're <span className="text-gradient-accent">signing.</span>
        </h1>
        
        <p style={{ fontSize: '1.25rem', color: 'var(--text-secondary)', maxWidth: '600px', margin: '0 auto 3rem', lineHeight: 1.6 }}>
          LexGuard reads contracts the way a lawyer would — identifying exploitative clauses, quantifying risks, and translating legalese into plain English.
        </p>
        
        <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center' }}>
          <Link to="/upload" className="btn btn-primary" style={{ padding: '1rem 2rem', fontSize: '1.125rem' }}>
            Analyze a Contract →
          </Link>
          <Link to="/compare" className="btn btn-secondary" style={{ padding: '1rem 2rem', fontSize: '1.125rem' }}>
            Compare Contracts
          </Link>
        </div>
      </div>

      <div style={{ background: 'var(--bg-secondary)', borderRadius: 'var(--radius-xl)', padding: '3rem', border: '1px solid var(--border-light)', display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '2rem', textAlign: 'center' }}>
        <div>
          <div style={{ fontSize: '3rem', fontFamily: '"DM Serif Display", serif', color: 'var(--accent-primary)', marginBottom: '0.5rem' }}>1M+</div>
          <div style={{ color: 'var(--text-secondary)' }}>Token Context Window</div>
        </div>
        <div>
          <div style={{ fontSize: '3rem', fontFamily: '"DM Serif Display", serif', color: 'var(--accent-primary)', marginBottom: '0.5rem' }}>12</div>
          <div style={{ color: 'var(--text-secondary)' }}>Risk Categories</div>
        </div>
        <div>
          <div style={{ fontSize: '3rem', fontFamily: '"DM Serif Display", serif', color: 'var(--accent-primary)', marginBottom: '0.5rem' }}>&lt; 10s</div>
          <div style={{ color: 'var(--text-secondary)' }}>Average Analysis Time</div>
        </div>
      </div>
    </div>
  );
}

export default Landing;
