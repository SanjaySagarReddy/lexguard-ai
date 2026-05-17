import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import API_URL from '../api';

function Analysis() {
  const { jobId } = useParams();
  const navigate = useNavigate();
  const [status, setStatus] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    let pollInterval;

    const checkStatus = async () => {
      try {
        const response = await fetch(`${API_URL}/status/${jobId}`);
        
        if (!response.ok) {
          throw new Error('Failed to fetch status');
        }

        const data = await response.json();
        setStatus(data);

        if (data.status === 'complete') {
          clearInterval(pollInterval);
          navigate(`/dashboard/${jobId}`);
        } else if (data.status === 'error') {
          clearInterval(pollInterval);
          setError(data.error || 'An error occurred during analysis');
        }
      } catch (err) {
        console.error("Polling error:", err);
        // Don't immediately fail on network errors, might be a blip
      }
    };

    // Initial check
    checkStatus();
    
    // Poll every 1 second
    pollInterval = setInterval(checkStatus, 1000);

    return () => clearInterval(pollInterval);
  }, [jobId, navigate]);

  if (error) {
    return (
      <div className="animate-fade-in" style={{ textAlign: 'center', padding: '4rem 0' }}>
        <div style={{ color: 'var(--risk-critical)', fontSize: '4rem', marginBottom: '1rem' }}>⚠</div>
        <h2 style={{ marginBottom: '1rem' }}>Analysis Failed</h2>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '2rem' }}>{error}</p>
        <button className="btn btn-primary" onClick={() => navigate('/upload')}>Try Again</button>
      </div>
    );
  }

  const progress = status ? status.progress : 0;
  const currentStep = status && status.steps.length > 0 
    ? status.steps[status.steps.length - 1].message 
    : 'Initializing...';

  return (
    <div className="animate-fade-in" style={{ maxWidth: '800px', margin: '0 auto', padding: '2rem 0' }}>
      <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
        <h1 className="page-title">Analyzing Contract</h1>
        <p className="page-subtitle">{status?.filename || 'Document'}</p>
      </div>

      <div className="card" style={{ position: 'relative', overflow: 'hidden' }}>
        {/* Animated scanning beam effect */}
        <div style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: '2px',
          background: 'var(--accent-primary)',
          boxShadow: '0 0 10px var(--accent-primary)',
          animation: 'scan-line 2s linear infinite'
        }}></div>

        <div style={{ marginBottom: '2rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>
            <span>Progress</span>
            <span>{progress}%</span>
          </div>
          <div style={{ height: '8px', background: 'var(--bg-primary)', borderRadius: '4px', overflow: 'hidden' }}>
            <div style={{ 
              height: '100%', 
              background: 'linear-gradient(90deg, var(--accent-secondary), var(--accent-primary))',
              width: `${progress}%`,
              transition: 'width 0.5s ease'
            }}></div>
          </div>
        </div>

        <div style={{ minHeight: '150px' }}>
          <h3 style={{ color: 'var(--accent-primary)', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span className="spinner" style={{
              display: 'inline-block',
              width: '16px', height: '16px',
              border: '2px solid rgba(99,102,241,0.3)',
              borderTopColor: 'var(--accent-primary)',
              borderRadius: '50%',
              animation: 'spin 1s linear infinite'
            }}></span>
            {currentStep}
          </h3>
          
          <ul style={{ listStyle: 'none', color: 'var(--text-muted)' }}>
            {status?.steps.slice(0, -1).reverse().map((step, i) => (
              <li key={i} style={{ marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem', opacity: 1 - (i * 0.2) }}>
                <span style={{ color: 'var(--risk-low)' }}>✓</span> {step.message}
              </li>
            ))}
          </ul>
        </div>
      </div>

      <style>{`
        @keyframes spin { 100% { transform: rotate(360deg); } }
      `}</style>
    </div>
  );
}

export default Analysis;
